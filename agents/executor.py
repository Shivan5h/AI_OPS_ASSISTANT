from tools.github_tool import GitHubTool
from tools.weather_tool import WeatherTool
from typing import Dict, List, Any, Callable
import json


class ExecutorAgent:

    def __init__(self):
        self.tools = {
            "github_search": GitHubTool().search_repositories,
            "github_trending": GitHubTool().get_trending_repositories,
            "get_repo_details": self._get_repo_details,
            "weather": WeatherTool().get_current_weather,
            "weather_forecast": WeatherTool().get_forecast,
        }
        self.execution_history = []

    def execute_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        results = {
            "steps_executed": [],
            "tool_results": {},
            "errors": [],
            "success": True,
        }

        steps = plan.get("steps", [])
        step_outputs = {}  # Store outputs by step_id for dependency resolution

        for step in steps:
            try:
                # Resolve dependencies - replace placeholder params with actual values
                step_with_resolved_params = self._resolve_step_dependencies(
                    step, step_outputs
                )
                
                step_result = self.execute_step(step_with_resolved_params)
                
                # Store output for this step
                step_outputs[step.get("step_id")] = step_result
                
                results["steps_executed"].append(
                    {
                        "step_id": step.get("step_id"),
                        "description": step.get("description"),
                        "tool": step.get("tool"),
                        "status": "completed" if step_result else "failed",
                    }
                )

                if step_result:
                    tool_name = step.get("tool")
                    if tool_name not in results["tool_results"]:
                        results["tool_results"][tool_name] = []
                    results["tool_results"][tool_name].append(step_result)

            except Exception as e:
                error_msg = f"Step {step.get('step_id')}: {str(e)}"
                results["errors"].append(error_msg)
                results["success"] = False
                print(f"Execution error: {error_msg}")

        return results

    def _resolve_step_dependencies(
        self, step: Dict[str, Any], step_outputs: Dict[int, Any]
    ) -> Dict[str, Any]:
        depends_on = step.get("depends_on")
        if not depends_on or depends_on not in step_outputs:
            return step
        
        # Get the output from the dependency step
        dependency_output = step_outputs[depends_on]
        if not dependency_output:
            return step
        
        # Create a copy of the step
        resolved_step = step.copy()
        tool_params = step.get("tool_params", {}).copy()
        
        # Handle get_repo_details specifically
        if step.get("tool") == "get_repo_details":
            # Extract repository names from github_trending or github_search results
            if isinstance(dependency_output, list) and len(dependency_output) > 0:
                # Get the step_id to determine which repo (1st, 2nd, or 3rd)
                step_id = step.get("step_id")
                depends_on_id = depends_on
                
                # Calculate index: if step 2 depends on step 1, index=0; step 3→index=1, etc.
                index = step_id - depends_on_id - 1
                
                if 0 <= index < len(dependency_output):
                    repo_data = dependency_output[index]
                    # Use full_name if available, otherwise name
                    repo_name = repo_data.get("full_name") or repo_data.get("name")
                    if repo_name:
                        tool_params["repo"] = repo_name
        
        resolved_step["tool_params"] = tool_params
        return resolved_step

    def execute_step(self, step: Dict[str, Any]) -> Any:
        tool_name = step.get("tool")
        params = step.get("tool_params", {})

        if not tool_name or tool_name not in self.tools:
            print(f"Tool not found: {tool_name}")
            return None

        try:
            tool = self.tools[tool_name]
            result = self._call_tool(tool, params)

            # Record in history
            self.execution_history.append(
                {
                    "tool": tool_name,
                    "params": params,
                    "result": result,
                    "status": "success" if result else "failed",
                }
            )

            return result
        except Exception as e:
            print(f"Tool execution failed for {tool_name}: {e}")
            self.execution_history.append(
                {
                    "tool": tool_name,
                    "params": params,
                    "result": None,
                    "status": "error",
                    "error": str(e),
                }
            )
            return None

    def _call_tool(self, tool: Callable, params: Dict[str, Any]) -> Any:
        if not params:
            return tool()

        # Try calling with keyword arguments
        try:
            return tool(**params)
        except TypeError:
            # Try calling with positional arguments
            try:
                args = list(params.values())
                return tool(*args)
            except Exception:
                # Call with no arguments
                return tool()

    def _get_repo_details(self, repo: str) -> Dict[str, Any]:
        parts = repo.split("/")
        if len(parts) == 2:
            owner, name = parts
        else:
            # Try to find the repo first
            gh = GitHubTool()
            results = gh.search_repositories(repo, max_results=1)
            if results:
                full_name = results[0]["full_name"]
                owner, name = full_name.split("/")
            else:
                return None

        gh = GitHubTool()
        return gh.get_repository_details(owner, name)

    def get_execution_history(self) -> List[Dict[str, Any]]:
        return self.execution_history.copy()
