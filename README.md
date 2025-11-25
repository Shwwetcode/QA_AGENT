# 🚀 Autonomous QA Agent – RAG-Powered Test Case & Selenium Script Generator

This project is a complete end-to-end **Autonomous QA System** built using **FastAPI**, **Streamlit**, **ChromaDB**, and **Groq Llama-3.3**.

It automates the entire QA workflow:

- Building a semantic knowledge base  
- Generating grounded test cases  
- Selecting a test scenario  
- Producing fully runnable Selenium scripts  
- Using real DOM analysis from `checkout.html`  

---

## 📌 Features

### 🔹 1. Knowledge Base Builder
Upload:

- Product specification documents (`.md`, `.txt`)
- UI/UX rules
- Real HTML target (`checkout.html`)

The system:

- Splits documents into semantic chunks  
- Converts them into vector embeddings  
- Stores them in **ChromaDB**  
- Saves the HTML file for DOM-aware automation  

---

### 🔹 2. Test Case Generator (RAG)
Given a query (e.g., *“Generate discount feature test cases”*), the system:

- Retrieves relevant chunks using **semantic search**  
- Avoids hallucinations  
- Generates structured test cases with:

  - `Test_ID`  
  - `Feature`  
  - `Test_Scenario`  
  - `Expected_Result`  
  - `Grounded_In`  

- Output rendered in clean Markdown or JSON  

---

### 🔹 3. DOM-Aware Selenium Script Generator
The backend reads the **actual HTML DOM** and generates:

- Fully runnable Python Selenium script  
- Accurate selectors (`id`, `class`, `name`)  
- `WebDriverWait` based interactions  
- Dynamic price calculations (no hardcoding)  
- Assertions & validation logic  

---

### 🔹 4. Modern Streamlit UI

Three-tab interface:

1. **Knowledge Base**  
2. **Test Planner**  
3. **Script Generator**

---

## 📁 Project Structure
        qa_agent_assignment/
        ├── assets/
        │   ├── checkout.html
        │   ├── product_specs.md
        │   └── ui_ux_guide.txt
        ├── backend/
        │   └── main.py
        ├── frontend/
        │   └── ui.py
        ├── chroma_db/
        ├── .env
        ├── .gitignore
        ├── README.md
        └── requirements.txt

---

## ⚙️ Tech Stack

### Backend:
- FastAPI  
- Groq Llama 3.3 (70B)  
- LangChain  
- ChromaDB  
- HuggingFace Embeddings  

### Frontend:
- Streamlit  

### Automation:
- Selenium Python  
- Chrome WebDriver  
