import json
import os
from typing import Optional
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


class GroqClient:

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY not found. Set it in .env or pass as argument."
            )
        self.client = Groq(api_key=self.api_key)
        self.model = "llama-3.3-70b-versatile"

    def generate_plan(self, task: str) -> dict:
        prompt = f"""You are a task planning agent. Analyze the following task and create a detailed execution plan.

Task: {task}

Return a JSON object with this exact structure:
{{
    "task": "brief task description",
    "steps": [
        {{
            "step_id": 1,
            "description": "what to do",
            "tool": "tool_name",
            "tool_params": {{"key": "value"}},
            "depends_on": null
        }}
    ],
    "required_tools": ["tool1", "tool2"],
    "estimated_time": "time estimate"
}}

Available tools:
- github_search: Search GitHub repositories (params: query)
- github_trending: Get trending repositories (params: language)
- weather: Get weather for a city (params: city)
- get_repo_details: Get repository details (params: repo)

Return ONLY valid JSON, no additional text."""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=2048,
        )

        try:
            # Extract JSON from response
            response_text = response.choices[0].message.content
            # Try to parse JSON
            plan = json.loads(response_text)
            return plan
        except json.JSONDecodeError as e:
            # Try to extract JSON if response contains extra text
            import re

            json_match = re.search(r"\{.*\}", response_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass
            raise ValueError(f"Failed to parse plan from LLM response: {e}")

    def route_step(self, step_description: str, available_tools: list) -> str:
        prompt = f"""Given this step, choose the best tool from the available list.

Step: {step_description}
Available tools: {', '.join(available_tools)}

Respond with ONLY the tool name, nothing else."""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=50,
        )

        return response.choices[0].message.content.strip()

    def verify_results(
        self, task: str, steps_executed: list, results: dict
    ) -> dict:
        prompt = f"""You are a result verification agent. Analyze if the results fully address the task.

Original Task: {task}

Steps Executed:
{json.dumps(steps_executed, indent=2)}

Results:
{json.dumps(results, indent=2)}

Return a JSON object with this exact structure:
{{
    "task_complete": true/false,
    "quality_score": 0.0-1.0,
    "missing_data": ["item1", "item2"],
    "errors": ["error1"],
    "recommendations": ["recommendation1"],
    "formatted_summary": "human-readable summary of results"
}}

Be thorough but fair. Return ONLY valid JSON."""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=2048,
        )

        try:
            verification_text = response.choices[0].message.content
            verification = json.loads(verification_text)
            return verification
        except json.JSONDecodeError as e:
            # Try to extract JSON
            import re

            json_match = re.search(r"\{.*\}", verification_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass
            raise ValueError(f"Failed to parse verification from LLM response: {e}")

    def extract_parameters(self, step_description: str, tool_name: str) -> dict:
        prompt = f"""Extract the parameters needed for this tool from the step description.

Step: {step_description}
Tool: {tool_name}

Return a JSON object with the parameters. For example:
{{"query": "value", "city": "value"}}

Return ONLY valid JSON with no additional text."""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=512,
        )

        try:
            params_text = response.choices[0].message.content
            params = json.loads(params_text)
            return params
        except json.JSONDecodeError:
            return {}
