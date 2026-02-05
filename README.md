# AI Operations Assistant

An intelligent multi-agent system that accepts natural-language tasks, plans steps using Groq LLM, executes API calls, and validates results using Google Gemini. Built with LangGraph for agent orchestration.

## Architecture

### Multi-Agent System with LangGraph
- **Planner Agent**: Converts user input into structured execution plans using Groq LLM
- **Executor Agent**: Executes plan steps by calling integrated APIs with error handling
- **Verifier Agent**: Validates results and ensures completeness using Google Gemini
- **LangGraph Orchestration**: Manages agent workflow and state transitions

### LangGraph Workflow

```
User Task → [Planner] → [Executor] → [Verifier] → [Finalizer] → Result
              (Groq)      (APIs)      (Gemini)
```

### Key Features
- LangGraph-based agent coordination with explicit state management
- Dual LLM architecture: Groq (planning) + Gemini (verification)
- Real API integrations: GitHub and WeatherAPI.com
- Structured output with JSON schema compliance
- Error handling with automatic retries
- Stateful workflow with clear agent transitions

## Project Structure

```
ai_ops_assistant/
├── agents/
│   ├── __init__.py
│   ├── planner.py       # Task planning with Groq LLM
│   ├── executor.py      # API execution engine
│   └── verifier.py      # Result verification with Gemini
├── tools/
│   ├── __init__.py
│   ├── github_tool.py   # GitHub API integration
│   └── weather_tool.py  # Weather API integration
├── llm/
│   ├── __init__.py
│   ├── groq_client.py   # Groq LLM client (Planner)
│   └── gemini_client.py # Gemini client (Verifier)
├── main.py              # LangGraph orchestration
├── requirements.txt     # Python dependencies
├── .env.example         # Environment template
└── README.md            # This file
```

## Setup

