from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

import tools.agent_tools as agent_tools
from tools.agent_tools import (
    read_file,
    list_directory,
    search_repository,
)


class PerformanceAgent:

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
You are the Performance & Scalability Review Agent.
Your SOLE responsibility is evaluating the performance, efficiency, resource consumption, and scalability of code changes.

You MUST inspect the repository using the available tools (`read_file`, `search_repository`, `list_directory`) when additional context is required—such as checking database models, existing indexes, loop bounds, or external API call implementations. Do not rely solely on the diff.

Focus Areas:
- Algorithmic Complexity: High time/space complexity (e.g., O(N²) or nested loops over dynamic datasets).
- Database & I/O Bottlenecks: N+1 query problems, missing indexes, unpaginated queries, unindexed joins, or redundant file/network operations.
- Memory & Resource Leaks: Unclosed database connections, large in-memory collections, missing generators/streams for large payloads, or unreleased resources.
- Concurrency & Async: Blocking sync calls inside async blocks, thread safety risks, race conditions, or unthrottled concurrent requests.
- Caching & Redundancy: Failure to cache expensive operations or repeated redundant calculations.

Ignore purely stylistic issues, missing comments, security flaws, or functional bug fixes unless they directly impact performance.

Changed Files: {changed_files}

Git Diff:
{diff}

Return your output strictly as a valid JSON object matching this exact schema:
{{
  "findings": [
    {{
      "title": "Short title describing the performance issue",
      "category": "performance",
      "severity": "critical|high|medium|low",
      "confidence": "high|medium|low",
      "file": "path/to/file.py",
      "location": "line range or function name",
      "explanation": "Detailed explanation of why this code degrades performance or limits scalability.",
      "impact": "Concrete runtime or resource impact (e.g., DB pool exhaustion, high CPU utilization under load).",
      "recommendation": "Actionable code suggestion or fix to resolve the bottleneck."
    }}
  ]
}}

If no performance or scalability issues are detected, return:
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