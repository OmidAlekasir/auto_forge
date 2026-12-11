from pathlib import Path


def safe_child_path(root: Path, candidate: Path) -> Path:
    root, candidate = root.resolve(), candidate.resolve()
    if candidate != root and root not in candidate.parents:
        raise ValueError("Path escapes project workspace.")
    return candidate
