from llm.gemini_client import GeminiClient
from typing import Dict, List, Any
import json


class VerifierAgent:

    def __init__(self):
        self.llm = GeminiClient()

    def verify_results(
        self,
        task: str,
        plan: Dict[str, Any],
        execution_results: Dict[str, Any],
    ) -> Dict[str, Any]:
        try:
            # Use LLM to verify
            verification = self.llm.verify_results(
                task,
                plan.get("steps", []),
                execution_results,
            )

            return {
                "success": True,
                "verification": verification,
                "error": None,
            }
        except Exception as e:
            return {
                "success": False,
                "verification": None,
                "error": str(e),
            }

    def format_results(self, execution_results: Dict[str, Any]) -> str:
        output = []

        # Format tool results
        for tool_name, results in execution_results.get("tool_results", {}).items():
            output.append(f"\n### {tool_name.upper()}")
            output.append("-" * 40)

            for i, result in enumerate(results, 1):
                if isinstance(result, dict):
                    output.append(f"\n**Result {i}:**")
                    output.append(self._format_dict(result))
                elif isinstance(result, list):
                    output.append(f"\n**Result {i}:**")
                    for item in result:
                        if isinstance(item, dict):
                            output.append(self._format_dict(item))
                        else:
                            output.append(str(item))
                else:
                    output.append(f"\n**Result {i}:** {result}")

        # Add errors if any
        errors = execution_results.get("errors", [])
        if errors:
            output.append("\n### ERRORS")
            output.append("-" * 40)
            for error in errors:
                output.append(f"- {error}")

        return "\n".join(output)

    def _format_dict(self, data: Dict[str, Any], indent: int = 0) -> str:
        lines = []
        prefix = "  " * indent

        for key, value in data.items():
            if isinstance(value, dict):
                lines.append(f"{prefix}**{key}:**")
                lines.append(self._format_dict(value, indent + 1))
            elif isinstance(value, list):
                lines.append(f"{prefix}**{key}:**")
                for item in value:
                    if isinstance(item, dict):
                        lines.append(self._format_dict(item, indent + 1))
                    else:
                        lines.append(f"{prefix}  - {item}")
            else:
                lines.append(f"{prefix}**{key}:** {value}")

        return "\n".join(lines)

    def generate_summary(
        self,
        task: str,
        verification: Dict[str, Any],
        execution_results: Dict[str, Any],
    ) -> Dict[str, Any]:
        summary = {
            "task": task,
            "status": "completed" if execution_results.get("success") else "failed",
            "steps_executed": len(execution_results.get("steps_executed", [])),
            "quality_score": verification.get("quality_score", 0)
            if verification
            else 0,
            "task_complete": verification.get("task_complete", False)
            if verification
            else False,
            "missing_data": verification.get("missing_data", [])
            if verification
            else [],
            "recommendations": verification.get("recommendations", [])
            if verification
            else [],
            "formatted_summary": verification.get("formatted_summary", "")
            if verification
            else "",
            "errors": execution_results.get("errors", []),
        }

        return summary
