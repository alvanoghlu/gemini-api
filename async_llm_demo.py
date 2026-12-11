import asyncio
import time

from google.genai import types

from main import client

MODEL = "gemini-3.5-flash-lite"


async def ask_async(prompt: str, sem: asyncio.Semaphore) -> str:
    async with sem:
        response = await client.aio.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.0,
                max_output_tokens=100,
            ),
        )

        return response.text or ""


prompts = [
    "What is Python?",
    "What is an API?",
    "What is an LLM?",
    "What is machine learning?",
    "What is FastAPI?",
]


async def main():
    sem = asyncio.Semaphore(2)

    print("\n========== CONCURRENT WITH SEMAPHORE ==========")

    start = time.perf_counter()

    try:
        results = await asyncio.gather(*(ask_async(prompt, sem) for prompt in prompts))

        total_time = time.perf_counter() - start

        for prompt, result in zip(prompts, results):
            print(f"\nPrompt: {prompt}")
            print(f"Answer: {result}")

        print(f"\nConcurrent time: {total_time:.2f} seconds")

    finally:
        await client.aio.aclose()


if __name__ == "__main__":
    asyncio.run(main())
