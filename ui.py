import os

import streamlit as st
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from agents.review_engine import ReviewEngine
from review_history import ReviewHistory
from tools.git_tools import (
    ReviewInput,
    clone_repository,
    remove_cloned_repository,
    is_repository_url,
)


load_dotenv()


st.set_page_config(
    page_title="AI Code Review",
    layout="wide",
)

st.title("AI Code Review System")
st.write(
    "Review a local Git repository or public GitHub repository "
    "using specialist AI agents."
)


history = ReviewHistory()


# ---------------------------------------------------------
# Review History
# ---------------------------------------------------------

st.sidebar.header("Review History")

previous_reviews = history.load()

for review in reversed(previous_reviews):

    if st.sidebar.button(
        f"{review['repository']} - "
        f"{review['timestamp'][:10]}",
        key=f"review_{review['id']}",
    ):
        st.session_state["review_result"] = review["result"]


# ---------------------------------------------------------
# Review Engine
# ---------------------------------------------------------

@st.cache_resource
def get_engine():

    llm = ChatOpenAI(
        model=os.getenv("MODEL_NAME"),
        api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1",
        temperature=0,
    )

    return ReviewEngine(llm)


# ---------------------------------------------------------
# Review Input UI
# ---------------------------------------------------------

review_type = st.selectbox(
    "Review type",
    [
        "Local Repository",
        "Commit",
        "Pull Request",
        "Git Diff",
    ],
)


repo_path = st.text_input(
    "Repository Path or GitHub Repository URL",
    placeholder=(
        "C:/projects/my-repo "
        "or https://github.com/user/repository.git"
    ),
)


if review_type == "Commit":

    commit = st.text_input(
        "Commit",
        placeholder="abc123",
    )


elif review_type == "Pull Request":

    base_ref = st.text_input(
        "Base branch",
        value="main",
    )

    head_ref = st.text_input(
        "Head branch",
        placeholder="feature/my-change",
    )


elif review_type == "Git Diff":

    diff = st.text_area(
        "Git diff",
        height=300,
    )

    changed_files_input = st.text_area(
        "Changed files (one per line)",
        height=100,
    )


# ---------------------------------------------------------
# Start Review
# ---------------------------------------------------------

if st.button("Start Code Review", type="primary"):

    if not repo_path:
        st.error(
            "Please provide a repository path or GitHub repository URL."
        )
        st.stop()

    temporary_repo = False
    actual_repo_path = repo_path

    try:

        # -------------------------------------------------
        # Clone online repository if necessary
        # -------------------------------------------------

        if is_repository_url(repo_path):

            st.info("Cloning repository...")

            actual_repo_path = clone_repository(
                repo_path
            )

            temporary_repo = True


        # -------------------------------------------------
        # Run review
        # -------------------------------------------------

        with st.status(
            "Preparing code review...",
            expanded=True,
        ) as status:

            st.write("Preparing review input...")


            # ---------------------------------------------
            # Local Repository
            # ---------------------------------------------

            if review_type == "Local Repository":

                review_input = ReviewInput.from_repository(
                    repo_path=actual_repo_path,
                )


            # ---------------------------------------------
            # Commit
            # ---------------------------------------------

            elif review_type == "Commit":

                if not commit:
                    st.error(
                        "Please provide a commit."
                    )
                    st.stop()

                review_input = ReviewInput.from_commit(
                    repo_path=actual_repo_path,
                    commit=commit,
                )


            # ---------------------------------------------
            # Pull Request / Branch Comparison
            # ---------------------------------------------

            elif review_type == "Pull Request":

                if not base_ref or not head_ref:

                    st.error(
                        "Please provide both base and head branches."
                    )

                    st.stop()

                review_input = ReviewInput.from_pull_request(
                    repo_path=actual_repo_path,
                    base_ref=base_ref,
                    head_ref=head_ref,
                )


            # ---------------------------------------------
            # Git Diff
            # ---------------------------------------------

            else:

                if not diff:

                    st.error(
                        "Please provide a Git diff."
                    )

                    st.stop()

                changed_files = [
                    file.strip()
                    for file in changed_files_input.splitlines()
                    if file.strip()
                ]

                review_input = ReviewInput.from_diff(
                    diff=diff,
                    changed_files=changed_files,
                    repo_path=actual_repo_path,
                )


            # ---------------------------------------------
            # Review stages
            # ---------------------------------------------

            st.write(
                "Stage 1: Supervisor selecting relevant agents..."
            )

            st.write(
                "Stage 2: Specialist agents reviewing "
                "repository context..."
            )

            st.write(
                "Stage 3: Cross-validating high-severity findings..."
            )

            st.write(
                "Stage 4: Consolidating findings..."
            )


            # ---------------------------------------------
            # Run Engine
            # ---------------------------------------------

            engine = get_engine()

            result = engine.run_agents(
                **review_input
            )


            # ---------------------------------------------
            # Save History
            # ---------------------------------------------

            history.save(
                repository=repo_path,
                review_type=review_type,
                result=result,
            )


            status.update(
                label="Review completed",
                state="complete",
            )


        st.session_state["review_result"] = result


    except Exception as exc:

        st.error(
            f"Review failed: {exc}"
        )


    finally:

        # Only delete repositories cloned by this application.
        if temporary_repo:

            remove_cloned_repository(
                actual_repo_path
            )


