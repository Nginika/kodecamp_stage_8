import subprocess
from pathlib import Path
import shutil
import tempfile


class ReviewInput:

    @staticmethod
    def from_diff(
        diff: str,
        repo_path: str,
        changed_files: list[str],
    ) -> dict:
        return {
            "diff": diff,
            "changed_files": changed_files,
            "repo_path": repo_path,
        }

    @staticmethod
    def from_commit(
        repo_path: str,
        commit: str,
    ) -> dict:

        diff = subprocess.check_output(
            ["git", "show", "--format=", commit],
            cwd=repo_path,
            text=True,
        )

        changed_files = subprocess.check_output(
            [
                "git",
                "diff-tree",
                "--no-commit-id",
                "--name-only",
                "-r",
                commit,
            ],
            cwd=repo_path,
            text=True,
        ).splitlines()

        return {
            "diff": diff,
            "changed_files": changed_files,
            "repo_path": repo_path,
        }

    @staticmethod
    def from_repository(
        repo_path: str,
    ) -> dict:

        diff = subprocess.check_output(
            ["git", "diff", "HEAD"],
            cwd=repo_path,
            text=True,
        )

        changed_files = subprocess.check_output(
            [
                "git",
                "diff",
                "HEAD",
                "--name-only",
            ],
            cwd=repo_path,
            text=True,
        ).splitlines()

        return {
            "diff": diff,
            "changed_files": changed_files,
            "repo_path": repo_path,
        }

    @staticmethod
    def from_pull_request(
        repo_path: str,
        base_ref: str,
        head_ref: str,
    ) -> dict:

        diff = subprocess.check_output(
            [
                "git",
                "diff",
                f"{base_ref}...{head_ref}",
            ],
            cwd=repo_path,
            text=True,
        )

        changed_files = subprocess.check_output(
            [
                "git",
                "diff",
                "--name-only",
                f"{base_ref}...{head_ref}",
            ],
            cwd=repo_path,
            text=True,
        ).splitlines()

        return {
            "diff": diff,
            "changed_files": changed_files,
            "repo_path": repo_path,
        }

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

def clone_repository(repo_url: str) -> str:
    """Clone a Git repository into a temporary directory."""

    temp_dir = tempfile.mkdtemp(prefix="ai_code_review_")

    try:
        subprocess.run(
            ["git", "clone", repo_url, temp_dir],
            check=True,
            capture_output=True,
            text=True,
        )

        return temp_dir

    except subprocess.CalledProcessError as error:
        shutil.rmtree(temp_dir, ignore_errors=True)

        raise RuntimeError(
            f"Failed to clone repository:\n"
            f"{error.stderr.strip()}"
        )


def remove_cloned_repository(repo_path: str):
    """Remove a temporary cloned repository."""

    shutil.rmtree(repo_path, ignore_errors=True)


def is_repository_url(value: str) -> bool:
    """Check whether the input looks like a Git repository URL."""

    return (
        value.startswith("https://")
        or value.startswith("http://")
        or value.startswith("git@")
    )