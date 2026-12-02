# The Token Reporter for Claude, Codex, Cursor and other AI assistants

**What to do in AI this week, for you.** [The Token Reporter](https://tokenreporter.ai) reads AI news, trending open-source projects, models, videos and events three times a day and turns each one into a ready-made action for 21 kinds of readers. This plugin brings that into your AI assistant. It learns who you are and which AI tools you use, then suggests up to five things worth your time: things to try, update, watch, attend or check.

It has two parts:

- **The skill** (`skills/token-reporter`): asks a few questions about you once, can check your AI setup (read-only), and picks actions for you from the week's news.
- **The connector** (`https://tokenreporter.ai/mcp`): searches the last 30 days of AI news and the open-source AI projects we track, by meaning ("an open-source app to transcribe meetings", "anything new on MCP").

## Install

**Claude Code**

```
/plugin marketplace add tokenreporter/token-reporter-skill
/plugin install token-reporter@token-reporter
```

**Codex, Cursor, Gemini CLI and other agents** (via [skills.sh](https://skills.sh))

```
npx skills add tokenreporter/token-reporter-skill
```

**claude.ai:** download the skill from [tokenreporter.ai/for-you](https://tokenreporter.ai/for-you) and upload it under Settings → Capabilities → Skills. To add the connector, open Settings → Connectors → Add custom connector and enter `https://tokenreporter.ai/mcp`.

**ChatGPT:** add `https://tokenreporter.ai/mcp` as a connector (developer mode), or use The Token Reporter GPT.

**Any MCP client:** a streamable-HTTP server at `https://tokenreporter.ai/mcp`, no sign-in.

## Things to ask

- "What's new in AI for me this week?"
- "Is anything in my AI setup out of date or about to break?"
- "Which new open-source models can my laptop actually run?"
- "Anything new on MCP lately?"
- "Find me an open-source tool to turn my videos into blog posts."
- "I'm a teacher. What AI news matters for my classroom this week?"
- "Any AI events near me soon?"

## Connector tools

| Tool | What it does |
|---|---|
| `search` | Searches the last 30 days of AI news, models, videos and events, and the open-source AI repos we track, by meaning. Filters: kind, days, persona, language, minimum stars. |
| `this_week` | The best items of the last 7 days with an action for each persona, plus recent model retirements, security fixes and breaking changes. |
| `today` | Today's edition only. |

All tools are read-only.

## Privacy

- **The skill:** your profile (`~/.token-reporter/profile.md`) and history stay on your computer. The setup check (`scripts/scan_setup.py`) is read-only and prints only names and versions: AI apps, tools, models, which API key *names* are set (never their values), and your project's AI libraries. It sends nothing anywhere. The only network requests it makes are downloads from tokenreporter.ai.
- **The connector:** it receives your search words and filters, and nothing else. We do not log or store queries, and there are no accounts.

Full policy: [tokenreporter.ai/privacy](https://tokenreporter.ai/privacy).

## Support

Open an issue in this repository, or email admin@tokenreporter.ai.

MIT licensed.
