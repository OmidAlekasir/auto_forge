import re
from pathlib import Path


WINDOWS_INVALID_CHARS = set('<>:"|?*')
WINDOWS_RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def safe_child_path(root: Path, candidate: Path) -> Path:
    root = root.resolve()
    candidate = Path(candidate)

    # Check the path lexically before resolve().
    # Windows resolve() can raise WinError 123 for invalid filenames.
    try:
        relative = candidate.relative_to(root)
    except ValueError:
        raise ValueError("Path must be inside the project workspace.")

    for part in relative.parts:
        if part in ("", ".", ".."):
            continue

        if any(char in WINDOWS_INVALID_CHARS for char in part):
            raise ValueError(
                f"Invalid filename '{part}'. Windows does not allow: < > : \" / \\ | ? *"
            )

        if part.endswith((".", " ")):
            raise ValueError(
                f"Invalid Windows filename: '{part}'. Names cannot end with a dot or space."
            )

        # Windows reserves these names even when followed by extensions.
        base_name = part.split(".")[0].upper()
        if base_name in WINDOWS_RESERVED_NAMES:
            raise ValueError(f"Reserved Windows filename: '{part}'.")

    resolved = candidate.resolve()

    if resolved != root and root not in resolved.parents:
        raise ValueError("Path escapes project workspace.")

    return resolved
