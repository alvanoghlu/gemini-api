from google.genai import types

from main import client

MODEL = "gemini-3.5-flash-lite"

CONFIG = types.GenerateContentConfig(
    temperature=0.0,
    max_output_tokens=250,
)

messages = []

print("Gemini Streaming Chat started.")
print("Type 'exit' to quit.\n")

while True:
    user_input = input("You: ").strip()

    if user_input.lower() == "exit":
        print("Chat ended.")
        break

    if not user_input:
        continue

    messages.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_input)],
        )
    )

    print("Gemini: ", end="", flush=True)

    answer = ""

    for chunk in client.models.generate_content_stream(
        model=MODEL,
        contents=messages,
        config=CONFIG,
    ):
        if chunk.text:
            print(chunk.text, end="", flush=True)
            answer += chunk.text

    print("\n")

    messages.append(
        types.Content(
            role="model",
            parts=[types.Part.from_text(text=answer)],
        )
    )
