from __future__ import annotations

from pathlib import Path
from typing import Iterable

from bridge.protocol import BridgeError


def resolve_workspace_path(
    workspace_root: Path,
    requested: str | Path,
    approved_roots: Iterable[Path] = (),
) -> Path:
    if not isinstance(requested, (str, Path)) or not str(requested).strip():
        raise BridgeError("InvalidPath", "path must be a non-empty string")
    raw = Path(requested).expanduser()
    candidate = (workspace_root / raw).resolve() if not raw.is_absolute() else raw.resolve()
    roots = [workspace_root.resolve(), *(root.resolve() for root in approved_roots)]
    if any(candidate == root or root in candidate.parents for root in roots):
        return candidate
    raise BridgeError("PathNotAllowed", "path is outside the project workspace and approved directories")
