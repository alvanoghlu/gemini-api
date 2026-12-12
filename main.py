import json
import logging
import os
import re
import time
from types import SimpleNamespace

import httpx2
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, Field, ValidationError

from schemas import Invoice, Product

# Import used only by the commented learning examples below:
# from google.genai.errors import APIError

app = FastAPI()


class ExtractRequest(BaseModel):
    text: str = Field(min_length=10)


# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not configured.")

fake_response = SimpleNamespace(
    text="A Python function is a reusable block of code.",
    model_version="gemini-3.5-flash-lite",
    usage_metadata=SimpleNamespace(
        prompt_token_count=10,
        candidates_token_count=12,
        total_token_count=22,
    ),
    candidates=[SimpleNamespace(finish_reason="STOP")],
)

if __name__ == "__main__":
    print("Response text:", fake_response.text)
    print("Model version:", fake_response.model_version)

    print("Input tokens:", fake_response.usage_metadata.prompt_token_count)
    print("Output tokens:", fake_response.usage_metadata.candidates_token_count)
    print("Total tokens:", fake_response.usage_metadata.total_token_count)

    print("Finish reason:", fake_response.candidates[0].finish_reason)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

# Initialize Gemini client
client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(
        timeout=30000,
        retry_options=types.HttpRetryOptions(attempts=1),
    ),
)


# Create a function to send prompts to Gemini


def clean_json(text: str) -> str:
    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("No JSON object found.")

    return text[start : end + 1]


class ExtractionError(Exception):
    pass


def contains_date(text: str) -> bool:
    date_patterns = [
        r"\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b",
        r"\b\d{1,2}[-/]\d{1,2}[-/]\d{4}\b",
        r"\b\d{1,2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}\b",
        r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b",
    ]

    return any(re.search(pattern, text, re.IGNORECASE) for pattern in date_patterns)


def extract_product(text: str) -> Product:
    decoder = json.JSONDecoder()

    for index, char in enumerate(text):
        if char != "{":
            continue

        try:
            data, _ = decoder.raw_decode(text[index:])
        except json.JSONDecodeError:
            continue

        if isinstance(data, dict):
            return Product.model_validate(data)

    raise ValueError("No valid JSON object found in the provided text.")


def extract_invoice(text: str, metrics: dict | None = None) -> Invoice:
    if metrics is None:
        metrics = {"attempts": 0, "tokens": 0}

    last_error = None

    for attempt in range(2):
        metrics["attempts"] = attempt + 1

        try:
            schema = json.dumps(Invoice.model_json_schema(), indent=2)

            prompt = f"""
                Extract invoice information from the text below.

                Return only valid JSON matching this schema.
                Do not include explanations or markdown.

                IMPORTANT RULES:
                - Never invent or guess missing information.
                - If the invoice date is missing, return null.
                - Extract only information explicitly supported by the invoice text.
                - Never use today's date as a replacement.
                - If a date is in DD-MM-YYYY format, interpret it as day-month-year.
                - If a date is in MM-DD-YYYY format, interpret it as month-day-year only when explicitly indicated.
                - Convert all dates to YYYY-MM-DD format.
                - Never guess an ambiguous date format.


            JSON Schema:
            {schema}

            Invoice:
            {text}

            Previous validation error:
            {last_error if last_error else "None"}
            """

            response = ask(prompt)

            usage = getattr(response, "usage_metadata", None)

            if usage:
                metrics["tokens"] += getattr(usage, "total_token_count", 0) or 0

            cleaned_response = clean_json(response.text)
            invoice = Invoice.model_validate_json(cleaned_response)

            if not contains_date(text):
                invoice.date = None

            return invoice

        except ValidationError as error:
            last_error = str(error)

            if attempt == 1:
                raise ExtractionError(
                    "Invoice extraction failed after 2 attempts."
                ) from error


