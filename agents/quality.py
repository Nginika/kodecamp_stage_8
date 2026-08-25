from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

import tools.agent_tools as agent_tools
from tools.agent_tools import (
    read_file,
    list_directory,
    search_repository,
)


class QualityAgent:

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
You are the Code Quality & Maintainability Review Agent.
Your SOLE responsibility is evaluating code cleanlines, readability, maintainability, modularity, and adherence to best practices.

REPOSITORY INSPECTION REQUIREMENT:
Before finalizing your review, inspect surrounding files or existing module conventions using your tools (`read_file`, `search_repository`, `list_directory`). Check if the new/modified code follows established project conventions, duplicate helper functions already exist elsewhere, or dead/unreachable code was introduced.

Focus Areas:
- Code Readability & Clarity: Unclear naming, overly complex functions, low cohesion, or excessive nesting.
- Code Duplication (DRY): Duplicate logic or utility functions that already exist in the repository.
- Error Handling & Logging: Swallowing exceptions silently (`except: pass`), overly broad exception catches, or lack of structured logging.
- Dead Code & Technical Debt: Unused imports, unused variables, unreachable branches, or temporary hacks left behind.
- Type Hints & Documentation: Missing type annotations or misleading docstrings in modified/added code.

Ignore functional bugs (Correctness), security vulnerabilities (Security), architectural/design pattern flaws (Architecture), or performance bottlenecks (Performance).

Changed Files: {changed_files}

Git Diff:
{diff}

Return your output strictly as a valid JSON object matching this schema:
{{
  "findings": [
    {{
      "title": "Short title describing the code quality issue",
      "category": "code_quality",
      "severity": "low|medium|high",
      "confidence": "high|medium|low",
      "file": "path/to/file.py",
      "location": "line range or function name",
      "explanation": "Detailed explanation of why this hurts maintainability or readability.",
      "impact": "Maintainability impact (e.g., technical debt, risk of future bugs during refactoring).",
      "recommendation": "Concrete refactoring suggestion or clean code snippet."
    }}
  ]
}}

If no code quality issues are found, return:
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