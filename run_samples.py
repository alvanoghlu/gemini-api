from pathlib import Path

import httpx2
from google.genai import errors

from main import ExtractionError, extract_invoice

SAMPLES_DIR = Path(__file__).parent / "samples"


def main():
    invoice_files = sorted(SAMPLES_DIR.glob("*.txt"))

    successful = 0
    failed = 0

    for file_path in invoice_files:
        print(f"\nProcessing: {file_path.name}")

        try:
            text = file_path.read_text(encoding="utf-8")
            invoice = extract_invoice(text)

            successful += 1

            print("Status: SUCCESS")
            print(f"Vendor: {invoice.vendor}")
            print(f"Date: {invoice.date}")
            print(f"Total: {invoice.total}")

        except (
            ExtractionError,
            errors.APIError,
            httpx2.TimeoutException,
            httpx2.ConnectError,
            OSError,
            UnicodeError,
            ValueError,
        ) as error:
            failed += 1

            print("Status: FAILED")
            print(f"Error: {type(error).__name__}")

    print("\n========== SUMMARY ==========")
    print(f"Total files: {len(invoice_files)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")


if __name__ == "__main__":
    main()
