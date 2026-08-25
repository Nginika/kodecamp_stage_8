from langchain.tools import tool

CURRENT_REPO = None


@tool
def read_file(path: str) -> str:
    """Read a file from the repository."""
    print(f"[TOOL] read_file called: {path}")

    from tools.repository_tools import read_file as _read

    return _read(CURRENT_REPO, path)


@tool
def search_repository(query: str) -> str:
    """Search the repository."""
    print(f"[TOOL] search_repository called: {query}")

    from tools.repository_tools import search_repository as _search

    return str(_search(CURRENT_REPO, query))


@tool
def list_directory(path: str = ".") -> str:
    """List repository files."""
    print(f"[TOOL] list_directory called: {path}")

    from tools.repository_tools import list_directory as _list

    return str(_list(CURRENT_REPO, path))