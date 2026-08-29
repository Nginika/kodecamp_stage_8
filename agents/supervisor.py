import tools.agent_tools as agent_tools


class SupervisorAgent:

    def __init__(self, llm):
        self.llm = llm

    def select_agents(
        self,
        diff: str,
        changed_files: list[str],
        repo_path: str,
    ) -> str:

        agent_tools.CURRENT_REPO = repo_path

        prompt = f"""
You are the Code Review Supervisor Agent.

Your ONLY responsibility is deciding which specialist review agents
should review the submitted code changes.

You are NOT performing the code review yourself.

AVAILABLE SPECIALIST AGENTS:

1. correctness
   Review:
   - logical bugs
   - incorrect behaviour
   - edge cases
   - None/null handling
   - exception handling
   - incorrect conditions
   - broken control flow
   - off-by-one errors

2. security
   Review:
   - authentication
   - authorization
   - injection
   - path traversal
   - XSS
   - sensitive data exposure
   - insecure input handling
   - hardcoded secrets
   - insecure configuration

3. architecture
   Review:
   - architectural violations
   - excessive coupling
   - poor separation of responsibilities
   - inappropriate abstractions
   - dependency direction
   - repository/service boundaries
   - module or component boundaries
   - inappropriate global state
   - maintainability caused by architectural decisions

4. performance
   Review:
   - inefficient algorithms
   - unnecessary database queries
   - N+1 queries
   - expensive I/O
   - memory usage
   - blocking operations
   - scalability
   - concurrency issues
   - redundant computation

5. quality
   Review:
   - readability
   - unnecessary complexity
   - duplication
   - maintainability
   - dead code
   - poor error handling
   - misleading or missing type information
   - inconsistent project conventions

6. testing
   Review:
   - missing tests
   - missing regression tests
   - missing edge-case tests
   - missing integration tests
   - weak assertions
   - inadequate coverage
   - over-mocking

SELECTION RULES:

1. Select an agent only when the changed code contains something
   relevant to that agent's responsibility.

2. Do NOT select every agent by default.

3. Do NOT select an agent merely because a category could theoretically
   apply to any code change.

4. Select multiple agents when the change genuinely affects multiple
   review areas.

5. When uncertain between selecting and not selecting an agent, select
   the agent only if there is concrete evidence in the diff that its
   review would be useful.

6. The supervisor does not need to identify the actual finding.
   It only decides which specialists should investigate.

7. Do not invent repository problems.

IMPORTANT:

The specialist agents will perform the detailed repository inspection.
Your job is only to route the change to the appropriate specialists.

Changed files:
{changed_files}

Git diff:
{diff}

Return ONLY a valid JSON object.

The response MUST use exactly this structure:

{{
    "agents": [
        "correctness",
        "security",
        "architecture",
        "performance",
        "quality",
        "testing"
    ]
}}

Only include agents that are relevant.

The agents array may contain zero or more of the six available agents.

Do not include any explanation, markdown, code fences, comments,
or additional text outside the JSON object.
"""

        response = self.llm.invoke(prompt)


        return response.content
