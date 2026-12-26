# agent-skills

This is a repository of [Agent Skills](https://agentskills.io) that I've developed. Note that this repository is unofficial and still in beta.

## Skills

The following table lists the skills currently available in this repository. More skills will be added over time.

| Skill Name | Description |
|------------|----------------------------------------------------------------------------------|
| [claude-cross-review](./skills/claude-cross-review) | Ask Claude Code for an independent review of selected Git changes, then verify findings in your coding agent. Requires Python 3.9+ and an authenticated Claude Code CLI.<br> Relevant links: [claude-cross-review: An Agent Skill that asks Claude Code to review your work from Codex](https://yokawasa.github.io/posts/claude-cross-review-en/)|
| [digital-agency-api-guide](./skills/digital-agency-api-guide) | A skill for supporting Web API design, review, and specification generation based on the Digital Agency’s “[API Technical Guidebook (デジタル庁「APIテクニカルガイドブック」)](https://www.digital.go.jp/assets/contents/node/basic_page/field_ref_resources/fe5f0631-c978-42db-8416-6759cfa7e53a/f6ca1b7b/20241001_policies_development_management_outline_04.pdf)” published on Sept 30, 2024.|
| [japanese-tech-writing](./skills/japanese-tech-writing) | Writing and editing norms for Japanese technical documents (book chapters, articles, explainers) — formatting, paragraph-level argument structure, rigor, reader load, voice, restraint in rhetoric, and avoiding LLM-sounding filler. Based on [k16shikano's original SKILL.md](https://gist.github.com/k16shikano/fd287c3133457c4fd8f5601d34aa817d) (Unlicense), with additional points from real editing sessions added by [@yokawasa](https://github.com/yokawasa). |

## How to Install/Update Skills

### Install

```bash
npx skills add yokawasa/agent-skills --skill <skill-name>

# Or install for a specific agent (Claude Code, Codex, etc.)
npx skills add yokawasa/agent-skills --skill <skill-name> -a claude-code
npx skills add yokawasa/agent-skills --skill <skill-name> -a codex

# To use skill across all projects, add `-g`
npx skills add yokawasa/agent-skills --skill <skill-name> -a codex -g
```

For example, to install the `digital-agency-api-guide` skill:

```bash
npx skills add yokawasa/agent-skills --skill digital-agency-api-guide
```

For a Claude Code review from Codex:

```bash
npx skills add yokawasa/agent-skills --skill claude-cross-review
```

**Local mode** (default) keeps the review in chat.

```text
$claude-cross-review Review this branch against origin/main and verify findings without editing files.
```

**GitHub mode** posts a comment-only review through your connected GitHub
account. Replace the example PR with your own.

```text
$claude-cross-review github https://github.com/OWNER/REPO/pull/123
```

For a full review and repair cycle, ask explicitly for changes and a push.

```text
$claude-cross-review github PR #123. Fix confirmed issues, test and push to the PR branch.
Reply in each thread and post Claude Code's follow-up review. Leave threads open.
```

This mode requires a GitHub connection with permission to comment. The
[posting procedure](./skills/claude-cross-review/references/github_review.md)
distinguishes Claude Code findings from the calling agent's replies.
It runs on demand without GitHub Actions.

The helper previews the patch locally. Sending it uses your Claude account and shares the selected diff with the provider.

### List Skills

List available skills in this repository (without installing):

```bash
npx skills add yokawasa/agent-skills --list
```

List skills already installed on your machine:

```bash
npx skills list
```

### Update / Delete

```bash
# Update
npx skills update <skill-name>
# Delete
npx skills remove <skill-name>
```

## Contributing

If you find any mistakes or areas for improvement, feel free to submit a pull request! If you have any questions or suggestions, please open an issue.

## License

[MIT](./LICENSE)