async def extract_invoice_async(
    text: str,
    metrics: dict | None = None,
) -> Invoice:
    if metrics is None:
        metrics = {"attempts": 0, "tokens": 0}

    last_error = None

    for attempt in range(2):
        metrics["attempts"] = attempt + 1

        try:
            schema = json.dumps(Invoice.model_json_schema(), indent=2)

            prompt = f"""
            Extract invoice information from the text below.

            Return only valid JSON matching this schema.
            Do not include explanations or markdown.

            IMPORTANT RULES:
            - Never invent or guess missing information.
            - If the invoice date is missing, return null.
            - Extract only information explicitly supported by the invoice text.
            - Never use today's date as a replacement.

            JSON Schema:
            {schema}

            Invoice:
            {text}

            Previous validation error:
            {last_error if last_error else "None"}
            """

            response = await ask_async(prompt)

            usage = getattr(response, "usage_metadata", None)

            if usage:
                metrics["tokens"] += getattr(usage, "total_token_count", 0) or 0

            cleaned_response = clean_json(response.text)
            invoice = Invoice.model_validate_json(cleaned_response)

            if not contains_date(text):
                invoice.date = None

            return invoice

        except ValidationError as error:
            last_error = str(error)

            if attempt == 1:
                raise ExtractionError(
                    "Invoice extraction failed after 2 attempts."
                ) from error


@app.post(
    "/extract",
    response_model=Invoice,
    summary="Extract invoice information",
    description="Extract structured invoice data from unstructured text using an LLM.",
)
async def extract(req: ExtractRequest):
    start_time = time.perf_counter()

    metrics = {
        "attempts": 0,
        "tokens": 0,
    }

    try:
        invoice = await extract_invoice_async(req.text, metrics)

        duration = time.perf_counter() - start_time

        logger.info(
            "Invoice extraction successful | duration=%.2fs | tokens=%s | attempts=%s",
            duration,
            metrics["tokens"],
            metrics["attempts"],
        )

        return invoice

    except (
        ExtractionError,
        errors.APIError,
        httpx2.TimeoutException,
        httpx2.ConnectError,
        ValidationError,
    ) as error:
        duration = time.perf_counter() - start_time

        logger.error(
            "Invoice extraction failed | error=%s | duration=%.2fs | tokens=%s | attempts=%s",
            type(error).__name__,
            duration,
            metrics["tokens"],
            metrics["attempts"],
        )

        raise HTTPException(
            status_code=502,
            detail="Invoice extraction failed.",
        ) from error


def ask(
    prompt: str,
    system: str = "",
    examples: list | None = None,
    temperature: float = 0.0,
):
    contents = []

    if examples:
        for example in examples:
            contents.append(
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=example["input"])],
                )
            )

            contents.append(
                types.Content(
                    role="model",
                    parts=[types.Part.from_text(text=example["output"])],
                )
            )

    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=prompt)],
        )
    )

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system if system else None,
                temperature=temperature,
                max_output_tokens=250,
            ),
        )

        return response

    except errors.ClientError as error:
        logger.error("Gemini client error: %s", error)
        raise

    except errors.ServerError as error:
        logger.error("Gemini server error: %s", error)
        raise

    except httpx2.TimeoutException as error:
        logger.error("Gemini request timed out: %s", error)
        raise

    except httpx2.ConnectError as error:
        logger.error("Gemini connection failed: %s", error)
        raise

    except errors.APIError as error:
        logger.error("Gemini API error: %s", error)
        raise

    except Exception as error:
        logger.error("Unexpected error: %s", error)
        raise


async def ask_async(
    prompt: str,
    system: str = "",
    temperature: float = 0.0,
):
    try:
        response = await client.aio.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system if system else None,
                temperature=temperature,
                max_output_tokens=250,
            ),
        )

        return response

    except errors.ClientError as error:
        logger.error("Gemini client error: %s", error)
        raise

    except errors.ServerError as error:
        logger.error("Gemini server error: %s", error)
        raise

    except httpx2.TimeoutException as error:
        logger.error("Gemini request timed out: %s", error)
        raise

    except httpx2.ConnectError as error:
        logger.error("Gemini connection failed: %s", error)
        raise

    except errors.APIError as error:
        logger.error("Gemini API error: %s", error)
        raise

    except Exception as error:
        logger.error("Unexpected error: %s", error)
        raise


