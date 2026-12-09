"""Test-only stand-in for the provider's HTTP endpoint (v12 end-to-end test).

Runs the REAL 09_generate.py with --provider anthropic, but replaces
urllib.request.urlopen so no request leaves the machine. Production code is
untouched: the confirmatory generator still refuses --provider mock, and this
file never ships a key (ANTHROPIC_API_KEY is a dummy set by the test).

The fake answer reads only the prompt, as a real model would:
  - neighbor IDW computed from the "<km> km ...: <value> ug/m3" lines
  - x 2.2 when the prompt shows a Medium or Heavy HMS plume, x 1.05 otherwise
  - a fixed +/-8% jitter by request number
  - one deterministic request index produces a non-numeric string; the strict parser must reject it.
    Separate parser unit tests cover booleans and prose.
  - FAKE_FAIL_PATTERN (env, a regex): matching prompts always get prose, to force an
    unavailable target x condition
  - v13: every reply starts with a thinking block containing {"pm25_ug_m3": 999},
    which the generator must ignore; FAKE_EXPECT (JSON) lists the request settings
    the frozen plan requires, and any mismatch is written to FAKE_LOG

Usage: python fake_provider.py <ok|wrong_model> <path to 09_generate.py> [09 arguments ...]
"""
import io
import json
import os
import re
import runpy
import sys
import urllib.error
import urllib.request

MODE, SCRIPT, REST = sys.argv[1], sys.argv[2], sys.argv[3:]
MODEL = REST[REST.index("--model") + 1]
API_VERSION = REST[REST.index("--api-version") + 1] if "--api-version" in REST else "2026-10-21"
MAX_ATTEMPTS = int(REST[REST.index("--max-attempts") + 1]) if "--max-attempts" in REST else 3
HTTP_STATUS_SEQUENCE = [int(x) for x in os.environ.get("FAKE_HTTP_STATUS_SEQUENCE", "").split(",") if x.strip()]
NB = re.compile(r"([\d.]+) km[^:\n]*: (-?[\d.]+) ug/m3")
FAIL = re.compile(os.environ["FAKE_FAIL_PATTERN"], re.S) if os.environ.get("FAKE_FAIL_PATTERN") else None
n = [0]


class Reply:
    def __init__(self, body):
        self.body = body

    def read(self):
        return self.body


def fake_urlopen(req, timeout=None):
    if "api.anthropic.com" not in req.full_url:
        raise RuntimeError(f"unexpected URL {req.full_url}")
    n[0] += 1
    k = n[0]
    body = json.loads(req.data)
    if req.get_header("Anthropic-version") != API_VERSION and os.environ.get("FAKE_LOG"):
        open(os.environ["FAKE_LOG"], "a").write(f"anthropic-version {req.get_header('Anthropic-version')!r}, expected {API_VERSION!r}\\n")
    prompt = body["messages"][0]["content"]
    expect = json.loads(os.environ.get("FAKE_EXPECT", "{}"))  # v18.2: check frozen request settings
    bad = []
    if expect.get("api_version") and req.get_header("Anthropic-version") != expect["api_version"]:
        bad.append(f"api_version={req.get_header('Anthropic-version')!r}, expected {expect['api_version']!r}")
    if expect.get("max_attempts") is not None and MAX_ATTEMPTS != expect["max_attempts"]:
        bad.append(f"max_attempts={MAX_ATTEMPTS}, expected {expect['max_attempts']}")
    if expect.get("no_temperature") and "temperature" in body:
        bad.append("temperature sent although the plan omits it")
    for key in ("output_config", "thinking", "max_tokens"):
        if key in expect and body.get(key) != expect[key]:
            bad.append(f"{key}={body.get(key)!r}, expected {expect[key]!r}")
    if bad and os.environ.get("FAKE_LOG"):
        open(os.environ["FAKE_LOG"], "a").write("; ".join(bad) + "\\n")
    if HTTP_STATUS_SEQUENCE and k <= len(HTTP_STATUS_SEQUENCE):
        status = HTTP_STATUS_SEQUENCE[k - 1]
        if os.environ.get("FAKE_LOG"):
            open(os.environ["FAKE_LOG"], "a").write(f"fixture HTTP {status} on attempt {k}\\n")
        raise urllib.error.HTTPError(req.full_url, status, "fixture transient response",
                                     {"Retry-After": "0", "x-should-retry": "true"},
                                     io.BytesIO(b'{"type":"error","error":{"type":"fixture"}}'))
    vals = [(float(d), float(v)) for d, v in NB.findall(prompt)]
    if vals:
        x = sum(v / d ** 2 for d, v in vals) / sum(1 / d ** 2 for d, v in vals)
        x *= 2.2 if re.search(r"smoke plume over this location: (Medium|Heavy)", prompt) else 1.05
    else:
        x = 12.0
    x *= 1 + 0.08 * (((k * 37) % 11) - 5) / 5
    if FAIL and FAIL.search(prompt):
        text = "I cannot estimate that value."
    elif k == 257:
        text = '{"pm25_ug_m3": "41"}'
    else:
        text = json.dumps({"pm25_ug_m3": round(x, 1)})
    model = MODEL if MODE == "ok" else MODEL + "-substituted"
    return Reply(json.dumps({"id": f"fixture_{k}", "model": model, "stop_reason": "end_turn",
                             # v13: a thinking block holding a number first; the generator must ignore it
                             "content": [{"type": "thinking", "thinking": 'maybe {"pm25_ug_m3": 999}'},
                                         {"type": "text", "text": text}],
                             "usage": {"input_tokens": 1, "output_tokens": 1}}).encode())


urllib.request.urlopen = fake_urlopen
os.environ["HIDDEN_EXTREMES_TRANSPORT"] = "synthetic_fixture"  # v18.1: rows are labelled synthetic
sys.argv = [SCRIPT] + REST
runpy.run_path(SCRIPT, run_name="__main__")
