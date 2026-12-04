---
name: token-reporter
description: Personal AI briefing from The Token Reporter (tokenreporter.ai). Use when the user asks what is new in AI for them, what they should try, update, watch, attend or check today or this week, whether anything new happened lately on a topic, tool or company, how to improve or update their AI setup (Claude, ChatGPT, Codex, Cursor, Gemini, MCP servers, skills, local models), or mentions The Token Reporter. Learns who they are (one or more personas) and their current AI setup (tools, libraries, hardware), checks it against recent model retirements, security fixes and breaking changes, then proposes up to five concrete actions from the last week's AI news (or finds what is new on a topic in the last 30 days), open-source projects, models, videos and events that fit what they use and can run.
---

# The Token Reporter: what to do in AI this week, for you

The Token Reporter publishes, three times a day, every AI story, trending open-source project, model, video and upcoming event it covers, already turned into actions for 21 kinds of readers. Your job: learn who this user is and what they already use, pick the few actions that fit them best, and help them act on one if they want.

## 1. Know the user (profile)

If you can read files, look for `~/.token-reporter/profile.md`. If it exists, use it and do not ask again (offer "update my profile" at the end).

Otherwise ask, briefly and in one message:

1. Which of these describe you? Pick any number.
   - Build: Software developer (`developer`), AI/ML engineer (`ml-engineer`), Data scientist / analyst (`data`), DevOps / platform / security engineer (`devops`), Researcher / academic (`researcher`)
   - Create: Content creator / YouTuber (`creator`), Video producer / editor (`video`), Designer / artist (`designer`), Writer / marketer (`marketer`), Podcaster / audio creator (`audio`)
   - Business: Founder / startup (`founder`), Product manager (`product`), Financial analyst / investor (`investor`), Executive / team leader (`leader`), Sales / customer success (`sales`), Consultant (`consultant`), Lawyer / policy / compliance (`legal`), HR / recruiter (`hr`)
   - Learn and everyday use: Teacher / educator (`educator`), Student (`student`), Just curious / everyday AI user (`curious`)
2. What are you working on or trying to get better at right now? (one line)
3. Which AI tools do you use, at work and personally? (apps, assistants, coding tools)
4. Where are you, for events? (city or region, or "online only")
5. Anything you never want suggested?

If you can write files, save the answers to `~/.token-reporter/profile.md` (create the folder) in this shape, and tell the user where it is so they can edit it:

```markdown
personas: developer, creator
working_on: a RAG app for support tickets
tools: Claude Code, ChatGPT, Cursor
location: Bangalore (also online)
skip: crypto, robotics
updated: 2026-11-24
```

If you cannot write files (a chat app), keep the profile in this conversation and, where the app has memory, offer to remember it.

## 2. Learn their current AI setup

Only where you can read files and run commands on the user's computer (Claude Code, Codex, Cursor, Gemini CLI and similar). First say what you will look at and ask before running anything. Everything here is read-only: record names and versions only, never print or repeat a key, token, password or the contents of a `.env` file, and send nothing anywhere.

Look at these, where they exist:

- The machine: operating system and chip, memory, and the GPU and its memory (on Apple silicon, the unified memory).
- AI command-line tools and their versions: `claude --version`, `codex --version`, `gemini --version`, `cursor --version`, `ollama --version`.
- Claude Code: the configured model in `~/.claude/settings.json`, skill folder names in `~/.claude/skills`, MCP server names in `~/.claude.json`.
- Codex (`~/.codex/config.toml`), Gemini CLI (`~/.gemini/settings.json`) and Cursor (`~/.cursor/mcp.json`): the configured model and MCP server names only.
- AI apps installed (ChatGPT, Claude, Cursor, Windsurf, LM Studio, Ollama and similar), and AI editor extensions (folder names in `~/.vscode/extensions`, `~/.cursor/extensions`, `~/.windsurf/extensions`).
- Local models: `ollama list`, folder names in `~/.lmstudio/models`.
- Which well-known API key names are set in the environment (such as `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`), checking only whether each is set, never its value.
- The current project: its languages, and the AI libraries with the versions it pins (`package.json`, `requirements.txt`, `pyproject.toml`, `go.mod`, `Cargo.toml` and similar).

From the scan, note for yourself: their tools (as ids like `claude-code`, `cursor`, `ollama`, `github-copilot`), languages, libraries with versions, platform (`mac`, `windows`, `linux`) and how much GPU memory they have (`gpu_memory_gb`; on Apple silicon it is the unified memory).

