from apps.ai.safety import check_output, check_tool
import pytest
def test_blocked():
    assert check_output("please DROP TABLE x")["ok"] is False
    with pytest.raises(PermissionError): check_tool("shell")
