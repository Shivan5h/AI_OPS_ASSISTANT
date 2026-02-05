import sys
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.verifier import VerifierAgent


class AgentState(TypedDict):
    task: str
    plan: dict
    execution_result: dict
    verification: dict
    final_result: dict
    error: str


def planning_node(state: AgentState) -> AgentState:
    print(f"\n[PLANNER] Planning task: {state['task']}")
    
    planner = PlannerAgent()
    plan_result = planner.plan_task(state['task'])
    
    if not plan_result['success']:
        state['error'] = plan_result.get('error', 'Planning failed')
        print(f"[PLANNER] Error: {state['error']}")
        return state
    
    state['plan'] = plan_result['plan']
    print(f"[PLANNER] Generated plan with {len(state['plan'].get('steps', []))} steps")
    return state


def execution_node(state: AgentState) -> AgentState:
    if state.get('error'):
        return state
    
    print(f"\n[EXECUTOR] Executing plan steps...")
    
    executor = ExecutorAgent()
    execution_result = executor.execute_plan(state['plan'])
    
    state['execution_result'] = execution_result
    print(f"[EXECUTOR] Executed {len(execution_result.get('steps_executed', []))} steps")
    
    if execution_result.get('errors'):
        print(f"[EXECUTOR] Errors encountered: {len(execution_result['errors'])}")
    
    return state


def verification_node(state: AgentState) -> AgentState:
    if state.get('error'):
        return state
    
    print(f"\n[VERIFIER] Verifying results with Gemini...")
    
    verifier = VerifierAgent()
    verification_result = verifier.verify_results(
        state['task'],
        state['plan'],
        state['execution_result']
    )
    
    if not verification_result['success']:
        state['error'] = verification_result.get('error', 'Verification failed')
        print(f"[VERIFIER] Error: {state['error']}")
        return state
    
    state['verification'] = verification_result['verification']
    
    if state['verification']:
        quality = state['verification'].get('quality_score', 0)
        complete = state['verification'].get('task_complete', False)
        print(f"[VERIFIER] Quality score: {quality:.2f}")
        print(f"[VERIFIER] Task complete: {complete}")
    
    return state


def finalization_node(state: AgentState) -> AgentState:
    print(f"\n[FINALIZER] Generating final result...")
    
    verifier = VerifierAgent()
    
    if state.get('error'):
        state['final_result'] = {
            'success': False,
            'task': state['task'],
            'error': state['error']
        }
    else:
        summary = verifier.generate_summary(
            state['task'],
            state.get('verification'),
            state.get('execution_result', {})
        )
        
        state['final_result'] = {
            'success': True,
            'task': state['task'],
            'plan': state.get('plan'),
            'execution': state.get('execution_result'),
            'verification': state.get('verification'),
            'summary': summary
        }
    
    return state


def should_continue(state: AgentState) -> str:
    if state.get('error'):
        return 'finalize'
    return 'continue'


def create_agent_graph():
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("planner", planning_node)
    workflow.add_node("executor", execution_node)
    workflow.add_node("verifier", verification_node)
    workflow.add_node("finalizer", finalization_node)
    
    # Define edges
    workflow.set_entry_point("planner")
    workflow.add_edge("planner", "executor")
    workflow.add_edge("executor", "verifier")
    workflow.add_edge("verifier", "finalizer")
    workflow.add_edge("finalizer", END)
    
    return workflow.compile()


def process_task(task: str) -> dict:
    # Create initial state
    initial_state: AgentState = {
        'task': task,
        'plan': {},
        'execution_result': {},
        'verification': {},
        'final_result': {},
        'error': ''
    }
    
    # Create and run the graph
    graph = create_agent_graph()
    final_state = graph.invoke(initial_state)
    
    return final_state['final_result']


def display_result(result: dict):
    print("\n" + "=" * 60)
    print("FINAL RESULT")
    print("=" * 60)
    
    if not result.get('success'):
        print(f"\n❌ Task failed: {result.get('error', 'Unknown error')}")
        return
    
    summary = result.get('summary', {})
    
    print(f"\n✅ Task: {result.get('task')}")
    print(f"Status: {summary.get('status', 'unknown').upper()}")
    print(f"Steps Executed: {summary.get('steps_executed', 0)}")
    
    if summary.get('quality_score'):
        print(f"Quality Score: {summary['quality_score']:.2%}")
    
    if summary.get('formatted_summary'):
        print(f"\nSummary:\n{summary['formatted_summary']}")
    
    if summary.get('missing_data'):
        print(f"\n⚠️  Missing Data:")
        for item in summary['missing_data']:
            print(f"  - {item}")
    
    if summary.get('recommendations'):
        print(f"\n💡 Recommendations:")
        for rec in summary['recommendations']:
            print(f"  - {rec}")
    
    if summary.get('errors'):
        print(f"\n❌ Errors:")
        for error in summary['errors']:
            print(f"  - {error}")
    
    print("=" * 60)


if __name__ == "__main__":
    print("AI Operations Assistant - LangGraph + Gemini")
    print("=" * 60)
    
    # Get task from command line or use example
    if len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
    else:
        task = "Find the top 3 Python repositories on GitHub and get weather for San Francisco"
    
    print(f"\nTask: {task}\n")
    
    # Process task through LangGraph
    result = process_task(task)
    
    # Display result
    display_result(result)

