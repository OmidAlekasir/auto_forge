import os
import subprocess
from pathlib import Path

from autonomousforge.paths import safe_child_path
from autonomousforge.tool_factory import create_python_tool, run_python_tool

ALLOWED = {
    "python",
    "python.exe",
    "py",
    "uv",
    "uv.exe",
    "pytest",
    "pytest.exe",
    "ruff",
    "ruff.exe",
    "git",
    "git.exe",
    "gh",
    "gh.exe",
    "ffmpeg",
    "ffmpeg.exe",
}


def build_tools(
    project_dir: Path,
    command_timeout: int,
    max_file_bytes: int,
):
    project_dir = project_dir.resolve()

    def list_files(relative_dir: str = ".") -> str:
        """List files in the project, excluding Git metadata and virtual environments."""
        target = safe_child_path(project_dir, project_dir / relative_dir)
        if not target.exists():
            return "Directory does not exist."
        found = []
        for item in sorted(target.rglob("*")):
            if any(x in {".git", ".venv", "__pycache__"} for x in item.parts):
                continue
            if item.is_file():
                found.append(str(item.relative_to(project_dir)))
            if len(found) >= 300:
                break
        return "\n".join(found) or "(empty)"

    def read_file(path: str) -> str:
        """Read a UTF-8 text file inside the project workspace."""
        target = safe_child_path(project_dir, project_dir / path)
        if not target.is_file():
            return "ERROR: File not found."
        if target.stat().st_size > max_file_bytes:
            return "ERROR: File exceeds configured size limit."
        try:
            return target.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return "ERROR: Not a UTF-8 text file."

    def write_file(path: str, content: str) -> str:
        """Write a UTF-8 text file inside the project workspace."""
        try:
            target = safe_child_path(project_dir, project_dir / path)

            if len(content.encode("utf-8")) > max_file_bytes:
                return "ERROR: Content exceeds configured size limit."

            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")

            return f"Wrote {target.relative_to(project_dir)} ({target.stat().st_size} bytes)."

        except (ValueError, OSError) as exc:
            return f"ERROR: Could not write file '{path}': {exc}"

    def run_command(command: list[str], timeout: int = 0) -> str:
        """Run an allowlisted executable in the project directory, without a shell."""
        if not command:
            return "ERROR: Empty command."
        exe = Path(command[0]).name.lower()
        if exe not in ALLOWED:
            return f"ERROR: Executable not allowlisted: {exe}"
        forbidden = ["&&", "||", ";", "|", ">", "<", "`", "$("]
        if any(token in arg for arg in command for token in forbidden):
            return "ERROR: Shell operators are forbidden; pass individual arguments."
        env = os.environ.copy()
        env.pop("GOOGLE_API_KEY", None)
        env.pop("GEMINI_API_KEY", None)
        try:
            result = subprocess.run(
                command,
                check=False,
                cwd=project_dir,
                capture_output=True,
                text=True,
                timeout=min(timeout or command_timeout, command_timeout),
                shell=False,
                env=env,
            )
            return f"exit_code={result.returncode}\n{(result.stdout + result.stderr)[:16000]}"
        except FileNotFoundError:
            return f"ERROR: Executable not found: {command[0]}"
        except subprocess.TimeoutExpired:
            return "ERROR: Command timed out."

    def create_tool(name: str, source_code: str) -> str:
        """Create and compile a project-local Python tool under .agent_tools/."""
        return create_python_tool(project_dir, name, source_code)

    def execute_tool(name: str, args: list[str] | None = None) -> str:
        """Execute a previously created project-local Python tool with a timeout."""
        return run_python_tool(project_dir, name, args or [], command_timeout)

    return [list_files, read_file, write_file, run_command, create_tool, execute_tool]
