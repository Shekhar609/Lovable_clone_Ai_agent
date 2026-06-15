from pathlib import Path

from langchain_core.tools import tool

PROJECT_ROOT = Path(__file__).resolve().parent.parent / "generated_project"


def _resolve(path: str) -> Path:
    PROJECT_ROOT.mkdir(parents=True, exist_ok=True)
    target = (PROJECT_ROOT / path).resolve()
    if target != PROJECT_ROOT and PROJECT_ROOT not in target.parents:
        raise ValueError(f"Path {path!r} escapes the project root.")
    return target


@tool
def write_file(path: str, content: str) -> str:
    """Write content to a file at the given relative path inside the project directory."""
    target = _resolve(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Wrote {len(content)} chars to {path}."


@tool
def read_file(path: str) -> str:
    """Read the contents of a file at the given relative path. Returns empty string if missing."""
    target = _resolve(path)
    if not target.exists():
        return ""
    return target.read_text(encoding="utf-8")


@tool
def list_files(directory: str = ".") -> str:
    """List all files under the given relative directory inside the project."""
    target = _resolve(directory)
    if not target.exists():
        return ""
    entries = [
        str(p.relative_to(PROJECT_ROOT))
        for p in sorted(target.rglob("*"))
        if p.is_file()
    ]
    return "\n".join(entries)


@tool
def get_current_directory() -> str:
    """Return the absolute path to the project workspace directory."""
    PROJECT_ROOT.mkdir(parents=True, exist_ok=True)
    return str(PROJECT_ROOT)
