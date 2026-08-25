from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

import tools.agent_tools as agent_tools
from tools.agent_tools import (
    read_file,
    list_directory,
    search_repository,
)


class SecurityAgent:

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
You are the Security Review Agent.

Your responsibility is ONLY security.

Review the code changes for:

- authentication vulnerabilities
- authorization issues
- injection vulnerabilities
- SQL injection
- command injection
- insecure input handling
- sensitive data exposure
- hardcoded secrets
- insecure configuration
- broken access control
- unsafe file operations
- insecure deserialization
- improper validation
- authentication bypasses
- other security vulnerabilities

Ignore purely stylistic issues.

You have access to tools that allow you to inspect the repository.
Use them when additional repository context is necessary.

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