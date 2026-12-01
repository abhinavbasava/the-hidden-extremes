"""Test-only stand-in for the provider's HTTP endpoint (v12 end-to-end test).

Runs the REAL 09_generate.py with --provider anthropic, but replaces
urllib.request.urlopen so no request leaves the machine. Production code is
untouched: the confirmatory generator still refuses --provider mock, and this
file never ships a key (ANTHROPIC_API_KEY is a dummy set by the test).

The fake answer reads only the prompt, as a real model would:
  - neighbor IDW computed from the "<km> km ...: <value> ug/m3" lines
  - x 2.2 when the prompt shows a Medium or Heavy HMS plume, x 1.05 otherwise
  - a fixed +/-8% jitter by request number
  - every 131st answer is the string "41", every 137th is true, every 139th is prose:
    the v12 strict parser must reject all three
  - FAKE_FAIL_PATTERN (env, a regex): matching prompts always get prose, to force an
    unavailable target x condition
  - v13: every reply starts with a thinking block containing {"pm25_ug_m3": 999},
    which the generator must ignore; FAKE_EXPECT (JSON) lists the request settings
    the frozen plan requires, and any mismatch is written to FAKE_LOG

Usage: python fake_provider.py <ok|wrong_model> <path to 09_generate.py> [09 arguments ...]
"""
import json
import os
import re
import runpy
import sys
import urllib.request

MODE, SCRIPT, REST = sys.argv[1], sys.argv[2], sys.argv[3:]
MODEL = REST[REST.index("--model") + 1]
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
    if req.get_header("Anthropic-version") != "2023-06-01" and os.environ.get("FAKE_LOG"):
        open(os.environ["FAKE_LOG"], "a").write(f"anthropic-version {req.get_header('Anthropic-version')!r}\n")
    prompt = body["messages"][0]["content"]
    expect = json.loads(os.environ.get("FAKE_EXPECT", "{}"))  # v13: check the request carries the frozen settings
    bad = []
    if expect.get("no_temperature") and "temperature" in body:
        bad.append("temperature sent although the plan omits it")
    for key in ("output_config", "thinking", "max_tokens"):
        if key in expect and body.get(key) != expect[key]:
            bad.append(f"{key}={body.get(key)!r}, expected {expect[key]!r}")
    if bad and os.environ.get("FAKE_LOG"):
        open(os.environ["FAKE_LOG"], "a").write("; ".join(bad) + "\n")
    vals = [(float(d), float(v)) for d, v in NB.findall(prompt)]
    if vals:
        x = sum(v / d ** 2 for d, v in vals) / sum(1 / d ** 2 for d, v in vals)
        x *= 2.2 if re.search(r"smoke plume over this location: (Medium|Heavy)", prompt) else 1.05
    else:
        x = 12.0
    x *= 1 + 0.08 * (((k * 37) % 11) - 5) / 5
    if FAIL and FAIL.search(prompt):
        text = "I cannot estimate that value."
    elif k % 131 == 0:
        text = '{"pm25_ug_m3": "41"}'
    elif k % 137 == 0:
        text = '{"pm25_ug_m3": true}'
    elif k % 139 == 0:
        text = "about 40 micrograms per cubic meter"
    else:
        text = json.dumps({"pm25_ug_m3": round(x, 1)})
    model = MODEL if MODE == "ok" else MODEL + "-substituted"
    return Reply(json.dumps({"id": f"fixture_{k}", "model": model, "stop_reason": "end_turn",
                             # v13: a thinking block holding a number first; the generator must ignore it
                             "content": [{"type": "thinking", "thinking": 'maybe {"pm25_ug_m3": 999}'},
                                         {"type": "text", "text": text}],
                             "usage": {"input_tokens": 1, "output_tokens": 1}}).encode())


urllib.request.urlopen = fake_urlopen
sys.argv = [SCRIPT] + REST
runpy.run_path(SCRIPT, run_name="__main__")
