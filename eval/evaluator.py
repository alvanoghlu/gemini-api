import re
from decimal import Decimal, InvalidOperation


def normalize(value):
    if value is None:
        return None

    if isinstance(value, bool):
        return value

    if isinstance(value, (int, float, Decimal)):
        return Decimal(str(value))

    if isinstance(value, str):
        cleaned = re.sub(r"\s+", " ", value.strip())

        try:
            return Decimal(cleaned)
        except InvalidOperation:
            return cleaned.lower()

    if isinstance(value, list):
        return [normalize(item) for item in value]

    if isinstance(value, dict):
        return {key: normalize(item) for key, item in value.items()}

    return value


def compare(expected: dict, actual: dict) -> dict[str, bool]:
    results = {}

    for field in expected:
        expected_value = expected.get(field)
        actual_value = actual.get(field)

        results[field] = normalize(expected_value) == normalize(actual_value)

    return results
