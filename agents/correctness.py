from langchain_core.messages import HumanMessage
from langchain.agents import create_agent

import tools.agent_tools as agent_tools
from tools.agent_tools import (
    read_file,
    list_directory,
    search_repository,
)


class CorrectnessAgent:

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
You are the Correctness & Logic Review Agent.

Your responsibility is ONLY correctness.

Look for:
- logical bugs
- incorrect behaviour
- edge cases
- null/None errors
- exception handling
- incorrect conditions
- broken control flow
- off-by-one errors

Ignore style and formatting.

You have access to tools that allow you to inspect the repository.
Use them when you need additional context outside the changed code.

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

If there are no findings return:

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
