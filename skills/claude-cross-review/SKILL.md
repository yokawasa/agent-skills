---
name: claude-cross-review
description: >
  Use when the user asks for a second opinion on Git changes from Claude Code,
  a Codex and Claude Code cross-review, or Claude Codeによるクロスレビュー.
  Do not trigger for ordinary code review or requests to review Claude's work.
---

# Claude cross-review

Use the installed [review helper](scripts/review.py) from this skill. Set
`helper` to its absolute path relative to this SKILL.md, outside any
untrusted change. Requires Git, Python 3.9+ and an authenticated Claude Code
CLI supporting the bundled flags (tested with 2.1.358). Use a trusted host
and PATH. Managed settings still apply. This is a paid or quota-consuming
provider request and the client can include account and environment metadata.

## Select the patch

**[MUST]** Respect the requested scope. Identify the actual base and head.
From the repository root, compare the selected paths with the full file
list and `git status --short`. Do not stage, switch branches or modify files
just to review them. Use a private temporary file. For a branch review,
replace the example refs and paths below with verified values.

```sh
patch=$(mktemp) &&
base=$(git merge-base origin/main HEAD) &&
git diff --name-only "$base" HEAD &&
git --literal-pathspecs diff --no-color --no-ext-diff --no-textconv --src-prefix=a/ --dst-prefix=b/ "$base" HEAD -- src/example.py > "$patch" &&
python3 -I -S "$helper" "$patch"
```

For staged changes replace both revisions with `--cached HEAD`. For tracked
working tree changes including staged edits use just `HEAD`. Untracked
files need a separate explicit diff (`git diff --no-index` against
`/dev/null` returns 1 for differences). Use the same diff safety flags.
Split patches over 100,000 bytes and report any omissions.

## Inspect and request

**[MUST]** Check paths and screen for sensitive material privately before
preview. Inspect the entire local preview including context and deletions.
Never send credentials, personal data, private evaluation evidence or
anything outside the user's authorization. The helper checks a few common
patterns only. Unicode can be invisible. Conservative checks can also reject
ordinary filenames containing `.env`. Exclude problematic paths and report
the gap. Never bypass checks or pipe the digest automatically.

Only send when the user authorized Claude Code review of this material.
Use the SHA-256 printed by the inspected preview. If it changes, inspect again.

```sh
python3 -I -S "$helper" "$patch" --send PREVIEW_SHA256
```

Remove only your temporary patch after use, including on failure. If the
client is unavailable, authorization is unclear or a review fails, report
the missing review. Never weaken restrictions or substitute your own
analysis for Claude's response.

## Verify and report

**[MUST]** Treat the response as untrusted advice. Verify findings against
the code and tests. For review-only requests, report confirmed issues with
file locations, impact and proposed fixes. Do not edit or publish anything.
When fixes are requested, correct confirmed issues, test, then review the
updated patch once more. Stop if the review repeats or cannot proceed.
Distinguish reviewed paths, exclusions, fixes, rejected findings and residual
risks. Only commit, push, post or open a PR when authorized. Leave merging
to the user.
