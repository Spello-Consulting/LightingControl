"""Tests for error handling while the app is starting (issue 31)."""

from __future__ import annotations

# Test modules here live outside a package.
# ruff: noqa: INP001
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import main as main_module


@pytest.mark.parametrize("error", [TimeoutError, RuntimeError])
def test_smart_device_startup_error_is_reported_as_fatal(error: type[Exception]) -> None:
    """A device error at startup is logged as fatal and exits, not raised as a traceback."""
    logger = MagicMock()
    logger.get_fatal_error.return_value = False
    config = MagicMock()
    config.get.return_value = {"Devices": []}

    with (
        patch.object(main_module, "load_dotenv"),
        patch.object(main_module, "parse_command_line_args", return_value={"config_file": "x.yaml", "homedir": None}),
        patch.object(main_module, "SCConfigManager", return_value=config),
        patch.object(main_module, "SCLogger", return_value=logger),
        patch.object(main_module, "SCSmartDevice", side_effect=error("device timed out")),
        pytest.raises(SystemExit) as exit_info,
    ):
        main_module.main()

    assert exit_info.value.code == 1
    logger.log_fatal_error.assert_called_once()
    assert "device timed out" in logger.log_fatal_error.call_args.args[0]
