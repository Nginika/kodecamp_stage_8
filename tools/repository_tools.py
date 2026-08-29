from pathlib import Path


def read_file(repo_path: str, file_path: str) -> str:
    """Read a file from the repository."""

    repo = Path(repo_path).resolve()

    # Normalize agent-provided paths so that paths such as
    # "/services/order_service.py" are treated as repository-relative.
    file_path = file_path.lstrip("/\\")

    target = (repo / file_path).resolve()

    # Prevent the agent from reading outside the repository.
    if repo not in target.parents and target != repo:
        raise ValueError("File is outside the repository.")

    if not target.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if not target.is_file():
        raise ValueError(f"Not a file: {file_path}")

    try:
        return target.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise ValueError(
            f"File is not a readable text file: {file_path}"
        )


def list_directory(
    repo_path: str,
    directory: str = ".",
) -> list[str]:
    """List files and directories inside the repository."""

    repo = Path(repo_path).resolve()

    # Normalize agent-provided paths.
    directory = directory.lstrip("/\\")

    target = (repo / directory).resolve()

    if repo not in target.parents and target != repo:
        raise ValueError("Directory is outside the repository.")

    if not target.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    return [
        str(path.relative_to(repo))
        for path in target.iterdir()
    ]


def search_repository(
    repo_path: str,
    query: str,
) -> list[dict]:
    """Search text files in the repository."""

    repo = Path(repo_path).resolve()
    results = []

    ignored_directories = {
        ".git",
        "node_modules",
        ".venv",
        "venv",
        "__pycache__",
        "chroma_db",
    }

    for path in repo.rglob("*"):

        if not path.is_file():
            continue

        if any(part in ignored_directories for part in path.parts):
            continue

        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, PermissionError):
            continue

        for line_number, line in enumerate(
            text.splitlines(),
            start=1,
        ):
            if query.lower() in line.lower():
                results.append({
                    "file": str(path.relative_to(repo)),
                    "line": line_number,
                    "content": line.strip(),
                })

    return results