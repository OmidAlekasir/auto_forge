import pytest

from autonomousforge.tools import safe_child_path


def test_child_path_allowed(tmp_path):
    assert safe_child_path(tmp_path, tmp_path / "src" / "main.py") == (tmp_path / "src" / "main.py").resolve()

def test_parent_escape_rejected(tmp_path):
    with pytest.raises(ValueError):
        safe_child_path(tmp_path, tmp_path.parent / "outside.txt")
