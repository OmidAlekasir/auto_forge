import asyncio
import logging
import re
import time
import uuid
from pathlib import Path

from pydantic_ai.exceptions import UsageLimitExceeded

from autonomousforge.agent import build_agent, usage_limits
from autonomousforge.config import Settings
from autonomousforge.git_ops import initialize_git, publish_github
from autonomousforge.state import TaskState

log = logging.getLogger(__name__)


def slugify(text):
    return (
        re.sub(r"[^a-zA-Z0-9-]+", "-", text.strip().lower()).strip("-")[:48] or "generated-project"
    )


async def run_task(prompt, settings: Settings, project_name=None, publish=False, resume_id=None):
    settings.validate()
    settings.workspace_root.mkdir(parents=True, exist_ok=True)
    state = TaskState(settings.workspace_root / ".autonomousforge.sqlite3")

    if resume_id:
        saved = state.get(resume_id)
        if not saved:
            raise ValueError(f"Unknown task ID: {resume_id}")
        project_dir = Path(saved["project_dir"]).resolve()
        prompt = saved["prompt"] + "\nResume: inspect existing files and continue unfinished work."
        project_name = saved["project_name"]
        task_id = resume_id
    else:
        project_name = slugify(project_name or prompt[:60])
        task_id = uuid.uuid4().hex[:12]
        project_dir = (settings.workspace_root / f"{project_name}-{task_id[:6]}").resolve()
        project_dir.mkdir(parents=True, exist_ok=False)
        state.create(task_id, project_name, project_dir, prompt)

    (project_dir / ".agent").mkdir(exist_ok=True)
    logging.basicConfig(
        filename=project_dir / ".agent" / "agent.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        force=True,
    )
    log.info("Task %s started", task_id)
    agent = build_agent(settings, project_dir)
    request = f"""PROJECT BRIEF\n{prompt}\n\nWORKSPACE\n{project_dir}\n\nTASK ID\n{task_id}\n
Create the complete project here. Use tools to plan, implement, test, repair, and validate.
"""
    started = time.monotonic()
    try:
        result = await asyncio.wait_for(
            agent.run(
                request, usage_limits=usage_limits(settings.max_requests, settings.max_tool_calls)
            ),
            timeout=settings.total_timeout,
        )
    except (TimeoutError, UsageLimitExceeded) as exc:
        state.update(task_id, "interrupted", {"reason": str(exc)})
        raise RuntimeError(f"Stopped at configured limit. Resume with task ID {task_id}") from exc
    except Exception as exc:
        state.update(task_id, "failed", {"error": str(exc)})
        raise

    state.update(
        task_id, "agent_finished", {"elapsed_seconds": round(time.monotonic() - started, 2)}
    )
    git_status = initialize_git(project_dir)
    url = publish_github(project_dir, project_name, settings.github_visibility) if publish else None
    state.update(task_id, "completed", {"github_url": url})
    summary = (
        f"Task ID: {task_id}\nProject: {project_name}\nWorkspace: {project_dir}\n"
        f"GitHub: {url or 'not published'}\n\nAgent response:\n{result.output}\n\n"
        f"Git status:\n{git_status}"
    )
    return summary, project_dir
