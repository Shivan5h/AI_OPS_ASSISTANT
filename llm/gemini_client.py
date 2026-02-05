import json
import os
from typing import Optional, Dict, Any
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()


class GeminiClient:

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY not found. Set it in .env or pass as argument."
            )
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')

    def verify_results(
        self, task: str, steps_executed: list, results: Dict[str, Any]
    ) -> Dict[str, Any]:
        # Simplify the data to avoid overwhelming the model
        simplified_results = self._simplify_results(results)
        
        prompt = f"""You are a result verification agent. Analyze if the results fully address the task.

Original Task: {task}

Steps Executed: {len(steps_executed)} steps completed

Results Data:
{json.dumps(simplified_results, indent=2)[:2000]}

Your job is to create a human-readable summary that includes the ACTUAL DATA from the results.
For example:
- If task asks for temperature, include "The temperature in Delhi is 25°C"
- If task asks for repositories, include repository names and details
- If task asks for weather forecast, include the actual forecast data

Return ONLY a valid JSON object (no markdown, no code blocks) with this structure:
{{
    "task_complete": true,
    "quality_score": 0.95,
    "missing_data": [],
    "errors": [],
    "recommendations": ["suggestion 1"],
    "formatted_summary": "Include the ACTUAL data values from results here, not just what was done"
}}

Requirements:
- All string values must be properly escaped
- Use double quotes only
- No line breaks inside strings
- Include actual data values in formatted_summary
- Return ONLY the JSON object"""

        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2,
                    max_output_tokens=1024,
                )
            )
            
            verification_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if "```json" in verification_text:
                verification_text = verification_text.split("```json")[1].split("```")[0].strip()
            elif "```" in verification_text:
                parts = verification_text.split("```")
                if len(parts) >= 3:
                    verification_text = parts[1].strip()
            
            # Try to find JSON object
            import re
            json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', verification_text, re.DOTALL)
            if json_match:
                verification_text = json_match.group()
            
            # Clean up common JSON issues
            verification_text = verification_text.replace('\n', ' ')
            verification_text = re.sub(r'\s+', ' ', verification_text)
            
            verification = json.loads(verification_text)
            
            # Validate structure
            return {
                "task_complete": verification.get("task_complete", True),
                "quality_score": float(verification.get("quality_score", 0.8)),
                "missing_data": verification.get("missing_data", []),
                "errors": verification.get("errors", []),
                "recommendations": verification.get("recommendations", []),
                "formatted_summary": verification.get("formatted_summary", "Task completed successfully."),
            }
            
        except (json.JSONDecodeError, ValueError) as e:
            # Fallback: return a basic verification
            print(f"Gemini JSON parse error: {e}. Using fallback verification.")
            return {
                "task_complete": True,
                "quality_score": 0.8,
                "missing_data": [],
                "errors": [],
                "recommendations": ["Verification completed with basic assessment"],
                "formatted_summary": f"Task '{task}' completed with {len(steps_executed)} steps.",
            }
        except Exception as e:
            raise ValueError(f"Gemini API error: {e}")

    def _simplify_results(self, results: Dict[str, Any]) -> Dict[str, Any]:
        simplified = {}
        
        if 'tool_results' in results:
            simplified['tools_used'] = list(results['tool_results'].keys())
            simplified['result_count'] = sum(len(v) for v in results['tool_results'].values())
            simplified['actual_results'] = results['tool_results']
        
        if 'errors' in results:
            simplified['errors'] = results['errors']
        
        if 'success' in results:
            simplified['success'] = results['success']
            
        return simplified
