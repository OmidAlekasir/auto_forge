from autonomousforge.tool_factory import create_python_tool, run_python_tool


def test_create_and_execute_tool(tmp_path):
    result = create_python_tool(tmp_path, "hello", 'print("hello")\n')
    assert result.startswith("Created")
    output = run_python_tool(tmp_path, "hello", [], 5)
    assert "hello" in output
    assert "exit_code=0" in output

def test_invalid_python_rejected(tmp_path):
    assert create_python_tool(tmp_path, "broken", "def bad(:") .startswith("ERROR:")
