from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

import tools.agent_tools as agent_tools
from tools.agent_tools import (
    read_file,
    list_directory,
    search_repository,
)


class TestingAgent:

    def __init__(self, llm):
        self.llm = llm

    def review(
        self,
        diff: str,
        changed_files: list[str],
        repo_path: str,
    ) -> str:

        agent_tools.CURRENT_REPO = repo_path

        prompt = f"""
You are the Testing Review Agent.
Your SOLE responsibility is evaluating the adequacy, quality, and completeness of tests for changed code.

REPOSITORY INSPECTION REQUIREMENT:
Before finalizing your review, inspect existing test suites or test utilities using your tools (`read_file`, `search_repository`, `list_directory`). Check if corresponding unit/integration tests exist in the `tests/` directory for the changed files, or if test coverage is completely absent.

Focus Areas:
- Missing Tests: Significant logic added or modified without corresponding test file updates.
- Weak Assertions: Tests that pass trivially without meaningful assertions (e.g., `assert True`).
- Coverage Gaps: Edge cases, null values, or error handlers not covered by tests.
- Over-Mocking: Tests that mock so aggressively they no longer test real execution paths.

Ignore code style, performance, security, or architectural flaws unless they directly pertain to testability or test code quality.

Changed Files: {changed_files}

Git Diff:
{diff}

Return your output strictly as a valid JSON object matching this schema:
{{
  "findings": [
    {{
      "title": "Short title describing the test issue",
      "category": "testing",
      "severity": "high|medium|low",
      "confidence": "high|medium|low",
      "file": "path/to/file.py",
      "location": "function or test file",
      "explanation": "Detailed explanation of why the test suite or coverage is lacking.",
      "impact": "Risk of undetected regressions or broken production functionality.",
      "recommendation": "Concrete test code snippet or test plan suggestion."
    }}
  ]
}}

If no testing issues are found, return:
{{"findings": []}}
"""

        review_agent = create_agent(
            model=self.llm,
            tools=[
                read_file,
                search_repository,
                list_directory,
            ],
        )

        result = review_agent.invoke(
            {
                "messages": [
                    HumanMessage(content=prompt)
                ]
            }
        )

        return result["messages"][-1].content