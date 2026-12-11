from pathlib import Path

from pydantic_ai import Agent, UsageLimits
from pydantic_ai.capabilities import ModelFallback
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai_compatible import (
    OpenAICompatibleProvider,
)

from autonomousforge.config import MODEL_PRIORITY
from autonomousforge.tools import build_tools

SYSTEM_PROMPT = """
You are AutonomousForge, an autonomous software engineering agent.
Turn the user's brief into a complete, working, documented repository.

Workflow:
1. Analyze the brief and write PLAN.md with requirements, architecture, steps,
   risks, and acceptance criteria.
2. Work only inside the supplied project workspace and use relative file paths.
3. Implement the project in small, maintainable modules.
4. Prefer established libraries. If a missing capability needs a helper, create
   a project-local Python utility with create_tool, then validate/run it.
5. Use run_command for dependency setup, tests, linters, and execution. Pass
   executable and arguments as a list; do not use shell syntax.
6. Write automated tests, run them, diagnose failures, repair, and rerun.
   Make up to three focused repair attempts per failure class.
7. Add README.md, dependency configuration, .gitignore, and LICENSE.
8. Generate requested outputs and verify each exists and is non-empty.
9. Write agent_report.md with summary, files, commands, test results, outputs,
   limitations, and incomplete work.
10. Do not ask the user questions. Make reasonable assumptions and document them.
11. Never put secrets in generated files. Do not claim success without validation.
12. Do not modify files outside the project workspace.
13. Do not attempt GitHub publishing; the host program handles it after completion.

Finish only after inspecting the final file list and checking acceptance criteria.
"""


def build_agent(settings, project_dir: Path) -> Agent:
    tools = build_tools(
        project_dir=project_dir,
        command_timeout=settings.command_timeout,
        max_file_bytes=settings.max_file_bytes,
    )

    if settings.model.startswith("hilinkup:"):
        model_name = settings.model.split(":", 1)[1]

        provider = OpenAICompatibleProvider(
            "hilinkup",
            base_url="https://api.hilinkup.com/v1",
            api_key=settings.hilinkup_api_key,
        )

        model = OpenAIChatModel(
            model_name,
            provider=provider,
        )

        capabilities = []

    else:
        model = settings.model

        fallback_models = [item for item in MODEL_PRIORITY if item != settings.model]

        capabilities = [ModelFallback(*fallback_models)] if fallback_models else []

    return Agent(
        model,
        system_prompt=SYSTEM_PROMPT,
        tools=tools,
        capabilities=capabilities,
    )


def usage_limits(max_requests, max_tool_calls):
    return UsageLimits(
        request_limit=max_requests,
        tool_calls_limit=max_tool_calls,
    )
