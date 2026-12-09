import os

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(
        timeout=10000,
        retry_options=types.HttpRetryOptions(attempts=1),
    ),
)

try:
    client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Hello",
    )
except Exception as error:
    print("Error class:", type(error).__name__)
    print("Error message:", error)
