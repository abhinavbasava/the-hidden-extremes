"""Bounded, versioned HTTP retry policy for model-generation requests.

Follows Anthropic's documented retry contract:
- honor x-should-retry when present;
- otherwise retry connection failures, timeouts, HTTP 408, 409, 429 and 5xx;
- honor Retry-After when present;
- otherwise use deterministic exponential backoff, 0.5s to 8s;
- stop after the frozen max_attempts count.

A non-retryable HTTP response is never retried. A malformed JSON response is
also a hard stop, not an invitation to silently repeat a completed request.
"""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import http.client
import json
import socket
import time
import urllib.error

RETRY_POLICY_VERSION = "anthropic_http_retry_v1"
DEFAULT_MAX_ATTEMPTS = 3
DEFAULT_TIMEOUT_SECONDS = 120
RETRYABLE_STATUS_CODES = frozenset({408, 409, 429})


class NonRetryableHTTPError(RuntimeError):
    def __init__(self, status_code, reason):
        self.status_code = int(status_code)
        self.reason = str(reason)
        super().__init__(f"HTTP {self.status_code}: {self.reason}")


class RetryExhausted(RuntimeError):
    def __init__(self, attempts, last_error):
        self.attempts = int(attempts)
        self.last_error = last_error
        super().__init__(f"no successful response after {self.attempts} total attempts: {last_error}")


class InvalidJSONResponse(RuntimeError):
    pass


def _header(headers, name):
    if headers is None:
        return None
    try:
        return headers.get(name)
    except AttributeError:
        return None


def should_retry_http_error(error):
    """Use Anthropic's x-should-retry override, otherwise the documented status defaults."""
    directive = _header(getattr(error, "headers", None), "x-should-retry")
    if directive is not None:
        value = str(directive).strip().lower()
        if value == "true":
            return True
        if value == "false":
            return False
    code = int(error.code)
    return code in RETRYABLE_STATUS_CODES or code >= 500


def retry_after_seconds(headers, now=None):
    """Parse Retry-After as delta seconds or an HTTP date. None means use backoff."""
    value = _header(headers, "Retry-After")
    if value is None:
        return None
    value = str(value).strip()
    try:
        return max(0.0, float(value))
    except ValueError:
        pass
    try:
        when = parsedate_to_datetime(value)
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            current = current.replace(tzinfo=timezone.utc)
        return max(0.0, (when - current).total_seconds())
    except (TypeError, ValueError, OverflowError):
        return None


def backoff_seconds(failed_attempt):
    """Deterministic exponential backoff: 0.5, 1, 2, 4, then at most 8 seconds."""
    return min(0.5 * (2 ** max(0, int(failed_attempt) - 1)), 8.0)


def post_json(request, urlopen, max_attempts=DEFAULT_MAX_ATTEMPTS,
              sleep=time.sleep, timeout=DEFAULT_TIMEOUT_SECONDS):
    """Return (decoded JSON, attempts used); raise explicit errors on permanent/exhausted failures."""
    if isinstance(max_attempts, bool) or not isinstance(max_attempts, int) or max_attempts < 1:
        raise ValueError("max_attempts must be a positive integer")

    last_error = None
    for attempt in range(1, max_attempts + 1):
        try:
            response = urlopen(request, timeout=timeout)
            try:
                raw = response.read()
            finally:
                close = getattr(response, "close", None)
                if callable(close):
                    close()
            try:
                return json.loads(raw), attempt
            except (json.JSONDecodeError, UnicodeDecodeError, TypeError) as exc:
                raise InvalidJSONResponse(f"provider returned a non-JSON response: {exc}") from exc

        except urllib.error.HTTPError as exc:
            if not should_retry_http_error(exc):
                raise NonRetryableHTTPError(exc.code, exc.reason) from exc
            last_error = exc
            if attempt >= max_attempts:
                raise RetryExhausted(attempt, last_error) from exc
            delay = retry_after_seconds(getattr(exc, "headers", None))
            sleep(backoff_seconds(attempt) if delay is None else delay)

        except (urllib.error.URLError, TimeoutError, ConnectionError, socket.timeout,
                http.client.RemoteDisconnected, OSError) as exc:
            last_error = exc
            if attempt >= max_attempts:
                raise RetryExhausted(attempt, last_error) from exc
            sleep(backoff_seconds(attempt))

    raise RetryExhausted(max_attempts, last_error)
