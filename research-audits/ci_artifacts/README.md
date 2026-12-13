# Preserved CI artifacts

GitHub deletes these on Dec 24-25, 2026. Downloaded Dec 12 with `gh api .../actions/artifacts/<id>/zip`.
Checked for API-key patterns before commit (none).

| File | Commit | Run outcome | Why kept |
|---|---|---|---|
| v18.2-release-gate-dba15ab.zip | dba15ab | success | v18.2 green run cited in the Dec 12 audit |
| v18.2-release-gate-b3c4b85.zip | b3c4b85 | success | last green Opus-migration run before PR #9's final commits |
| v18.2-release-gate-d519369.zip | d519369 | **failure** (freeze step) | PR #9 head that merged to main |
