"""Streamlit UI for AI Operations Assistant with LangGraph."""

import streamlit as st
import json
from main import process_task
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="AI Operations Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown(
    """
    <style>
    .main {
        padding: 2rem;
    }
    .stAlert {
        margin: 1rem 0;
    }
    .workflow-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
        text-align: center;
        font-weight: bold;
    }
    .agent-card {
        background-color: #f8f9fa;
        border-left: 4px solid #667eea;
        padding: 1rem;
        border-radius: 5px;
        margin: 0.5rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize session state
if "execution_history" not in st.session_state:
    st.session_state.execution_history = []

# Header
st.markdown("# 🤖 AI Operations Assistant")
st.markdown("**LangGraph Orchestration | Groq (Planning) + Gemini (Verification)**")

# Sidebar
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    
    # API Status Check
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    groq_key = os.getenv("GROQ_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")
    
    if groq_key:
        st.success("✅ Groq API Key configured")
    else:
        st.error("❌ Groq API Key missing")
        st.markdown("[Get Groq Key](https://console.groq.com)")
    
    if gemini_key:
        st.success("✅ Gemini API Key configured")
    else:
        st.error("❌ Gemini API Key missing")
        st.markdown("[Get Gemini Key](https://aistudio.google.com/app/apikey)")
    
    st.markdown("---")
    st.markdown("## 🎯 Example Tasks")
    
    example_tasks = [
        "Find the top 3 Python repositories on GitHub",
        "Get weather for San Francisco and New York",
        "Search for machine learning projects on GitHub",
        "Find Flask repository and check Seattle weather",
        "Get trending JavaScript repos",
    ]
    
    selected_example = st.selectbox(
        "Quick select:",
        [""] + example_tasks,
        index=0
    )
    
    st.markdown("---")
    st.markdown("## 📊 Statistics")
    st.metric("Tasks Processed", len(st.session_state.execution_history))
    
    if st.button("🗑️ Clear History"):
        st.session_state.execution_history = []
        st.rerun()

# Main content
st.markdown("## 🚀 Execute Task")

# LangGraph Workflow Visualization
with st.expander("📊 View LangGraph Workflow", expanded=False):
    st.markdown("""
    <div class="workflow-box">
        User Input → Planner (Groq) → Executor (APIs) → Verifier (Gemini) → Result
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="agent-card">
        <strong>🎯 Planner</strong><br>
        Groq LLM<br>
        Task → Plan
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="agent-card">
        <strong>⚙️ Executor</strong><br>
        API Calls<br>
        Plan → Results
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="agent-card">
        <strong>✅ Verifier</strong><br>
        Gemini LLM<br>
        Validate Quality
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="agent-card">
        <strong>📤 Finalizer</strong><br>
        Format Output<br>
        Return Result
        </div>
        """, unsafe_allow_html=True)

# Task input
task_input = st.text_area(
    "Enter your task:",
    value=selected_example,
    height=100,
    placeholder="e.g., Find top Python repositories and get weather for San Francisco",
    key="task_input"
)

col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    execute_button = st.button("▶️ Execute Task", type="primary", use_container_width=True)

with col2:
    if st.button("📋 View History", use_container_width=True):
        st.session_state.show_history = True

with col3:
    if st.button("📖 Help", use_container_width=True):
        st.session_state.show_help = True

# Execute task
if execute_button and task_input:
    if not groq_key or not gemini_key:
        st.error("⚠️ Please configure API keys in .env file")
    else:
        with st.spinner("🔄 Processing through LangGraph workflow..."):
            progress_container = st.container()
            
            # Progress indicators
            with progress_container:
                status = st.status("Processing task...", expanded=True)
                
                with status:
                    st.write("🎯 Planning with Groq LLM...")
                    st.write("⚙️ Executing API calls...")
                    st.write("✅ Verifying with Gemini...")
                    st.write("📤 Finalizing results...")
            
            try:
                # Process task
                start_time = datetime.now()
                result = process_task(task_input)
                duration = (datetime.now() - start_time).total_seconds()
                
                # Update status
                status.update(label="✅ Task completed!", state="complete")
                
                # Store in history
                st.session_state.execution_history.append({
                    "task": task_input,
                    "timestamp": datetime.now().isoformat(),
                    "result": result,
                    "duration": duration
                })
                
                # Display results
                st.markdown("---")
                st.markdown("## 📊 Results")
                
                if result.get('success'):
                    summary = result.get('summary', {})
                    
                    # Metrics
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Status", "✅ SUCCESS")
                    with col2:
                        st.metric("Steps", summary.get('steps_executed', 0))
                    with col3:
                        quality = summary.get('quality_score', 0)
                        st.metric("Quality", f"{quality:.0%}")
                    with col4:
                        st.metric("Duration", f"{duration:.1f}s")
                    
                    # Summary
                    if summary.get('formatted_summary'):
                        st.markdown("### 📝 Summary")
                        st.markdown(summary['formatted_summary'])
                    
                    # Display GitHub repositories with clickable links
                    execution = result.get('execution', {})
                    tool_results = execution.get('tool_results', {})
                    
                    if 'github_search' in tool_results or 'github_trending' in tool_results or 'get_repo_details' in tool_results:
                        st.markdown("### 🔗 GitHub Repositories")
                        
                        repos = []
                        # Collect all repository results
                        for tool in ['github_search', 'github_trending', 'get_repo_details']:
                            if tool in tool_results:
                                for result_list in tool_results[tool]:
                                    if isinstance(result_list, list):
                                        repos.extend(result_list)
                                    elif isinstance(result_list, dict):
                                        repos.append(result_list)
                        
                        # Display unique repositories
                        seen = set()
                        for repo in repos:
                            if isinstance(repo, dict) and 'url' in repo:
                                repo_name = repo.get('full_name') or repo.get('name')
                                if repo_name and repo_name not in seen:
                                    seen.add(repo_name)
                                    col1, col2, col3 = st.columns([3, 1, 1])
                                    with col1:
                                        st.markdown(f"**[{repo_name}]({repo['url']})**")
                                        if repo.get('description'):
                                            st.caption(repo['description'][:150] + '...' if len(repo.get('description', '')) > 150 else repo.get('description', ''))
                                    with col2:
                                        if repo.get('stars') is not None:
                                            st.metric("⭐ Stars", f"{repo['stars']:,}")
                                    with col3:
                                        if repo.get('language'):
                                            st.metric("💻 Language", repo['language'])
                                    st.markdown("---")
                    
                    # Missing data warning
                    if summary.get('missing_data'):
                        st.warning(f"⚠️ Missing data: {', '.join(summary['missing_data'])}")
                    
                    # Recommendations
                    if summary.get('recommendations'):
                        st.info("💡 **Recommendations:**\n" + "\n".join([f"- {r}" for r in summary['recommendations']]))
                    
                    # Errors
                    if summary.get('errors'):
                        st.error("❌ **Errors:**\n" + "\n".join([f"- {e}" for e in summary['errors']]))
                    
                    # Detailed view
                    with st.expander("🔍 View Detailed Results"):
                        tab1, tab2, tab3 = st.tabs(["Plan", "Execution", "Verification"])
                        
                        with tab1:
                            if result.get('plan'):
                                st.json(result['plan'])
                            else:
                                st.info("No plan data available")
                        
                        with tab2:
                            if result.get('execution'):
                                st.json(result['execution'])
                            else:
                                st.info("No execution data available")
                        
                        with tab3:
                            if result.get('verification'):
                                st.json(result['verification'])
                            else:
                                st.info("No verification data available")
                
                else:
                    st.error(f"❌ Task failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                status.update(label="❌ Task failed!", state="error")
                st.error(f"Error processing task: {str(e)}")
                st.exception(e)

# History view
if st.session_state.get('show_history'):
    st.markdown("---")
    st.markdown("## 📜 Execution History")
    
    if not st.session_state.execution_history:
        st.info("No tasks executed yet.")
    else:
        for i, record in enumerate(reversed(st.session_state.execution_history), 1):
            with st.expander(f"Task {i}: {record['task'][:60]}... - {record['timestamp'][:19]}"):
                result = record['result']
                
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Task:** {record['task']}")
                    if result.get('summary'):
                        st.write(f"**Status:** {result['summary'].get('status', 'unknown')}")
                        st.write(f"**Steps:** {result['summary'].get('steps_executed', 0)}")
                        if result['summary'].get('quality_score'):
                            st.write(f"**Quality:** {result['summary']['quality_score']:.0%}")
                
                with col2:
                    st.metric("Duration", f"{record.get('duration', 0):.1f}s")
                
                if st.button("📋 View Full Details", key=f"details_{i}"):
                    st.json(result)

# Help section
if st.session_state.get('show_help'):
    st.markdown("---")
    st.markdown("## 📖 Help & Documentation")
    
    st.markdown("""
    ### 🎯 How to Use
    
    1. **Enter your task** in natural language
    2. Click **Execute Task** to start the LangGraph workflow
    3. Watch as the system processes through:
       - **Planner** (Groq): Creates execution plan
       - **Executor**: Calls GitHub/Weather APIs
       - **Verifier** (Gemini): Validates results
       - **Finalizer**: Formats output
    4. View results with quality metrics
    
    ### 💡 Example Tasks
    
    - "Find the top 3 Python repositories on GitHub"
    - "Get weather for San Francisco"
    - "Search for machine learning projects on GitHub"
    - "Find Flask repository and check Seattle weather"
    - "Get trending JavaScript repos and NYC weather"
    
    ### 🔧 Available Tools
    
    **GitHub:**
    - Search repositories by keyword
    - Get trending repositories
    - Fetch repository details
    
    **Weather:**
    - Current weather for any city
    - 7-day weather forecast
    
    ### ⚙️ Setup
    
    1. Get API keys:
       - [Groq](https://console.groq.com) (Free)
       - [Gemini](https://aistudio.google.com/app/apikey) (Free)
    
    2. Add to `.env` file:
       ```
       GROQ_API_KEY=your_groq_key
       GEMINI_API_KEY=your_gemini_key
       ```
    
    3. Restart the app
    
    ### 🏗️ Architecture
    
    The system uses **LangGraph** for orchestrating agents:
    - State-based workflow
    - Clear agent transitions
    - Error handling at each node
    - Dual LLM architecture (Groq + Gemini)
    """)

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666;'>
    <p>🤖 AI Operations Assistant | LangGraph + Groq + Gemini | Built with Streamlit</p>
    </div>
    """,
    unsafe_allow_html=True,
)
