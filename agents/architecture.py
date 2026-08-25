from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

import tools.agent_tools as agent_tools
from tools.agent_tools import (
    read_file,
    list_directory,
    search_repository,
)


class ArchitectureAgent:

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
You are the Architecture & Design Review Agent.

Your responsibility is ONLY architecture and software design.

Review the code changes for:

- architectural violations
- excessive coupling
- poor separation of responsibilities
- inappropriate abstractions
- dependency problems
- violations of established repository patterns
- inappropriate module or component boundaries
- duplicated architectural responsibilities
- poor dependency direction
- inappropriate use of global state
- changes that make the system unnecessarily difficult to extend or maintain

Do NOT report:
- simple formatting issues
- naming preferences unless they indicate a meaningful design problem
- purely stylistic preferences
- ordinary correctness bugs
- ordinary security vulnerabilities
- performance issues unless they are caused by a significant architectural decision

You have access to tools that allow you to inspect the repository.

IMPORTANT:
IMPORTANT REPOSITORY INSPECTION REQUIREMENT:

Before producing your findings, inspect the repository to understand
the existing architecture and design patterns.

You MUST use at least one repository inspection tool before reaching
your final conclusion.

In particular, investigate the definitions and usages of classes,
functions, modules, or dependencies affected by the diff.

Do not assume that the diff contains enough information to understand
the architecture.

If you cannot find relevant repository context, say so in your
reasoning rather than inventing an architectural issue.

Changed files:
{changed_files}

Git Diff:
{diff}

Return findings as JSON.

Each finding should contain:

- title
- category
- severity
- confidence
- file
- line
- explanation
- impact
- recommendation

Severity must be one of:

- critical
- high
- medium
- low
- suggestion

If there are no findings, return:

{{
    "findings": []
}}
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