"""Pinned model/API settings for reproducible Hidden Extremes runs.

Anthropic's API model documentation is authoritative for the supported model ID,
adaptive-thinking behavior, effort levels, API version, and token ceilings. The
minimum max_tokens values below are conservative project guardrails, not Anthropic
API requirements. They reserve room for hidden reasoning plus the short answer.
"""
OPUS_55_MODEL_ID = "claude-opus-5-5"
ANTHROPIC_API_VERSION = "2026-10-21"
OPUS_55_TRAINING_CUTOFF = "2026-06"
OPUS_55_MAX_OUTPUT_TOKENS = 128_000

# Project guardrails for a one-number task. Increase these if the smoke test or
# calibration shows max_tokens stops. Thinking tokens count toward max_tokens.
OPUS_55_MIN_MAX_TOKENS = {
    "medium": 2_048,
    "high": 4_096,
    "xhigh": 8_192,
    "max": 16_384,
}


def opus_55_setting_problems(model, api_version, temperature, effort, thinking, max_tokens):
    """Return fail-closed configuration problems for Claude Opus 5.5.

    The calibration may compare medium/high/xhigh/max, but effort must be explicit.
    Opus 5.5 always uses adaptive thinking; disabled and between_tools are not valid
    substitutes. Confirmatory selection is frozen only after development calibration.
    """
    if model != OPUS_55_MODEL_ID:
        return []

    problems = []
    if api_version != ANTHROPIC_API_VERSION:
        problems.append(
            f"Claude Opus 5.5 requires the project-pinned Anthropic API version "
            f"{ANTHROPIC_API_VERSION!r}"
        )
    if temperature != "omit":
        problems.append(
            "Claude Opus 5.5 requests must omit temperature under the project API configuration"
        )
    if effort not in OPUS_55_MIN_MAX_TOKENS:
        problems.append(
            "Claude Opus 5.5 requires an explicit effort from medium, high, xhigh, or max; "
            "do not rely on the model default"
        )
    if thinking != "adaptive":
        problems.append(
            "Claude Opus 5.5 requires thinking='adaptive'; thinking is always on and "
            "disabled/between_tools are not permitted for this project"
        )
    if isinstance(max_tokens, bool) or not isinstance(max_tokens, int):
        problems.append("Claude Opus 5.5 max_tokens must be an explicit integer")
    elif max_tokens > OPUS_55_MAX_OUTPUT_TOKENS:
        problems.append(
            f"Claude Opus 5.5 max_tokens cannot exceed {OPUS_55_MAX_OUTPUT_TOKENS}"
        )
    elif effort in OPUS_55_MIN_MAX_TOKENS and max_tokens < OPUS_55_MIN_MAX_TOKENS[effort]:
        problems.append(
            f"Claude Opus 5.5 effort={effort!r} requires the project's conservative "
            f"max_tokens floor of {OPUS_55_MIN_MAX_TOKENS[effort]}"
        )
    return problems