def generate(prompt: str):
    try:
        for chunk in client.models.generate_content_stream(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.0,
                max_output_tokens=250,
            ),
        ):
            if chunk.text:
                yield f"data: {chunk.text}\n\n"

        yield "data: [DONE]\n\n"

    except Exception:
        logger.exception("Streaming generation failed.")
        yield "event: error\ndata: Streaming failed.\n\n"


@app.get("/chat/stream")
def chat_stream(q: str):
    return StreamingResponse(
        generate(q),
        media_type="text/event-stream",
    )


examples = [
    {
        "input": "Extract the seller name from this invoice:\nSeller: Google LLC\nBuyer: Test Company",
        "output": "Google LLC",
    },
    {
        "input": "Extract the seller name from this invoice:\nSeller: Amazon Inc.\nBuyer: Example Ltd.",
        "output": "Amazon Inc.",
    },
]

# invoice = """
# INVOICE

# Seller: OpenAI LLC
# Buyer: Test Company
# Invoice Number: INV-003
# Date: 2026-12-09
# Total: $300
# """

# few_shot_prompt = f"""
# Extract only the seller name from this invoice:

# {invoice}

# Return only the seller name.
# """

# try:
#     response = ask(
#         prompt=few_shot_prompt,
#         system="You are an invoice data extraction assistant.",
#         examples=examples,
#     )

#     print("\n--- FEW-SHOT RESULT ---")
#     print(response.text)

# except APIError as error:
#     print("API Error:", error)


# zero_shot_prompt = f"""
# Extract only the seller name from this invoice:

# {invoice}

# Return only the seller name.
# """

# try:
#     response = ask(
#         prompt=zero_shot_prompt,
#         system="You are an invoice data extraction assistant.",
#     )

#     print("\n--- ZERO-SHOT WITH UPDATED FUNCTION ---")
#     print(response.text)

# except APIError as error:
#     print("API Error:", error)


# temperature_prompt = """
# Explain what Artificial Intelligence is in 3 sentences.
# """

# for temperature in [0.0, 1.0]:
#     print(f"\n--- TEMPERATURE {temperature} ---")

#     for attempt in range(1, 4):
#         try:
#             response = ask(
#                 prompt=temperature_prompt,
#                 system="You are a technical teacher.",
#                 temperature=temperature,
#             )

#             print(f"\nAttempt {attempt}:")
#             print(response.text)

#         except APIError as error:
#             print("API Error:", error)


# bad_prompt = "Tell me about Python."

# try:
#     response = ask(
#         prompt=bad_prompt,
#         system="You are a technical teacher.",
#         temperature=0.0,
#     )

#     print("\n--- BAD PROMPT ---")
#     print(response.text)

# except APIError as error:
#     print("API Error:", error)


# improved_prompt_1 = """
# Explain Python to a complete beginner.
# """

# response = ask(
#     prompt=improved_prompt_1,
#     system="You are a technical teacher.",
#     temperature=0.0,
# )

# print("\n--- IMPROVED PROMPT 1 ---")
# print(response.text)

# improved_prompt_2 = """
# Explain Python to a complete beginner.

# Use this structure:
# 1. What is Python?
# 2. Why is Python popular?
# 3. Where is Python used?
# 4. Give one simple code example.

# Use simple language.
# """

# response = ask(
#     prompt=improved_prompt_2,
#     system="You are a technical teacher.",
#     temperature=0.0,
# )

# print("\n--- IMPROVED PROMPT 2 ---")
# print(response.text)

# improved_prompt_3 = """
# Explain Python to a complete beginner.

