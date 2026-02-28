# PersonalAgents

Multi-agent Python workspace built with [Agno](https://github.com/agno-agi/agno).

## What is in this repo

- `SecondMentalModel`: single-agent setup (`charlie-agent`) focused on decision support using mental models from markdown knowledge files.
- `ZoeGeneralAgent`: team setup (`zoe-team`) with specialist members for finance, math, web research, and writing.

## Project structure

```text
PersonalAgents/
├─ SecondMentalModel/
│  ├─ server.py
│  ├─ client_discord.py
│  └─ mentalmodels/
├─ ZoeGeneralAgent/
│  ├─ server.py
│  ├─ client_discord.py
│  ├─ skills/
│  └─ tmp/
├─ requirements.txt
└─ .env
```

## Prerequisites

- Python 3.10+
- Ollama running locally (or compatible remote config)
- API keys/tokens for tools you use

## Install

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Environment variables

Create/update `.env` in repo root:

```env
# Discord bots
DISCORD_CHARLIE_BOT_TOKEN=...
DISCORD_ZOE_BOT_TOKEN=...

# Tool/model providers
GROQ_API_KEY=...
TAVILY_API_KEY=...
```

Optional variables (only if your local setup needs them):

```env
OPENAI_API_KEY=...
```

## Run services

Run each service in its own terminal.

### Charlie (`SecondMentalModel`)

Start API server on `http://localhost:7018`:

```bash
cd SecondMentalModel
python server.py
```

Run Discord client:

```bash
cd SecondMentalModel
python client_discord.py
```

### Zoe (`ZoeGeneralAgent`)

Start API server on `http://localhost:7777`:

```bash
cd ZoeGeneralAgent
python server.py
```

Run Discord client:

```bash
cd ZoeGeneralAgent
python client_discord.py
```

## Runtime notes

- Both projects store memory/state in local SQLite files under `tmp/`.
- `SecondMentalModel` builds/uses LanceDB at `SecondMentalModel/tmp/lancedb`.
- `SecondMentalModel` ingests markdown files from `SecondMentalModel/mentalmodels/` on startup with `skip_if_exists=True`.
- Zoe team currently includes: `finance_agent`, `math_agent`, `web_agent`, `writing_agent`.

## Troubleshooting

- Import errors: ensure virtual env is activated and dependencies are installed.
- Empty or failed tool calls: validate API keys in `.env`.
- Discord bot does not respond: verify token, message content intent, and that the matching local server is running.
