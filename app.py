import streamlit as st
import asyncio
from dom_extractor import DOMExtractor
from agent_engine import VisionTestAgent

st.set_page_config(page_title="Visual E2E Test Generator", layout="wide")

st.title("🤖 Autonomous Visual Web Scraper & E2E Generator")

if "history" not in st.session_state:
    st.session_state.history = []
if "pytest_code" not in st.session_state:
    st.session_state.pytest_code = ""

with st.sidebar:
    st.header("Configuration")
    target_url = st.text_input("Target Website URL", "https://demo.playwright.dev/todomvc/")
    user_goal = st.text_area("Automation Goal", "Add a todo item named 'Build AI Agent' and press enter.")
    model_choice = st.selectbox("Vision Model", ["llava"])
    run_button = st.button("🚀 Launch Autonomous Agent")

col1, col2 = st.columns([1, 1])

if run_button:
    extractor = DOMExtractor(headless=True)
    agent = VisionTestAgent(model_name=model_choice)
    
    with col1:
        st.subheader("🖥️ Execution Screen & Logs")
        status_text = st.empty()
        image_placeholder = st.empty()
        
    with col2:
        st.subheader("📜 Generated E2E Test Code (pytest)")
        log_placeholder = st.empty()
        
    status_text.info("Extracting DOM and capturing viewport...")
    
    screenshot_bytes, elements = asyncio.run(extractor.get_page_state(target_url))
    image_placeholder.image(screenshot_bytes, caption="Current Viewport Target")
    
    status_text.info("Vision LLM analyzing next action via Ollama...")
    decision = agent.decide_next_action(screenshot_bytes, elements, user_goal, st.session_state.history)
    
    st.session_state.history.append({
        "thought": decision.get("thought"),
        "action": decision.get("action"),
        "target_id": decision.get("target_id"),
        "text_to_type": decision.get("text_to_type", ""),
        "target_text": next((e["text"] for e in elements if e["id"] == decision.get("target_id")), "Element")
    })
    
    st.session_state.pytest_code = agent.generate_pytest_script(target_url, st.session_state.history)
    
    status_text.success("Step Completed!")
    log_placeholder.json(st.session_state.history)

if st.session_state.pytest_code:
    with col2:
        st.code(st.session_state.pytest_code, language="python")
        st.download_button("Download test_suite.py", st.session_state.pytest_code, file_name="test_suite.py")
