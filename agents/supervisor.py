from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

import tools.agent_tools as agent_tools
from tools.agent_tools import (
    read_file,
    list_directory,
    search_repository,
)


class SupervisorAgent:

    def __init__(self, llm):
        self.llm = llm

    def select_agents(
        self,
        diff: str,
        changed_files: list[str],
        repo_path: str,
    ) -> list[str]:

        agent_tools.CURRENT_REPO = repo_path

        prompt = f"""
You are the Code Review Supervisor Agent.

Your job is to determine which specialist review agents are
relevant to the submitted code changes.

Available specialist agents:

1. correctness
   - logical bugs
   - incorrect behaviour
   - edge cases
   - exception handling
   - control-flow problems

2. security
   - authentication
   - authorization
   - injection
   - data exposure
   - input validation
   - insecure configuration

3. architecture
   - architectural violations
   - coupling
   - abstractions
   - dependency issues
   - repository design patterns

4. performance
   - inefficient algorithms
   - database/network calls
   - blocking operations
   - memory usage
   - scalability

5. quality
   - readability
   - complexity
   - duplication
   - naming
   - maintainability
   - dead code

6. testing
   - missing tests
   - regression tests
   - edge-case tests
   - integration tests
   - failure scenarios

You MUST inspect the repository when necessary to understand
the context of the changes.

Do NOT select agents simply because they exist.

Select only the agents whose areas are relevant to the changes.

Changed files:
{changed_files}

Git diff:
{diff}

Return ONLY valid JSON in this exact format:

{{
    "agents": [
        "agent1",
        "agent2"
    ]
}}

The agents field may contain any combination of the six
available agents.
"""

        supervisor = create_agent(
            model=self.llm,
            tools=[
                read_file,
                search_repository,
                list_directory,
            ],
        )

        response = supervisor.invoke({
            "messages": [
                HumanMessage(content=prompt)
            ]
        })

        content = response["messages"][-1].content

        return content