# Use exactly these 4 sections:
# 1. What is Python?
# 2. Why is Python popular?
# 3. Where is Python used?
# 4. Simple code example.

# Requirements:
# - Use simple English.
# - Keep each section short.
# - Use no more than 150 words.
# - Include one working Python code example.
# - Explain what the code does.
# """

# response = ask(
#     prompt=improved_prompt_3,
#     system="You are a technical teacher.",
#     temperature=0.0,
# )

# print("\n--- IMPROVED PROMPT 3 ---")
# print(response.text)

# # Start conversation loop
# while True:
#     prompt = input("You: ").strip()

#     if prompt.lower() == "exit":
#         print("Chatbot stopped.")
#         break

#     if not prompt:
#         continue

#     # Send message and handle API errors
#     try:
#         answer = ask(
#             prompt=prompt,
#             system="You are a helpful AI assistant.",
#         )

#         print("\nGemini:", answer, "\n")

#     except APIError as error:
#         print(f"\nGemini API Error: {error}\n")

# Structured Output - Day 36

# invoice_text = open("samples/invoice_3.txt", encoding="utf-8").read()

# schema = json.dumps(Invoice.model_json_schema(), indent=2)

# prompt = f"""
# Extract invoice information from the text below.

# Return only valid JSON matching this schema.
# Do not include explanations or markdown.

# JSON Schema:
# {schema}

# Invoice:
# {invoice_text}
# """

# response = ask(prompt)

# invoice = Invoice.model_validate_json(response.text)

# print("\n--- VALIDATED INVOICE ---")
# print(invoice)

# print("\nVendor:", invoice.vendor)
# print("Date:", invoice.date)
# print("Total:", invoice.total)
# print("Items:", invoice.items)

# print("\n--- GEMINI JSON RESPONSE ---")
# print(response.text)


# try:
#     Invoice.model_validate_json('{"vendor": "OpenAI LLC", "total": "2476.00"}')

# except ValidationError as error:
#     print("\n--- VALIDATION ERROR ---")
#     print(error)

# dirty_response = """
# Here is the extracted invoice:

# {
#     "vendor": "OpenAI LLC",
#     "date": "2026-12-01",
#     "total": 2476.0,
#     "items": []
# }

# I hope this helps!
# """

# cleaned_response = clean_json(dirty_response)

# print("\n--- CLEANED JSON ---")
# print(cleaned_response)

# invoice = Invoice.model_validate_json(cleaned_response)

# print("\n--- VALIDATED RESULT ---")
# print(invoice)

# # Retry Test — Fake Responses

# fake_responses = iter(
#     [
#         SimpleNamespace(text='{"vendor": "OpenAI LLC"}'),
#         SimpleNamespace(
#             text='{"vendor": "OpenAI LLC", "date": "2026-12-01", "total": "2476.00", "items": []}'
#         ),
#     ]
# )

# original_ask = ask


# def fake_ask(prompt, *args, **kwargs):
#     return next(fake_responses)


# ask = fake_ask

# try:
#     test_invoice = extract_invoice("Fake invoice text")
#     print("\n--- RETRY TEST RESULT ---")
#     print(test_invoice)

# finally:
#     ask = original_ask

# Real Invoice Extraction Test


if __name__ == "__main__":
    # Real Invoice Extraction Test
    with open("samples/invoice_3.txt", encoding="utf-8") as file:
        invoice_text = file.read()

    try:
        invoice = extract_invoice(invoice_text)

        print("\n--- EXTRACTED INVOICE ---")
        print(invoice)

    except ExtractionError as error:
        print(f"\nExtraction failed: {error}")

    # Test authentication error
    test_client = genai.Client(
        api_key="INVALID_API_KEY",
        http_options=types.HttpOptions(
            timeout=10000,
            retry_options=types.HttpRetryOptions(attempts=1),
        ),
    )

    try:
        test_client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents="Hello",
        )
    except errors.ClientError as error:
        print("Error class:", type(error).__name__)
        print("Error message:", error)