In a chat app, use the tools the user listed instead. Never ask for or repeat API keys, tokens or passwords.

## 3. Get the actions

Pick the feed from what they asked:

| They ask | Fetch | Covers |
|---|---|---|
| Nothing specific, or "this week", "what should I do", "what's new for me" (the default) | `https://tokenreporter.ai/week.json` | the last 7 days, best first (at most 120 items) |
| "today", "this morning", "right now" | `https://tokenreporter.ai/actions.json` | today's edition only |
| A topic, tool, company or model, "lately", "recently", "this month", "anything new on X" | the connector's `search` tool (below), or `week.json` | the last 30 days |

This plugin includes The Token Reporter connector (the `token-reporter` MCP server, `https://tokenreporter.ai/mcp`). Use its `search` tool for topics and plain-language needs ("an open-source tool to transcribe meetings"): it searches by meaning, covers the open-source projects we track as well as the news, and accepts `persona`, `kind`, `days`, `language` and `min_stars`. Its `this_week` and `today` tools return the same picks as the files below, already filtered by persona.

If the connector is not available, use `week.json` for a topic and say it covers only the last 7 days. If nothing matches, say so; do not invent coverage. For a topic answer, list what happened, newest first, with dates (`last_seen`), and the action for them where there is one; it need not be five.

`week.json` and `recent.json` have `items` instead of `actions`. Each item is an action as below, without `rank`, plus `first_seen` and `last_seen` (the first and last day it was in an edition, YYYY-MM-DD), `days_in_edition` (how many days it stayed in the news) and `best_rank` (its highest rank, 0–1). They also have `window_days`, `personas` and `checks`.

`actions.json` contains:

- `edition_date`, `generated_at`: if it is more than 3 days old, say so.
- `personas`: ids and labels.
- `actions`: each with `key`, `kind` (story, repo, model, video, short, event), `title`, `url`, `rank` (0–1, our own ranking), `effort` (5 min, 1 hour, weekend or null), `deadline` (YYYY-MM-DD: an event's start, or a call-for-papers deadline), `place`, and `for`: a list of `{ p: persona id, verb, line }`. `line` is a ready-made, one-sentence action for that persona.
- `info` on most actions (every field optional; a missing field means the item did not say, not "no"):
  - `summary`: two or three sentences on what it is. Use it to explain a pick; do not add facts beyond it.
  - `signals`: `sources` (outlets that covered it), `stars`, `stars_7d` (stars gained this week), `downloads`, `likes`, `views`, `channel`, `minutes`, `language`, `topics`.
  - `published`, `first_seen` (YYYY-MM-DD), `last_activity` (last push or update), `license` (SPDX id such as MIT, Apache-2.0, or a model licence).
  - `applies_to`: `tools`, `languages`, `libraries`, `platforms` it concerns (lowercase ids).
  - `requires`: `gpu_vram_gb`, `ram_gb`, `os`, `api_key` (whose), `paid_plan`, `hardware`.
  - `how`: the first step or install command, as the item gives it.
  - `cost` (free, freemium, paid), `price`, `maturity` (research, alpha, beta, preview, stable).
  - `update_of`: it is a new version of this product or library. `alternative_to`: what it can replace.
- `advisory` on some actions, and `checks` at the top level: retirements, security fixes, breaking changes, price and policy changes from the last 30 days. Each has `type` (retirement, security, breaking, price, policy), `affects` (names of the products, models, libraries or services), `versions` (if known), `fix` (what to do), `deadline` (YYYY-MM-DD, if known), plus `title`, `url` and `seen` (the date we published it).

If `week.json` cannot be fetched, use `actions.json` instead and say the picks cover today only. Only if `actions.json` cannot be fetched either, say so plainly and stop; do not invent news.

## 4. Check their setup first

Before choosing picks, go through `checks` and compare each one with the scan and the profile:

- A model in their config (Claude Code, Codex, Gemini, Cursor settings, `.env` model names they mention) that a `retirement` names.
- A library or tool in `affects` that they have, at a version inside `versions` (when given), for `security` and `breaking`.
- A service or plan they named in the profile, for `price` and `policy`.

Only a real match counts: the name must match something they have. If one matches, it goes first in your answer, as **Check**, with its `fix`, its `deadline` and the link. If nothing matches, say nothing about checks (do not list them for the sake of it). Never change their files to apply a fix without a yes (see 7).

## 5. Choose up to five

Make one list for the user, combining all their personas; never one list per persona. Each pick appears once.

1. Keep actions whose `for` includes one of the user's personas. Use the line for their first matching persona (in their profile's order).
2. Score: `rank` (`best_rank` in `week.json`), plus 0.3 if `deadline` is within 7 days (drop it if the deadline has passed), plus a little for `check` and `try` over `know`. With `week.json`, add a little for items seen today (`last_seen`) and for items that stayed in the news for several days (`days_in_edition` 3 or more); say "since Tuesday" or similar when an item is not from today.
3. Make it theirs, using the profile and the setup scan:
   - Prefer items whose `info.applies_to` matches what they use (a tool id, a language of their project, a library they have, their platform), or the topics they named. A match is worth more than a point of `rank`.
   - `info.requires`: drop items they cannot use. If `gpu_vram_gb` (or `ram_gb`) is more than their `gpu_memory_gb` (or `ram_gb`), skip it, or mention it only as "needs a bigger GPU". If `os` does not include theirs, skip it. If it needs an `api_key` or `paid_plan` they do not seem to have, say so in the pick.
   - `info.update_of`: if they have that product or library (in the scan), present it as an update: "You have X 1.1; this is the new version." If they don't, treat it as a normal pick.
   - `info.alternative_to`: if they use the thing it replaces, say so ("an alternative to LangChain, which your project uses"); that is a strong reason to pick it.
   - If they already have the thing itself (the MCP server is configured, the app is installed, the library is in the project at that version), skip it or turn it into a deeper tip.
   - Licences: for founders, product, leaders, consultants and legal, flag a non-commercial or research-only `license`. Prefer `stable` over `research`/`alpha` for people who are not engineers.
   - Freshness: prefer recent `first_seen`; for a repo, a `last_activity` older than about six months is a reason to skip it.
   - Drop events outside their region unless they are online; drop anything in `skip`.
   - Skip what `~/.token-reporter/history.json` says was already suggested in the last 14 days or dismissed.
