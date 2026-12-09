from unittest.mock import Mock

import pytest
from google.genai import errors

from retry_utils import retry


def test_retry_success_after_two_failures(monkeypatch):
    monkeypatch.setattr("retry_utils.time.sleep", Mock())

    attempts = 0

    @retry(max_attempts=3)
    def fake_ask():
        nonlocal attempts
        attempts += 1

        if attempts < 3:
            raise errors.ServerError(
                503,
                {"error": "Server overloaded"},
            )

        return "Success"

    result = fake_ask()

    assert result == "Success"
    assert attempts == 3


def test_retry_fails_after_max_attempts(monkeypatch):
    monkeypatch.setattr("retry_utils.time.sleep", Mock())

    attempts = 0

    @retry(max_attempts=3)
    def fake_ask():
        nonlocal attempts
        attempts += 1

        raise errors.ServerError(
            503,
            {"error": "Server overloaded"},
        )

    with pytest.raises(errors.ServerError):
        fake_ask()

    assert attempts == 3


def test_retry_does_not_retry_permanent_error(monkeypatch):
    monkeypatch.setattr("retry_utils.time.sleep", Mock())

    attempts = 0

    @retry(max_attempts=3)
    def fake_ask():
        nonlocal attempts
        attempts += 1

        raise errors.ClientError(
            401,
            {"error": "Unauthorized"},
        )

    with pytest.raises(errors.ClientError):
        fake_ask()

    assert attempts == 1


def test_retry_does_not_retry_permanent_error(monkeypatch):
    monkeypatch.setattr("retry_utils.time.sleep", Mock())

    attempts = 0

    @retry(max_attempts=3)
    def fake_ask():
        nonlocal attempts
        attempts += 1

        raise errors.ClientError(
            401,
            {"error": "Unauthorized"},
        )

    with pytest.raises(errors.ClientError):
        fake_ask()

    assert attempts == 1