# ---------------------------------------------------------
# Display Review Result
# ---------------------------------------------------------

result = st.session_state.get(
    "review_result"
)


if result:

    st.divider()

    st.header("Review Report")


    # -----------------------------------------------------
    # Recommendation
    # -----------------------------------------------------

    recommendation = result.get(
        "recommendation",
        "UNKNOWN",
    )

    st.subheader(
        f"Recommendation: {recommendation}"
    )


    # -----------------------------------------------------
    # Findings
    # -----------------------------------------------------

    findings = result.get(
        "findings",
        [],
    )


    if not findings:

        st.success(
            "No meaningful findings were identified."
        )


    else:

        st.write(
            f"{len(findings)} finding(s)"
        )


        # -------------------------------------------------
        # Filters
        # -------------------------------------------------

        col1, col2, col3 = st.columns(3)


        with col1:

            files = sorted(
                set(
                    finding.get("file", "")
                    for finding in findings
                )
            )

            selected_file = st.selectbox(
                "File",
                ["All"] + files,
            )


        with col2:

            categories = sorted(
                set(
                    finding.get("category", "")
                    for finding in findings
                )
            )

            selected_category = st.selectbox(
                "Category",
                ["All"] + categories,
            )


        with col3:

            severities = sorted(
                set(
                    finding.get("severity", "")
                    for finding in findings
                )
            )

            selected_severity = st.selectbox(
                "Severity",
                ["All"] + severities,
            )


        # -------------------------------------------------
        # Filter Findings
        # -------------------------------------------------

        filtered_findings = findings


        if selected_file != "All":

            filtered_findings = [
                finding
                for finding in filtered_findings
                if finding.get("file") == selected_file
            ]


        if selected_category != "All":

            filtered_findings = [
                finding
                for finding in filtered_findings
                if finding.get("category") == selected_category
            ]


        if selected_severity != "All":

            filtered_findings = [
                finding
                for finding in filtered_findings
                if finding.get("severity") == selected_severity
            ]


        # -------------------------------------------------
        # Display Findings
        # -------------------------------------------------

        for finding in filtered_findings:

            severity = finding.get(
                "severity",
                "unknown",
            ).upper()

            title = finding.get(
                "title",
                "Untitled finding",
            )


            with st.expander(
                f"{severity}: {title}"
            ):

                st.write(
                    f"**Category:** "
                    f"{finding.get('category', 'N/A')}"
                )

                st.write(
                    f"**Confidence:** "
                    f"{finding.get('confidence', 'N/A')}"
                )

                st.write(
                    f"**File:** "
                    f"{finding.get('file', 'N/A')}"
                )

                st.write(
                    f"**Location:** "
                    f"{finding.get('location', 'N/A')}"
                )

                st.write(
                    "**Explanation**"
                )

                st.write(
                    finding.get(
                        "explanation",
                        "N/A",
                    )
                )

                st.write(
                    "**Impact**"
                )

                st.write(
                    finding.get(
                        "impact",
                        "N/A",
                    )
                )

                st.write(
                    "**Recommendation**"
                )

                st.write(
                    finding.get(
                        "recommendation",
                        "N/A",
                    )
                )