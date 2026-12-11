import asyncio
import os
import shutil

import typer
from rich.console import Console
from rich.panel import Panel

from autonomousforge.config import Settings
from autonomousforge.runner import run_task

app = typer.Typer(no_args_is_help=True, help="Reusable autonomous software engineering agent.")
console = Console()


@app.command()
def main(
    prompt: str = typer.Argument(None, help="Natural-language project brief."),
    name: str | None = typer.Option(None, "--name", help="Project/repository name."),
    publish: bool = typer.Option(False, "--publish", help="Publish to GitHub after completion."),
    resume: str | None = typer.Option(None, "--resume", help="Resume a saved task ID."),
    check: bool = typer.Option(False, "--check", help="Check configuration."),
):
    settings = Settings()
    if check:
        settings.validate()
        console.print(f"Model: {settings.model}")
        console.print(f"Workspace: {settings.workspace_root}")
        console.print(f"Google API key present: {bool(settings.google_api_key)}")
        console.print(f"DeepSeek API key present: {bool(settings.hilinkup_api_key)}")
        console.print(f"GitHub CLI: {shutil.which('gh') or 'not installed'}")
        if settings.model.startswith("google:") and not settings.google_api_key:
            console.print("[red]GOOGLE_API_KEY missing. Add it to .env.[/red]")
            raise typer.Exit(code=1)

        if settings.model.startswith("deepseek:") and not settings.hilinkup_api_key:
            console.print("[red]HILINKUP_API_KEY missing. Add it to .env.[/red]")
            raise typer.Exit(code=1)
        raise typer.Exit()
    if not resume and not prompt:
        raise typer.BadParameter("Provide a prompt or --resume TASK_ID.")
    if settings.model.startswith("google:") and not settings.google_api_key:
        console.print("[red]GOOGLE_API_KEY missing. Add it to .env.[/red]")
        raise typer.Exit(code=1)

    if settings.model.startswith("deepseek:") and not settings.hilinkup_api_key:
        console.print("[red]HILINKUP_API_KEY missing. Add it to .env.[/red]")
        raise typer.Exit(code=1)
    try:
        summary, project_dir = asyncio.run(run_task(prompt or "", settings, name, publish, resume))
    except Exception as exc:
        console.print(Panel(str(exc), title="AutonomousForge stopped", border_style="red"))
        raise typer.Exit(code=1) from exc
    console.print(Panel(summary, title="AutonomousForge delivery", border_style="green"))
    console.print(f"Project directory: {project_dir}")


if __name__ == "__main__":
    app()
