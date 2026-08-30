from pathlib import Path

from langchain.tools import tool

from tools.repository_tools import (
    read_file as _read_file,
    search_repository as _search_repository,
    list_directory as _list_directory,
)


def create_repository_tools(repo_path: str):
    """
    Create tools permanently bound to one target repository.

    All model-supplied paths must remain inside repo_path.
    """

    repo_root = Path(repo_path).resolve()
    print(f"[TOOLS] repo_path received: {repo_path}")
    print(f"[TOOLS] repo_root bound to: {repo_root}")

    if not repo_root.is_dir():
        raise ValueError(f"Repository does not exist: {repo_root}")

    def safe_path(path: str) -> Path:
        path = path.strip().replace("\\", "/")

        while path.startswith("./"):
            path = path[2:]

        requested = Path(path)

        if requested.is_absolute():
            raise ValueError(
                "Absolute paths are not allowed."
            )

        # Allow paths such as:
        # test_repo/services/foo.py
        # to be interpreted as:
        # services/foo.py
        repo_name = repo_root.name

        if requested.parts and requested.parts[0] == repo_name:
            requested = Path(*requested.parts[1:])

        resolved = (repo_root / requested).resolve()

        try:
            resolved.relative_to(repo_root)
        except ValueError:
            raise ValueError(
                "Path is outside the target repository."
            )

        return resolved


    @tool
    def read_file(path: str) -> str:
        """Read a file from the target repository only."""

        print(f"[TOOL] read_file called: {path}")

        try:
            resolved = safe_path(path)

            if not resolved.exists():
                return f"File not found in target repository: {path}"

            if not resolved.is_file():
                return f"Not a file: {path}"

            relative_path = resolved.relative_to(repo_root)
            print(f"[TOOLS] read_file ROOT: {repo_root}")
            return _read_file(
                str(repo_root),
                str(relative_path),
            )

        except ValueError as exc:
            return f"Tool error: {exc}"


    @tool
    def search_repository(query: str) -> str:
        """Search only within the target repository."""

        print(f"[TOOL] search_repository called: {query}")
        print(f"[TOOLS] search_repo ROOT: {repo_root}")

        try:
            return str(
                _search_repository(
                    str(repo_root),
                    query,
                )
            )

        except (FileNotFoundError, NotADirectoryError) as exc:
            return f"Tool error: {exc}"


    @tool
    def list_directory(path: str = ".") -> str:
        """List a directory inside the target repository only."""

        print(f"[TOOL] list_directory called: {path}")
        print(f"[TOOLS] list_directory ROOT: {repo_root}")


        try:
            resolved = safe_path(path)

            if not resolved.exists():
                return f"Directory not found in target repository: {path}"

            if not resolved.is_dir():
                return f"Not a directory: {path}"

            relative_path = resolved.relative_to(repo_root)

            if not relative_path.parts:
                relative_path = Path(".")

            return str(
                _list_directory(
                    str(repo_root),
                    str(relative_path),
                )
            )

        except ValueError as exc:
            return f"Tool error: {exc}"


    return [
        read_file,
        search_repository,
        list_directory,
    ]