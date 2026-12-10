# Gemini Invoice Extractor API

An AI-powered REST API that extracts structured invoice information from unstructured text using Google's Gemini API, FastAPI, and Pydantic.

## Features

- Extract invoice information using Gemini.
- Validate structured data with Pydantic.
- Retry failed extraction attempts.
- Handle API and validation errors.
- Log extraction duration, token usage, and attempts.
- Support missing invoice dates with null values.
- Automated tests using pytest.

## How It Works

1. The client sends invoice text to the `/extract` endpoint.
2. FastAPI validates the incoming request.
3. The application sends a structured prompt to Gemini.
4. Gemini returns invoice information in JSON format.
5. Pydantic validates the generated JSON.
6. The API returns the validated invoice data.

## Extracted Data

- Vendor
- Invoice date
- Total amount
- Items (name, quantity, price)

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/alvanoghlu/gemini-api.git
cd gemini-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it (Windows PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

Never commit your API key to GitHub.

### 5. Start the API

```bash
uvicorn main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

## Usage

Send a POST request to `/extract`.

```bash
curl -X POST "http://127.0.0.1:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{"text":"Invoice from OpenAI LLC. Date: 2026-12-01. Total: 2476.00"}'
```

## Tests

Run automated tests:

```bash
python -m pytest -v
```

Run the sample invoice extraction script:

```bash
python run_samples.py
```

The `samples/` directory contains 10 invoice text files with different formats, including an incomplete invoice.

## Error Handling

- `422 Unprocessable Entity`: Invalid request data.
- `502 Bad Gateway`: Invoice extraction or external API failure.

## Limitations

- Extraction accuracy depends on the quality and clarity of the input text.
- LLM-generated information may be incorrect.
- Missing invoice dates are handled with a separate date-presence check.
- Extracted financial values should be verified.

## Technologies

- Python
- FastAPI
- Google Gemini API
- Pydantic
- pytest
- Ruff
