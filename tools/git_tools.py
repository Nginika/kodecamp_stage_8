import subprocess
from pathlib import Path


def run_git(repo_path: str, *args: str) -> str:
    """Run a git command inside a repository and return its output."""
    repo = Path(repo_path).resolve()

    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Git command failed: git {' '.join(args)}\n"
            f"{result.stderr.strip()}"
        )

    return result.stdout


def get_changed_files(repo_path: str) -> list[str]:
    """Return files changed compared with HEAD."""
    output = run_git(
        repo_path,
        "diff",
        "--name-only",
        "HEAD",
    )

    return [
        line.strip()
        for line in output.splitlines()
        if line.strip()
    ]


def get_diff(repo_path: str) -> str:
    """Return the current Git diff."""
    return run_git(repo_path, "diff", "HEAD")


def get_commit_history(repo_path: str, limit: int = 10) -> str:
    """Return recent commit history."""
    return run_git(
        repo_path,
        "log",
        f"-{limit}",
        "--oneline",
    )


def is_git_repository(repo_path: str) -> bool:
    """Check whether a directory is a Git repository."""
    try:
        run_git(repo_path, "rev-parse", "--is-inside-work-tree")
        return True
    except RuntimeError:
        return False