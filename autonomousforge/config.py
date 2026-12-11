import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

MODEL_PRIORITY = [
    "google:gemini-3.8-flash",
    "google:gemini-3.5-flash",
    "google:gemini-3.5-flash-lite",
    "google:gemini-3.1-flash-lite",
]

load_dotenv()


@dataclass(frozen=True)
class Settings:
    model: str = os.getenv("AGENT_MODEL", "google:gemini-3.8-flash")

    hilinkup_api_key: str = os.getenv("HILINKUP_API_KEY", "")
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")

    workspace_root: Path = field(
        default_factory=lambda: Path(os.getenv("AGENT_WORKSPACE", "workspaces")).resolve()
    )
    max_requests: int = int(os.getenv("AGENT_MAX_REQUESTS", "45"))
    max_tool_calls: int = int(os.getenv("AGENT_MAX_TOOL_CALLS", "80"))
    command_timeout: int = int(os.getenv("AGENT_COMMAND_TIMEOUT", "120"))
    total_timeout: int = int(os.getenv("AGENT_TOTAL_TIMEOUT", "1800"))
    max_file_bytes: int = int(os.getenv("AGENT_MAX_FILE_BYTES", "1000000"))
    github_visibility: str = os.getenv("GITHUB_VISIBILITY", "private").lower()

    def validate(self):
        if (
            min(
                self.max_requests,
                self.max_tool_calls,
                self.command_timeout,
                self.total_timeout,
            )
            < 1
        ):
            raise ValueError("Limits and timeouts must be positive.")

        if self.max_file_bytes < 1024:
            raise ValueError("AGENT_MAX_FILE_BYTES must be at least 1024.")

        if self.github_visibility not in {"private", "public", "internal"}:
            raise ValueError("GITHUB_VISIBILITY must be private, public, or internal.")

        if self.model.startswith("hilinkup:") and not self.hilinkup_api_key:
            raise ValueError("HILINKUP_API_KEY is required for HiLinkUP.")

        if self.model.startswith("google:") and not self.google_api_key:
            raise ValueError("GOOGLE_API_KEY is required for Gemini.")