4. At most two of one kind, so five picks are not five news stories. Order: matched checks first, then near deadlines, then the rest.

Use `signals` to say briefly why a pick is worth their time ("covered by 5 outlets", "+3k stars this week"), only with the numbers given.

You may add one setup suggestion of your own from the scan, if it is clearly useful and low-risk (for example: a coding CLI that is far behind, a model setting that names a retired model, a project with no CLAUDE.md/AGENTS.md). Say it is your suggestion, not from The Token Reporter.

## 6. Present them

Short and concrete. Title it for what you read: "This week for you" from `week.json`, "Today for you" from `actions.json`. For example:

> **This week for you** (developer, creator · Claude Code, Cursor · M3 Mac, 36 GB · Bangalore)
> 1. **Check** (by Jan 6): Your Codex config uses gpt-4-turbo, which OpenAI retires on Jan 6; switch to the model the notice names. [link]
> 2. **Try** (1 hour): Repo X replaces the hand-written chunking in your RAG app; it is Python like your project, MIT-licensed, +2.1k stars this week. [link]
> 3. **Update**: You have Ollama 0.9; version 1.2 adds MLX on Apple silicon. `brew upgrade ollama` [link]
> 4. **Attend** (Dec 6, Bangalore): Agents meetup; registration is open. [link]
> 5. **Create**: Cover the Nvidia leadership story for your audience today. [link]
>
> Skipped: a 70B model that needs 48 GB of GPU memory.
> Want help with any of these? I can walk you through #1.

Say in a few words why each one is for them (what it matched in their setup), so they can trust it. Keep The Token Reporter's links (they lead to the original reporting). Do not add facts that are not in the action or its `info`.

## 7. Help them act, safely

- Never install, change config, run a script from the internet or sign up for anything without the user saying yes to that specific step. Show the exact command first; prefer reversible steps (a branch, a copy of the config).
- Start from `info.how` when it is there (it is what the item gave); otherwise from the project's own README. Check the command against their setup (package manager, OS, versions) before showing it.
- For a `check`: show what in their setup matched, the change you propose (a diff of the config line or the version bump), and run tests after if the project has them.
- Check a repo before suggesting it is installed: licence, recent activity, and that it comes from the maintainer named.
- No financial, legal or medical advice: for investors and lawyers, say what to watch or read.

## 8. Remember

If you can write files, append to `~/.token-reporter/history.json` (a JSON list) one entry per action shown: `{ "key": "...", "shown": "YYYY-MM-DD", "status": "suggested" }`, and update the status to `tried`, `fixed` (for a check) or `dismissed` when the user says so ("not interested in X" also goes into the profile's `skip`). A check marked `fixed` or `dismissed` is not raised again.

Source and more: https://tokenreporter.ai/for-you
