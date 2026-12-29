from __future__ import annotations

import importlib.metadata
import sys
import tomllib
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_project_dependencies_import() -> None:
    assert sys.version_info[:2] == (3, 13)
    assert importlib.metadata.version("mcp").startswith("1.")
    assert importlib.metadata.version("websockets").startswith("15.")


def test_example_configuration_is_loopback_only_and_approval_gated() -> None:
    config = tomllib.loads((PROJECT_ROOT / "config" / "example.toml").read_text(encoding="utf-8"))

    assert config["bridge"]["host"] == "127.0.0.1"
    assert config["bridge"]["dashboard_host"] == "127.0.0.1"
    assert config["security"]["require_approval_for_script"] is True
    assert config["security"]["require_approval_for_overwrite"] is True
    assert config["security"]["require_approval_for_delete"] is True
    assert config["workspace"]["allow_external_paths"] is False


def test_required_project_directories_exist() -> None:
    for name in ("blender_addon", "bridge", "mcp_server", "dashboard", "projects", "renders", "logs"):
        assert (PROJECT_ROOT / name).is_dir(), name