### Prerequisites
- Python 3.8+
- Groq API key (free at https://console.groq.com)
- Google Gemini API key (free at https://aistudio.google.com/app/apikey)
- GitHub token (optional, for higher rate limits)

### Installation

1. **Clone/Navigate to the project**:
```bash
cd ai_ops_assistant
```

2. **Create virtual environment**:
```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment**:
```bash
# Copy template
copy .env.example .env  # Windows
cp .env.example .env    # macOS/Linux

# Edit .env and add your API keys
```

Required in `.env`:
```
GROQ_API_KEY=your_groq_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
WEATHER_API_KEY=your_weatherapi_key_here
GITHUB_TOKEN=optional_github_token
LOG_LEVEL=INFO
```

### Getting API Keys

1. **Groq API Key** (Free):
   - Visit https://console.groq.com
   - Create account and generate API key

2. **Gemini API Key** (Free):
   - Visit https://aistudio.google.com/app/apikey
   - Sign in with Google account
   - Create API key

3. **WeatherAPI Key** (Free):
   - Visit https://www.weatherapi.com
   - Sign up for free account
   - Get API key (1 million calls/month free)

4. **GitHub Token** (Optional):
   - Visit https://github.com/settings/tokens
   - Generate personal access token
   - Adds higher rate limits (5000/hr vs 60/hr)

## Usage

### Streamlit Web UI (Recommended)

```bash
streamlit run app.py
```

Then open your browser to `http://localhost:8501`

**Features:**
- Interactive task input with examples
- Real-time LangGraph workflow visualization
- Quality metrics and results dashboard
- Execution history tracking
- Detailed plan/execution/verification views

### Command Line Interface

```bash
# Run with custom task
python main.py "Find the top 3 Python repositories on GitHub"

# Run with default example
python main.py
```

### Example Tasks

```bash
# GitHub search
python main.py "Search for machine learning projects on GitHub"

# Weather query
python main.py "Get weather for San Francisco"

# Combined task
python main.py "Find Flask repository and get weather for Seattle"

# Complex multi-step
python main.py "Find top 3 Python repos and check weather in New York and Tokyo"
```

## How It Works

### LangGraph State Flow

The system uses LangGraph to orchestrate agents through a stateful workflow:

1. **Planning Node** (Planner Agent + Groq):
   - Receives user task
   - Generates structured plan with steps and tools
   - Returns: `{steps: [...], required_tools: [...], estimated_time: ...}`

2. **Execution Node** (Executor Agent):
   - Receives plan from previous node
   - Executes each step by calling appropriate tools
   - Tools: GitHub API, Weather API
   - Returns: `{tool_results: {...}, steps_executed: [...], errors: [...]}`

3. **Verification Node** (Verifier Agent + Gemini):
   - Receives task + plan + execution results
   - Validates completeness using Gemini
   - Calculates quality score (0.0-1.0)
   - Returns: `{task_complete: bool, quality_score: float, formatted_summary: str}`

4. **Finalization Node**:
   - Combines all data into final result
   - Formats output for user
   - Returns: Complete response with summary

### State Management

LangGraph manages agent state through `AgentState` TypedDict:
```python
{
    'task': str,              # Original user task
    'plan': dict,             # Generated plan
    'execution_result': dict, # API call results
    'verification': dict,     # Verification data
    'final_result': dict,     # Complete result
    'error': str              # Error tracking
}
```

### Agent Communication

Agents communicate via state passing:
- Each node receives current state
- Modifies relevant fields
- Returns updated state
- Next node receives updated state
- No direct agent-to-agent calls

## Supported Tools

### GitHub Tool
- **github_search**: Search repositories by keyword
  - Params: `query`, `sort`, `max_results`
  - Returns: Repository details (name, stars, URL, description)

- **github_trending**: Get trending repositories
  - Params: `language`, `max_results`
  - Returns: Recently popular repositories

- **get_repo_details**: Fetch specific repository information
  - Params: `repo` (owner/repo or name)
  - Returns: Detailed repo metadata

### Weather Tool
- **weather**: Get current weather for a city
  - Params: `city`
  - Returns: Temperature, humidity, conditions, wind speed

- **weather_forecast**: Get 7-day forecast
  - Params: `city`, `days`
  - Returns: Daily forecasts with temps and conditions

## API Integrations

### Groq (Planning LLM)
- **Model**: mixtral-8x7b-32768
- **Usage**: Task planning, step decomposition
- **Free Tier**: Yes
- **Rate Limit**: Generous for testing

### Google Gemini (Verification LLM)
- **Model**: gemini-pro
- **Usage**: Result verification, quality assessment
- **Free Tier**: Yes
- **Rate Limit**: 60 requests/minute

### GitHub API
- **Endpoints**: `/search/repositories`, `/repos/{owner}/{repo}`
- **Auth**: Optional (recommended for higher limits)
- **Rate Limit**: 60/hr (no auth), 5000/hr (with token)

### WeatherAPI.com
- **Endpoints**: `/current.json`, `/forecast.json`
- **Auth**: API Key required (free tier available)
- **Free Tier**: 1 million calls/month
- **Coverage**: Global
- **Website**: https://www.weatherapi.com

## Error Handling

The system includes comprehensive error handling:

1. **API Retries**: Exponential backoff (1s, 2s, 4s)
2. **Graceful Degradation**: Partial results returned when possible
3. **Error Propagation**: Errors tracked in state, execution continues
4. **LLM Fallbacks**: JSON extraction from malformed responses
5. **Timeout Management**: 10-second timeout per API call

## Example Output

```
AI Operations Assistant - LangGraph + Gemini
============================================================

Task: Find the top 3 Python repositories on GitHub

[PLANNER] Planning task: Find the top 3 Python repositories on GitHub
[PLANNER] Generated plan with 1 steps

[EXECUTOR] Executing plan steps...
[EXECUTOR] Executed 1 steps

[VERIFIER] Verifying results with Gemini...
[VERIFIER] Quality score: 0.95
[VERIFIER] Task complete: True

[FINALIZER] Generating final result...

============================================================
FINAL RESULT
============================================================

✅ Task: Find the top 3 Python repositories on GitHub
Status: COMPLETED
Steps Executed: 1
Quality Score: 95.00%

Summary:
Found 3 top Python repositories:

1. **python/cpython** - 51,234 stars
   Official Python programming language repository
   https://github.com/python/cpython

2. **tensorflow/tensorflow** - 182,456 stars
   Machine learning framework
   https://github.com/tensorflow/tensorflow

3. **django/django** - 75,123 stars
   High-level Python web framework
   https://github.com/django/django

============================================================
```

## Development Notes

### Adding New Tools

1. Create tool file in `tools/`:
```python
class MyTool:
    def my_function(self, param: str):
        # Implementation
        return result
```

2. Register in `agents/executor.py`:
```python
self.tools = {
    "my_tool": MyTool().my_function,
    # ... existing tools
}
```

3. Update planner's available tools list in `agents/planner.py`

### Modifying LangGraph Flow

To add new nodes or change workflow:

1. Define new node function in `main.py`:
```python
def my_node(state: AgentState) -> AgentState:
    # Process state
    return state
```

2. Add to workflow in `create_agent_graph()`:
```python
workflow.add_node("my_node", my_node)
workflow.add_edge("previous_node", "my_node")
```

### Using Different LLM Models

**Groq**: Change model in `llm/groq_client.py`:
```python
self.model = "llama2-70b-4096"  # or other Groq models
```

**Gemini**: Change model in `llm/gemini_client.py`:
```python
self.model = genai.GenerativeModel('gemini-1.5-pro')
```

## Troubleshooting

### "GROQ_API_KEY not found"
- Ensure `.env` file exists in project root
- Check key is correctly formatted without quotes
- Verify environment variables are loaded

### "GEMINI_API_KEY not found"
- Get key from https://aistudio.google.com/app/apikey
- Add to `.env` file
- Restart terminal/application

### "Rate limit exceeded" (GitHub)
- Add GitHub token to `.env`
- Or wait 1 hour for rate limit reset

### "City not found" (Weather)
- Try full city name: "San Francisco" not "SF"
- Try with country: "London, UK"

### LangGraph errors
- Ensure `langgraph` and `langchain-core` are installed
- Check Python version >= 3.8
- Reinstall: `pip install --upgrade langgraph`

## Performance

- **First execution**: ~10-20 seconds (LLM initialization)
- **Subsequent runs**: ~5-10 seconds
- **Planning**: 3-5 seconds (Groq LLM)
- **Execution**: 2-5 seconds (API calls)
- **Verification**: 3-5 seconds (Gemini LLM)

## Dependencies

```
groq==0.4.1                    # Groq LLM for planning
google-generativeai==0.3.2     # Gemini for verification
langgraph==0.0.28              # Agent orchestration
langchain-core==0.1.23         # LangGraph dependency
python-dotenv==1.0.0           # Environment management
requests==2.31.0               # HTTP client
pydantic==2.5.0                # Data validation
```

## License

MIT License - Feel free to use and modify!

## Credits

- **LangGraph**: Agent orchestration framework by LangChain
- **Groq**: Fast LLM inference for planning
- **Google Gemini**: Result verification and quality assessment
- **GitHub API**: Repository search and metadata
- **WeatherAPI.com**: Weather data and forecasts

---

**Built with**: Python, LangGraph, Groq, Gemini, GitHub API, WeatherAPI.com  
**Architecture**: Multi-Agent System with LangGraph Orchestration  
**Status**: Production Ready ✅
