import subprocess
from pathlib import Path


def _run(args, cwd):
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, shell=False, check=False)
    if result.returncode:
        raise RuntimeError((result.stderr or result.stdout).strip())
    return result.stdout.strip()


def initialize_git(project_dir: Path):
    if not (project_dir / ".git").exists():
        _run(["git", "init"], project_dir)
    _run(["git", "add", "."], project_dir)
    if _run(["git", "status", "--porcelain"], project_dir):
        _run(
            [
                "git",
                "-c",
                "user.name=AutonomousForge",
                "-c",
                "user.email=autonomousforge@users.noreply.github.com",
                "commit",
                "-m",
                "Create project with AutonomousForge",
            ],
            project_dir,
        )
    return _run(["git", "status", "--short"], project_dir) or "Working tree clean."


def publish_github(project_dir: Path, repo_name: str, visibility: str):
    auth = subprocess.run(
        ["gh", "auth", "status"],
        cwd=project_dir,
        capture_output=True,
        text=True,
        shell=False,
        check=False,
    )
    if auth.returncode:
        raise RuntimeError("GitHub CLI is not authenticated. Run gh auth login once.")
    initialize_git(project_dir)
    flag = {"private": "--private", "public": "--public", "internal": "--internal"}[visibility]
    _run(
        ["gh", "repo", "create", repo_name, flag, "--source", ".", "--remote", "origin", "--push"],
        project_dir,
    )
    return _run(["gh", "repo", "view", "--json", "url", "--jq", ".url"], project_dir)
