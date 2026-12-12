from eval.evaluator import compare


def test_all_fields_correct():
    expected = {
        "vendor": "ACME Ltd.",
        "date": "2026-12-01",
        "total": "100.00",
    }

    actual = {
        "vendor": " acme ltd. ",
        "date": "2026-12-01",
        "total": "100",
    }

    result = compare(expected, actual)

    assert all(result.values())


def test_one_field_wrong():
    expected = {
        "vendor": "ACME Ltd.",
        "date": "2026-12-01",
        "total": "100.00",
    }

    actual = {
        "vendor": "ACME Ltd.",
        "date": "2026-12-02",
        "total": "100.00",
    }

    result = compare(expected, actual)

    assert result["vendor"] is True
    assert result["date"] is False
    assert result["total"] is True


def test_missing_field():
    expected = {
        "vendor": "ACME Ltd.",
        "date": "2026-12-01",
        "total": "100.00",
    }

    actual = {
        "vendor": "ACME Ltd.",
        "total": "100.00",
    }

    result = compare(expected, actual)

    assert result["date"] is False
