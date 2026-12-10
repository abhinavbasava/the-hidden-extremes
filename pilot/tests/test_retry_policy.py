"""Unit tests for the versioned, bounded HTTP retry contract. No live network calls."""
from datetime import datetime, timezone
import io
import os
import sys
import urllib.error

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from retry_policy import (
    InvalidJSONResponse,
    NonRetryableHTTPError,
    RetryExhausted,
    backoff_seconds,
    post_json,
    retry_after_seconds,
)


class Response:
    def __init__(self, body=b'{"ok": true}'):
        self.body = body
        self.closed = False

    def read(self):
        return self.body

    def close(self):
        self.closed = True


def http_error(status, headers=None):
    return urllib.error.HTTPError(
        "https://api.anthropic.com/v1/messages",
        status,
        "fixture",
        headers or {},
        io.BytesIO(b'{"type":"error"}'),
    )


def test_retries_429_and_503_then_returns_success_and_actual_attempt_count():
    sequence = [http_error(429, {"Retry-After": "0"}),
                http_error(503, {"x-should-retry": "true"}),
                Response()]
    sleeps = []
    calls = []

    def opener(request, timeout=None):
        calls.append((request, timeout))
        item = sequence.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    result, attempts = post_json(object(), opener, max_attempts=3, sleep=sleeps.append)
    assert result == {"ok": True}
    assert attempts == 3
    assert len(calls) == 3
    assert [x[1] for x in calls] == [120, 120, 120]
    assert sleeps == [0.0, 1.0]


def test_http_400_is_not_retried_by_default():
    calls = []
    with pytest.raises(NonRetryableHTTPError) as err:
        post_json(object(), lambda *a, **k: (calls.append(1), (_ for _ in ()).throw(http_error(400)))[1],
                  max_attempts=3, sleep=lambda _: pytest.fail("must not sleep"))
    assert err.value.status_code == 400
    assert len(calls) == 1


def test_x_should_retry_false_overrides_retryable_500():
    calls = []
    with pytest.raises(NonRetryableHTTPError) as err:
        post_json(object(), lambda *a, **k: (calls.append(1), (_ for _ in ()).throw(
            http_error(500, {"x-should-retry": "false"})))[1],
            max_attempts=3, sleep=lambda _: pytest.fail("must not sleep"))
    assert err.value.status_code == 500
    assert len(calls) == 1


def test_x_should_retry_true_overrides_nonretryable_400():
    calls = []
    sleeps = []

    def opener(request, timeout=None):
        calls.append(1)
        if len(calls) == 1:
            raise http_error(400, {"x-should-retry": "true", "Retry-After": "0"})
        return Response()

    result, attempts = post_json(object(), opener, max_attempts=2, sleep=sleeps.append)
    assert result == {"ok": True}
    assert attempts == 2
    assert len(calls) == 2
    assert sleeps == [0.0]


def test_connection_failures_retry_with_exponential_backoff():
    calls = []
    sleeps = []

    def opener(request, timeout=None):
        calls.append(1)
        if len(calls) == 1:
            raise urllib.error.URLError("temporary DNS failure")
        if len(calls) == 2:
            raise TimeoutError("temporary timeout")
        return Response()

    result, attempts = post_json(object(), opener, max_attempts=3, sleep=sleeps.append)
    assert result == {"ok": True}
    assert attempts == 3
    assert sleeps == [0.5, 1.0]


def test_exhausted_retry_budget_stops_at_exact_max_attempts():
    calls = []
    sleeps = []

    def opener(request, timeout=None):
        calls.append(1)
        raise http_error(503)

    with pytest.raises(RetryExhausted) as err:
        post_json(object(), opener, max_attempts=3, sleep=sleeps.append)
    assert err.value.attempts == 3
    assert len(calls) == 3
    assert sleeps == [0.5, 1.0]


def test_retry_after_accepts_http_date():
    now = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)
    assert retry_after_seconds({"Retry-After": "Wed, 09 Dec 2026 12:00:05 GMT"}, now=now) == 5.0


def test_malformed_json_response_is_not_retried():
    calls = []
    with pytest.raises(InvalidJSONResponse):
        post_json(object(), lambda *a, **k: (calls.append(1), Response(b"not json"))[1],
                  max_attempts=3, sleep=lambda _: pytest.fail("must not sleep"))
    assert len(calls) == 1


@pytest.mark.parametrize("attempt, expected", [(1, 0.5), (2, 1.0), (3, 2.0), (4, 4.0), (5, 8.0), (6, 8.0)])
def test_backoff_is_bounded_and_deterministic(attempt, expected):
    assert backoff_seconds(attempt) == expected


@pytest.mark.parametrize("bad", [0, -1, True, 1.5, "3"])
def test_max_attempts_must_be_positive_integer(bad):
    with pytest.raises(ValueError):
        post_json(object(), lambda *a, **k: Response(), max_attempts=bad)
