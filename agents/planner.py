from llm.groq_client import GroqClient
from typing import Dict, List, Any
import json


class PlannerAgent:

    def __init__(self):
        self.llm = GroqClient()
        self.available_tools = [
            "github_search",
            "github_trending",
            "weather",
            "get_repo_details",
        ]

    def plan_task(self, task: str) -> Dict[str, Any]:
        try:
            # Get plan from LLM
            plan = self.llm.generate_plan(task)

            # Validate plan structure
            plan = self._validate_plan(plan)

            return {
                "success": True,
                "task": task,
                "plan": plan,
                "error": None,
            }
        except Exception as e:
            return {
                "success": False,
                "task": task,
                "plan": None,
                "error": str(e),
            }

    def _validate_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        # Ensure required keys exist
        if "steps" not in plan:
            plan["steps"] = []
        if "required_tools" not in plan:
            plan["required_tools"] = []
        if "task" not in plan:
            plan["task"] = "Unknown task"
        if "estimated_time" not in plan:
            plan["estimated_time"] = "Unknown"

        # Validate steps
        for step in plan.get("steps", []):
            if "step_id" not in step:
                step["step_id"] = len(plan.get("steps", [])) + 1
            if "description" not in step:
                step["description"] = "No description"
            if "tool" not in step:
                step["tool"] = None
            if "tool_params" not in step:
                step["tool_params"] = {}
            if "depends_on" not in step:
                step["depends_on"] = None

        return plan

    def extract_tool_params(self, step: Dict[str, Any]) -> Dict[str, Any]:
        if "tool_params" in step and step["tool_params"]:
            return step["tool_params"]

        # Try to extract from description if not provided
        tool = step.get("tool")
        description = step.get("description")

        if tool and description:
            try:
                params = self.llm.extract_parameters(description, tool)
                return params
            except Exception as e:
                print(f"Failed to extract parameters: {e}")

        return {}
