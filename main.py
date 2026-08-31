import argparse
import json
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from agents.review_engine import ReviewEngine
from tools.git_tools import (
    ReviewInput,
    clone_repository,
    remove_cloned_repository,
    is_repository_url,
)


load_dotenv()


def create_engine():
    api_key = os.getenv("OPENROUTER_API_KEY")
    model_name = os.getenv("MODEL_NAME")

    if not api_key:
        raise ValueError(
            "OPENROUTER_API_KEY is not set. "
            "Add it to your .env file."
        )

    if not model_name:
        raise ValueError(
            "MODEL_NAME is not set. "
            "Add it to your .env file."
        )

    llm = ChatOpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        model=model_name,
        temperature=0,
    )


    return ReviewEngine(llm)


def main():
    parser = argparse.ArgumentParser(
        description="AI Code Review System"
    )

    parser.add_argument(
        "repo_path",
        help="Path to the Git repository to review.",
    )

    parser.add_argument(
        "--type",
        choices=[
            "repository",
            "commit",
            "pull-request",
            "diff",
        ],
        default="repository",
        help="Type of review input.",
    )

    parser.add_argument(
        "--commit",
        help="Commit hash to review.",
    )

    parser.add_argument(
        "--base",
        help="Base branch/ref for a pull-request review.",
    )

    parser.add_argument(
        "--head",
        help="Head branch/ref for a pull-request review.",
    )

    parser.add_argument(
        "--diff",
        help="Git diff to review.",
    )

    parser.add_argument(
        "--changed-files",
        nargs="*",
        default=[],
        help="Changed files for a Git diff review.",
    )

    args = parser.parse_args()

    # ---------------------------------------------------------
    # Prepare review input
    # ---------------------------------------------------------
    temporary_repo = False
    repo_path =args.repo_path

    if is_repository_url(repo_path):
        print("Cloning repository...")
        repo_path = clone_repository(repo_path)
        temporary_repo = True

    if args.type == "repository":

        review_input = ReviewInput.from_repository(
            repo_path=repo_path,
        )

    elif args.type == "commit":

        if not args.commit:
            parser.error(
                "--commit is required for commit reviews."
            )

        review_input = ReviewInput.from_commit(
            repo_path=repo_path,
            commit=args.commit,
        )

    elif args.type == "pull-request":

        if not args.base or not args.head:
            parser.error(
                "--base and --head are required "
                "for pull-request reviews."
            )

        review_input = ReviewInput.from_pull_request(
            repo_path=repo_path,
            base_ref=args.base,
            head_ref=args.head,
        )

    elif args.type == "diff":

        if not args.diff:
            parser.error(
                "--diff is required for diff reviews."
            )

        review_input = ReviewInput.from_diff(
            diff=args.diff,
            changed_files=args.changed_files,
            repo_path=repo_path,
        )

    # ---------------------------------------------------------
    # Run review
    # ---------------------------------------------------------

    print("=== AI Code Review ===")
    print(f"Repository: {repo_path}")
    print(f"Review type: {args.type}")
    print()

    engine = create_engine()

    try:
        result = engine.run_agents(
            **review_input
        )
    finally:
        if temporary_repo:
            print("\nCleaning up temporary repository...")
            remove_cloned_repository(repo_path)
    # ---------------------------------------------------------
    # Display final result
    # ---------------------------------------------------------

    print("\n=== FINAL REVIEW ===")

    print(
        "Recommendation:",
        result.get("recommendation", "UNKNOWN"),
    )

    findings = result.get("findings", [])

    print(
        f"\nFindings: {len(findings)}"
    )

    for index, finding in enumerate(findings, start=1):

        print(
            f"\n--- Finding {index} ---"
        )

        print(
            f"Title: "
            f"{finding.get('title', 'N/A')}"
        )

        print(
            f"Category: "
            f"{finding.get('category', 'N/A')}"
        )

        print(
            f"Severity: "
            f"{finding.get('severity', 'N/A')}"
        )

        print(
            f"Confidence: "
            f"{finding.get('confidence', 'N/A')}"
        )

        print(
            f"File: "
            f"{finding.get('file', 'N/A')}"
        )

        print(
            f"Location: "
            f"{finding.get('location', 'N/A')}"
        )

        print(
            f"Explanation: "
            f"{finding.get('explanation', 'N/A')}"
        )

        print(
            f"Impact: "
            f"{finding.get('impact', 'N/A')}"
        )

        print(
            f"Recommendation: "
            f"{finding.get('recommendation', 'N/A')}"
        )


if __name__ == "__main__":
    main()