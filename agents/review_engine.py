from agents.architecture import ArchitectureAgent
from agents.correctness import CorrectnessAgent
from agents.performance import PerformanceAgent
from agents.quality import QualityAgent
from agents.security import SecurityAgent
from agents.testing import TestingAgent
from agents.supervisor import SupervisorAgent
from agents.consolidator import ConsolidationAgent

import json
import tools.agent_tools as agent_tools


class ReviewEngine:

    def __init__(self, llm):
        self.llm = llm

        self.supervisor = SupervisorAgent(llm)

        self.specialists = {
            "correctness": CorrectnessAgent(llm),
            "security": SecurityAgent(llm),
            "architecture": ArchitectureAgent(llm),
            "performance": PerformanceAgent(llm),
            "quality": QualityAgent(llm),
            "testing": TestingAgent(llm),
        }

        self.consolidator = ConsolidationAgent(llm)

    VALIDATION_MAP = {
        "correctness": ["architecture", "testing"],
        "security": ["correctness", "architecture"],
        "architecture": ["quality", "performance"],
        "performance": ["architecture", "correctness"],
        "quality": ["architecture", "correctness"],
        "testing": ["correctness", "quality"],
    }

    def parse_json_response(self, result):
        """Safely extract and parse JSON from an LLM response."""

        # Handle LangChain message objects.
        if hasattr(result, "content"):
            result = result.content

        # Handle Gemini/LangChain content blocks.
        if isinstance(result, list):
            text_parts = []

            for item in result:
                if isinstance(item, dict):
                    if item.get("type") == "text":
                        text_parts.append(item.get("text", ""))
                elif isinstance(item, str):
                    text_parts.append(item)

            result = "\n".join(text_parts)

        # Already parsed JSON.
        if isinstance(result, dict):
            return result

        if not isinstance(result, str):
            raise ValueError(
                f"Unsupported LLM response type: {type(result)}"
            )

        result = result.strip()

        if not result:
            return {"findings": []}

        # Remove markdown code fences.
        if result.startswith("```json"):
            result = result[len("```json"):]

        elif result.startswith("```"):
            result = result[len("```"):]

        if result.endswith("```"):
            result = result[:-3]

        result = result.strip()

        # Extract the JSON object from surrounding text.
        start = result.find("{")
        end = result.rfind("}")

        if start == -1 or end == -1:
            raise ValueError(
                f"LLM response did not contain JSON: {result}"
            )

        json_text = result[start:end + 1]

        try:
            return json.loads(json_text)

        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Failed to parse LLM JSON response: {json_text}"
            ) from exc

    def cross_validate(
        self,
        finding: dict,
        original_agent: str,
        diff: str,
        changed_files: list[str],
        repo_path: str,
    ) -> dict:

        validators = self.VALIDATION_MAP.get(original_agent, [])

        if not validators:
            return {
                "validated": False,
                "confidence": "low",
                "reason": "No suitable validator available",
            }

        # Use the first suitable validator.
        validator_name = validators[0]

        validator = self.specialists.get(validator_name)

        if validator is None:
            return {
                "validated": False,
                "confidence": "low",
                "severity_justified": False,
                "reason": f"Validator {validator_name} not available",
            }

        print(
            f"Cross-validating {original_agent} finding "
            f"with {validator_name} agent..."
        )


        validation_finding = json.dumps(finding, indent=2)
        result = validator.review(
            diff=diff,
            changed_files=changed_files,
            repo_path=repo_path,
            validation_finding=validation_finding,
        )

        result = self.parse_json_response(result)

        if not isinstance(result, dict):
            return {
                "validated": False,
                "confidence": "low",
                "severity_justified": False,
                "reason": "Validator returned an invalid response.",
            }

        return result

    def run_agents(
        self,
        diff: str,
        changed_files: list[str],
        repo_path: str,
    ):

        agent_tools.CURRENT_REPO = repo_path

        # Supervisor decides which specialists are relevant.
        selected_agents = self.supervisor.select_agents(
            diff=diff,
            changed_files=changed_files,
            repo_path=repo_path,
        )
        

        print("SUPERVISOR RAW RESULT:", repr(selected_agents))
        try: selected_agents = self.parse_json_response(selected_agents) 
        except (ValueError, json.JSONDecodeError) as exc: 
            raise ValueError( 
                f"Failed to parse supervisor response: {selected_agents}"
            ) from exc

        if not isinstance(selected_agents, dict):
            raise ValueError("Supervisor response must be a JSON object.")

        selected_agents = selected_agents.get("agents", [])

        if not isinstance(selected_agents, list):
            raise ValueError("Supervisor 'agents' field must be a list.")

        selected_agents = [
            agent_name
            for agent_name in selected_agents
            if isinstance(agent_name, str)
        ]
        findings = []

        # Run selected specialists.
        # Run selected specialists.
        for agent_name in selected_agents:

            agent = self.specialists.get(agent_name)

            if agent is None:
                print(f"⚠ Unknown agent: {agent_name}")
                continue

            print(f"Running {agent_name} review...")

            result = agent.review(
                diff=diff,
                changed_files=changed_files,
                repo_path=repo_path,
            )

            print(f"\nRAW {agent_name.upper()} RESULT:")
            print(repr(result))

            try:
                result = self.parse_json_response(result)
            except (ValueError, json.JSONDecodeError):
                print(
                    f"⚠ {agent_name} returned an invalid response."
                )
                result = {"findings": []}

            if not isinstance(result, dict):
                print(
                    f"⚠ {agent_name} returned a non-dictionary response."
                )
                result = {"findings": []}

            if "findings" not in result:
                print(
                    f"⚠ {agent_name} response has no 'findings' field."
                )
                result = {"findings": []}

            if not isinstance(result["findings"], list):
                print(
                    f"⚠ {agent_name} returned an invalid 'findings' field."
                )
                result = {"findings": []}

            findings.append({
                "agent": agent_name,
                "findings": result,
            })

        # Cross-validate high and critical findings.
        for item in findings:

            agent_name = item["agent"]

            agent_findings = item["findings"].get(
                "findings",
                []
            )

            for finding in agent_findings:

                severity = finding.get(
                    "severity",
                    ""
                ).lower()

                if severity not in ["high", "critical"]:
                    continue

                validation = self.cross_validate(
                    finding=finding,
                    original_agent=agent_name,
                    diff=diff,
                    changed_files=changed_files,
                    repo_path=repo_path,
                )

                finding["cross_validation"] = validation

        consolidated = self.consolidator.review(findings)

        return self.parse_json_response(consolidated)