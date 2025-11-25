import streamlit as st
import requests
import json

# --- CONFIGURATION ---
BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Autonomous QA Agent",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Autonomous QA Agent")
st.markdown("""
This agent ingests project documentation and HTML to generate **Test Cases** and **Selenium Scripts** automatically.
""")

# --- SIDEBAR: STATUS ---
st.sidebar.header("System Status")
try:
    health = requests.get(f"{BACKEND_URL}/health")
    if health.status_code == 200:
        st.sidebar.success("Backend Online ✅")
        st.sidebar.info(f"Model: {health.json().get('model')}")
    else:
        st.sidebar.error("Backend Error ❌")
except:
    st.sidebar.error("Backend Offline ❌")
    st.sidebar.warning("Please run: uvicorn backend.main:app --reload")

# --- TABS ---
tab1, tab2, tab3 = st.tabs(["📂 Knowledge Base", "🧪 Test Planner", "💻 Script Generator"])

# ==========================
# TAB 1: KNOWLEDGE BASE
# ==========================
with tab1:
    st.header("1. Build the Brain")
    st.write("Upload your project documents and target HTML here.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Support Documents")
        uploaded_docs = st.file_uploader(
            "Upload Requirements (MD, TXT)", 
            accept_multiple_files=True,
            type=["md", "txt", "json"]
        )
        if st.button("Upload Documents", type="primary"):
            if uploaded_docs:
                files = [('files', (file.name, file, file.type)) for file in uploaded_docs]
                with st.spinner("Ingesting documents..."):
                    try:
                        res = requests.post(f"{BACKEND_URL}/upload-documents/", files=files)
                        if res.status_code == 200:
                            st.success(res.json()['message'])
                        else:
                            st.error("Upload failed.")
                    except Exception as e:
                        st.error(f"Connection Error: {e}")
            else:
                st.warning("Please select files first.")

    with col2:
        st.subheader("Target Application")
        uploaded_html = st.file_uploader("Upload checkout.html", type=["html"])
        if st.button("Upload Target HTML"):
            if uploaded_html:
                files = {'file': (uploaded_html.name, uploaded_html, 'text/html')}
                with st.spinner("Analyzing DOM structure..."):
                    try:
                        res = requests.post(f"{BACKEND_URL}/upload-target/", files=files)
                        if res.status_code == 200:
                            st.success(res.json()['message'])
                        else:
                            st.error("Upload failed.")
                    except Exception as e:
                        st.error(f"Connection Error: {e}")
            else:
                st.warning("Please select the HTML file.")

# ==========================
# TAB 2: TEST PLANNER (RAG)
# ==========================
with tab2:
    st.header("2. Generate Test Cases")
    st.write("Ask the agent to generate test scenarios based on the uploaded docs.")
    
    feature_query = st.text_input(
        "What feature do you want to test?", 
        placeholder="e.g., Generate positive and negative tests for the discount code logic"
    )
    
    if st.button("Generate Test Plan"):
        if feature_query:
            with st.spinner("Consulting knowledge base..."):
                try:
                    payload = {"query": feature_query}
                    res = requests.post(f"{BACKEND_URL}/generate-test-cases/", json=payload)
                    
                    if res.status_code == 200:
                        data = res.json()
                        st.markdown("### 📋 Generated Test Plan")
                        st.markdown(data['response'])
                        
                        st.info("ℹ️ Sources Used:")
                        st.json(data.get('context_used', []))
                    else:
                        st.error(f"Error: {res.text}")
                except Exception as e:
                    st.error(f"Connection Error: {e}")
        else:
            st.warning("Please enter a query.")

# ==========================
# TAB 3: SCRIPT GENERATOR
# ==========================
with tab3:
    st.header("3. Generate Selenium Code")
    st.write("Turn a specific test scenario into executable Python code.")
    
    # User can copy-paste a scenario from Tab 2
    test_case_input = st.text_area(
        "Paste a Test Scenario here:",
        placeholder="e.g., Apply a valid discount code 'SAVE15' and verify total is reduced by 15%",
        height=100
    )
    
    if st.button("Generate Python Script", type="primary"):
        if test_case_input:
            with st.spinner("Writing Selenium code (this takes 5-10s)..."):
                try:
                    payload = {"test_case": test_case_input}
                    # Increased timeout for code generation
                    res = requests.post(
                        f"{BACKEND_URL}/generate-selenium-script/", 
                        json=payload,
                        timeout=60 
                    )
                    
                    if res.status_code == 200:
                        data = res.json()
                        script_content = data['response']
                        
                        # Clean up markdown tags if the LLM added them
                        clean_code = script_content.replace("```python", "").replace("```", "")
                        
                        st.subheader("🐍 Generated Script")
                        st.code(clean_code, language="python")
                        st.success("Script generated! Copy above to run.")
                    else:
                        st.error(f"Error: {res.text}")
                except Exception as e:
                    st.error(f"Connection Error: {e}")
        else:
            st.warning("Please describe the test case first.")
