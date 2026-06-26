"""Shared test helpers."""
import shutil
import uuid
from pathlib import Path


def make_test_dir(name: str) -> Path:
    """Create an isolated temporary directory inside the workspace."""
    base_dir = Path(__file__).parent / ".tmp"
    path = base_dir / f"{name}_{uuid.uuid4().hex}"
    path.mkdir(parents=True, exist_ok=False)
    return path


def remove_test_dir(path: Path):
    """Remove a test directory created by make_test_dir."""
    shutil.rmtree(path, ignore_errors=True)
