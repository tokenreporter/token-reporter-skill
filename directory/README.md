# The Token Reporter

**What to do in AI this week, for you.** A personal AI briefing for Claude from [The Token Reporter](https://tokenreporter.ai), which reads AI news, trending open-source projects, models, videos and events three times a day and turns each one into a ready-made action for 21 kinds of readers, from developers and founders to teachers and lawyers.

This plugin bundles:

- **The `token-reporter` skill**: the method. It learns who you are and what you use, checks your setup, and picks what to do.
- **The Token Reporter connector** (`https://tokenreporter.ai/mcp`): the data. Tools `search` (the last 30 days and the open-source AI projects we track, by meaning), `this_week` and `today`. Read-only, no account.

## Install

Add it from the Claude Directory, or in Claude Code:

```
/plugin install token-reporter --marketplace tokenreporter/token-reporter-skill
```

## What it does

1. **Knows you.** Asks once which of 21 personas fit you, what you are working on, which AI tools you use and where you are (for events), and keeps a small profile you can edit.
2. **Learns your setup, read-only.** With your permission: your AI tools and their versions, configured models, local models, your project's languages and AI libraries, and your hardware. Names and versions only; it never opens files that hold keys and sends nothing about your machine anywhere.
3. **Checks your setup first.** Flags recent model retirements, security fixes and breaking changes that affect something you actually use, with the fix and the deadline.
4. **Picks up to five actions** from the last week (try, update, watch, attend, check), matched to what you use and can run, and says why each one fits you.
5. **Answers "anything new on X?"** by searching the last 30 days by meaning.
6. **Helps you act safely.** Shows the exact command first and never installs, changes a config or signs you up for anything without your yes.

## Try

- "What's new in AI for me this week?"
- "Is anything in my setup about to break?"
- "Find me an open-source tool to transcribe meetings."
- "Anything new on MCP lately?"

## Privacy

No account, no tracking, queries are not stored. Your profile and history stay on your computer (`~/.token-reporter/`). See https://tokenreporter.ai/privacy.

## Support

Open an issue at https://github.com/tokenreporter/token-reporter-skill/issues or email admin@tokenreporter.ai.

This is the Claude Directory edition: the same plugin as the repository root, without its two helper scripts (the root version runs a script for the setup scan and keeps keyword search for when the connector is not available).
