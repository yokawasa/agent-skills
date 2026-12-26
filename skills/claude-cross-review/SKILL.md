---
name: claude-cross-review
description: >
  Use when the user asks for a second opinion on Git changes from Claude Code,
  a Codex and Claude Code cross-review, or Claude Codeによるクロスレビュー,
  including requests to publish that review on a GitHub pull request.
  Do not trigger for ordinary code review or requests to review Claude's work.
---

# Claude cross-review

Use the installed [review helper](scripts/review.py) from this skill. Set
`helper` to its absolute path relative to this SKILL.md, outside any
untrusted change. Requires Git, Python 3.9+ and an authenticated Claude Code
CLI supporting the bundled flags (tested with 2.1.358). Use a trusted host
and PATH. Managed settings still apply. This is a paid or quota-consuming
provider request and the client can include account and environment metadata.

## Choose the mode

**[MUST]** Select the mode from the user's request. These are skill instructions,
not flags to pass to the Python helper.

- `local` (default) returns the review in chat. A PR number, URL or request
  to review a PR alone never authorizes posting. A no-post instruction
  overrides GitHub mode. For preview only, stop before sending to Claude.
- `github` publishes a review on one identified PR when the user explicitly
  requests this mode (e.g. `$claude-cross-review github PR #42` or
  `PR #42 を github モードでレビュー`) or asks to post the review.
  Read the reference before selecting the patch. For a reply to one
  existing thread, follow its single-thread procedure first. Skip Claude
  unless a fresh review was requested. Keep Claude tool-free in both modes.
  The calling agent handles GitHub separately.

| Reference | Contents | When to read |
| --- | --- | --- |
| [GitHub review](references/github_review.md) | PR targeting, inline comments, replies and follow-up | `github` mode only |

Neither mode grants permission to edit, commit or push. Follow the user's
separate instructions for those actions. Leave approval, thread resolution
and merging to humans.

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
file locations, impact and proposed fixes. Do not edit the code. In
`github` mode, post the initial review before making any requested fixes.
When fixes are requested, correct confirmed issues and test. Re-review a
changed patch once, even if the fixes stay local. Report unpublished
changes and their review only in chat. On GitHub say that fixes were not
pushed. Do not repeat an unchanged review. Stop if unable to proceed.
Distinguish reviewed paths, exclusions, fixes, rejected findings and residual
risks. In `github` mode, follow the reference for replies and the final
summary. Return links to published reviews and note any failed posts.
