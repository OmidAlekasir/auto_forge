import ast
import os
import py_compile
import subprocess
import sys
from pathlib import Path

from autonomousforge.paths import safe_child_path


def create_python_tool(project_dir: Path, name: str, source_code: str) -> str:
    if not name.replace("_", "").isalnum() or name.startswith("_"):
        return "ERROR: Invalid tool name."
    if len(source_code.encode("utf-8")) > 100_000:
        return "ERROR: Tool source exceeds 100 KB."
    try:
        ast.parse(source_code)
    except SyntaxError as exc:
        return f"ERROR: Invalid Python: {exc}"
    folder = project_dir / ".agent_tools"
    folder.mkdir(parents=True, exist_ok=True)
    path = safe_child_path(project_dir, folder / f"{name}.py")
    path.write_text(source_code, encoding="utf-8")
    try:
        py_compile.compile(str(path), doraise=True)
    except py_compile.PyCompileError as exc:
        path.unlink(missing_ok=True)
        return f"ERROR: Compilation failed: {exc}"
    return f"Created and compiled {path.relative_to(project_dir)}"


def run_python_tool(project_dir: Path, name: str, args: list[str], timeout: int) -> str:
    if not name.replace("_", "").isalnum() or name.startswith("_"):
        return "ERROR: Invalid tool name."
    path = safe_child_path(project_dir, project_dir / ".agent_tools" / f"{name}.py")
    if not path.is_file():
        return "ERROR: Tool not found."
    try:
        env = os.environ.copy()
        env.pop("GOOGLE_API_KEY", None)
        env.pop("GEMINI_API_KEY", None)
        result = subprocess.run(
            [sys.executable, str(path), *args],
            check=False,
            cwd=project_dir,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False,
            env=env,
        )
        return f"exit_code={result.returncode}\n{(result.stdout + result.stderr)[:12000]}"
    except subprocess.TimeoutExpired:
        return f"ERROR: Tool timed out after {timeout}s."
