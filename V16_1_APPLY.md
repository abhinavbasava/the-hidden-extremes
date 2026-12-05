# Applying the v16.1 working tree to GitHub

This ZIP contains the complete project source tree for v16.1, without `.git` history. It is based on the v16 PR #4 head tree at commit:

`033d3b0a8895bbd0a2345a6cbbdfcc559877f235`

The v16.1 source includes the original v16.1 implementation plus the Dec 2 candidate-only FRM/FEM/ARM suitability correction and the updated literature audit.

## Safe application procedure

1. Fetch `origin` and create a new branch from `claude/v16-release`, not from `main`:
   `git checkout -b claude/v16.1-release origin/claude/v16-release`
2. Extract this ZIP to a temporary directory.
3. Compare the extracted project tree with the branch. Copy the project files over the branch working tree, excluding any `.git` directory.
4. Inspect `git status`, `git diff --stat`, and `git diff --check`.
5. Run the self-test, full unit suite and end-to-end suite in an environment that has all pinned dependencies from `requirements.txt`.
6. Open a PR from `claude/v16.1-release` to `main`. Do not merge until the team has reviewed the diff and CI results.

Do not apply the old `the-hidden-extremes-v16.1.patch` on top of this ZIP: the ZIP already contains those changes. Do not apply this tree directly to `main`.

## Scientific release gates still open

This code release does not authorize confirmatory generation. `PROTOCOL_APPROVAL.md` remains unapproved. The raw 2018-2025 AQS method-code inventory, date-ranged primary-monitor periods, collocation evidence, 56 independent human reviews, radius decision/rebuild, live API smoke test, memorization probe, 750-request throughput pilot, and actual confirmatory AI run remain outstanding.
