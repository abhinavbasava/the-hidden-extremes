# Draft: when do AI-generated air-quality values need independent checking? (v18 skeleton)

Status: **structure only.** Every cell marked [RESULT] must come from the completed, approved experiment.
Nothing here is a finding, and the finished version must not claim operational validation. It states
where the study's evidence supports or does not support relying on a general-purpose model's numbers.

| Situation (from the study's strata) | What the evidence must show | Draft guidance (fill from results) |
|---|---|---|
| Every nearby monitor reads low, the target is unknown (hidden-extreme setting) | arm B and regression recovery rates on hidden extremes, with the false-alarm price | [RESULT]: e.g., "treat as a prompt to deploy a sensor, never as a reading" |
| Nearest monitor far away (distance strata) | miss and false-alarm rates by nearest-neighbor band | [RESULT] |
| Heavy vs medium HMS smoke | rates by plume density | [RESULT] |
| Model answers vary across repeats | share of high days where repeats straddle 35.5 | [RESULT]: e.g., "a straddling answer needs a measurement" |
| Model refuses or returns no number | unavailable share on high and low days | [RESULT] |
| Possible memorization of public data | probe result vs permutation null | [RESULT] |

Use in the competition: one compact version in Conclusions (portfolio) and as the Ethical lens on the
poster. It helps Conclusions, Next Steps, Creativity and Impacts at once, without new methods.
