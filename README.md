# AutonomousForge

Reusable autonomous software-engineering agent built with PydanticAI. Give it a natural-language project brief; it plans, writes files, runs allowlisted commands, creates project-local Python utilities, tests and repairs the project, and optionally publishes it to GitHub.

## Model configuration

Configure the model using AGENT_MODEL in .env.

Gemini:
AGENT_MODEL=google:gemini-3.8-flash

DeepSeek:
AGENT_MODEL=deepseek:deepseek-flash

Set the corresponding API key:
GOOGLE_API_KEY or HILINKUP_API_KEY.

## Setup (PowerShell)
```powershell
cd autonomousforge
uv sync
Copy-Item .env.example .env
# Edit .env and set GOOGLE_API_KEY
uv run python main.py --check
```

Default model: `google:gemini-3.8-flash`. Model availability and free-tier quotas vary; change `AGENT_MODEL` in `.env` if necessary.

## Run
```powershell
uv run python main.py "Create a pixelated 2D fire animation, render MP4 and GIF, add tests and documentation."
uv run python main.py "Build a small FastAPI task manager" --name task-manager --publish
uv run python main.py --resume TASK_ID
```

Generated projects go under `workspaces/`, separate from this framework. GitHub publication is opt-in and private by default. Set `GITHUB_VISIBILITY=public` only when you intentionally want a public repository.

## Included
- PydanticAI model integration and tool-calling loop
- Workspace-scoped file read/write/list tools
- Restricted subprocess runner (no shell; executable allowlist)
- Dynamic project-local Python tool creation and execution
- SQLite task records, logs, execution limits, Git initialization
- Optional GitHub CLI publishing
- Unit tests that do not call an LLM

## Safety limitations
This is a developer starter, **not a hardened sandbox**. Path checks constrain file tools, and command execution uses an executable allowlist without a shell. However, generated Python executed as your Windows user can still access files and network resources available to that user. Do not use it for untrusted tasks on a machine containing sensitive data. For stronger isolation, run it inside a disposable VM/container with restricted mounts, network policy, and resource limits. The agent never receives your Google API key in generated-project subprocess environments.

## Tests
```powershell
uv run pytest
uv run ruff check .
```

## Architecture
`main.py` → CLI → runner → PydanticAI agent + tools → project workspace. SQLite stores task metadata. Generated utilities live in each project's `.agent_tools/`.
