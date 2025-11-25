import os
from typing import List
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

# LangChain & AI Imports
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1. Load Environment Variables
load_dotenv()

# Safety Check: Ensure Key Exists
if not os.getenv("GROQ_API_KEY"):
    print("ERROR: GROQ_API_KEY not found in .env file!")
    # We don't raise an error here to prevent crash on startup, 
    # but the AI endpoints will fail if this isn't fixed.

app = FastAPI(title="QA Agent Backend")

# --- CONFIGURATION ---
PERSIST_DIRECTORY = "./chroma_db"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
ASSETS_DIR = "assets" # Assumes you run uvicorn from the root folder

# 2. Initialize Embedding Model
print("INFO: Initializing Embedding Model...")
embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

# 3. Initialize Vector Store (ChromaDB)
print("INFO: Connecting to Vector Store...")
vector_store = Chroma(
    collection_name="qa_knowledge_base",
    embedding_function=embeddings,
    persist_directory=PERSIST_DIRECTORY
)

# 4. Initialize LLM (Groq - Llama 3.3)
# Using the versatile model as it is the most stable current version
print("INFO: Initializing Groq LLM...")
try:
    llm = ChatGroq(
        model="llama-3.3-70b-versatile", 
        temperature=0.1 # Slight temp for better code creativity
    )
except Exception as e:
    print(f"WARNING: Failed to init ChatGroq. Check API Key. Error: {e}")

# --- DATA MODELS ---
class TestGenRequest(BaseModel):
    query: str

class ScriptGenRequest(BaseModel):
    test_case: str

# --- UTILITY FUNCTIONS ---
def process_file_content(filename: str, content: bytes) -> List[Document]:
    try:
        text_content = content.decode("utf-8")
    except UnicodeDecodeError:
        print(f"WARNING: Could not decode {filename} as UTF-8.")
        return []
    
    raw_doc = Document(page_content=text_content, metadata={"source": filename})
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    return text_splitter.split_documents([raw_doc])

def get_target_html():
    """Reads the local checkout.html file to feed into the LLM context."""
    # Robust path finding: looks for assets/ relative to current working dir
    path = os.path.join(os.getcwd(), ASSETS_DIR, "checkout.html")
    
    print(f"DEBUG: Looking for checkout.html at: {path}")
    
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    else:
        print("ERROR: checkout.html not found!")
        return ""

# --- API ENDPOINTS ---

@app.post("/upload-documents/")
async def upload_documents(files: List[UploadFile] = File(...)):
    print(f"DEBUG: Received {len(files)} files to upload.")
    documents_to_add = []
    
    for file in files:
        content = await file.read()
        chunks = process_file_content(file.filename, content)
        documents_to_add.extend(chunks)
    
    if documents_to_add:
        vector_store.add_documents(documents_to_add)
        print(f"SUCCESS: Added {len(documents_to_add)} chunks to DB.")
        return {"message": f"Successfully added {len(documents_to_add)} chunks."}
    else:
        return {"message": "No valid text content found."}

@app.post("/upload-target/")
async def upload_target(file: UploadFile = File(...)):
    print(f"DEBUG: Processing target file: {file.filename}")
    content = await file.read()
    chunks = process_file_content(file.filename, content)
    if chunks:
        vector_store.add_documents(chunks)
    return {"message": f"Target HTML '{file.filename}' processed."}

@app.post("/generate-test-cases/")
async def generate_test_cases(request: TestGenRequest):
    print(f"DEBUG: Generating tests for query: {request.query}")
    
    # 1. Retrieval
    results = vector_store.similarity_search(request.query, k=3)
    context_text = "\n\n".join([doc.page_content for doc in results])
    
    if not context_text:
        return {"response": "I don't have enough information in the knowledge base to answer that."}

    # 2. Prompt
    system_prompt = """
    You are an expert QA Automation Engineer. 
    Your goal is to generate comprehensive test cases based ONLY on the provided context.
    
    RULES:
    1. Do NOT hallucinate features. If it's not in the context, do not test it.
    2. Output MUST be a Markdown table.
    3. Columns must be: Test_ID, Feature, Test_Scenario, Expected_Result, Grounded_In (source file).
    
    CONTEXT:
    {context}
    """
    
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("user", "Generate test cases for: {query}")
    ])

    chain = prompt_template | llm | StrOutputParser()
    response = chain.invoke({"context": context_text, "query": request.query})
    
    return {"response": response, "context_used": [doc.metadata['source'] for doc in results]}

@app.post("/generate-selenium-script/")
async def generate_selenium_script(request: ScriptGenRequest):
    """
    The 'SDET' Agent:
    1. Reads the actual HTML of the target page.
    2. Takes the user's chosen test case.
    3. Writes a Python Selenium script to automate it.
    """
    print("DEBUG: --- Starting Script Generation ---")
    print(f"DEBUG: Request Test Case: {request.test_case[:50]}...")
    
    # 1. Get the Context (The actual HTML code)
    html_content = get_target_html()
    
    if len(html_content) < 50:
        print("ERROR: HTML content is empty or too short.")
        return {"response": "Error: Could not find assets/checkout.html. Make sure the file exists."}
    
    print(f"DEBUG: HTML Loaded. Length: {len(html_content)} chars.")

    # 2. Prompt Engineering for Code Generation
    system_prompt = """
    You are a Senior SDET (Software Development Engineer in Test).
    Write a complete, runnable Python Selenium script to automate the user's requested test case.
    
    RULES:
    1. Analyze the provided HTML to find REAL selectors (ID, Name, Class). Do not guess.
    2. Use 'webdriver.Chrome()'.
    3. Include all necessary imports (selenium, webdriver, By, WebDriverWait, expected_conditions).
    4. Assume the 'checkout.html' file is in the 'assets' folder relative to the script.
    5. Load the local HTML file using a file:// URL. Use this pattern:

   import os
   from pathlib import Path

   html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "assets", "checkout.html"))
   url = Path(html_path).resolve().as_uri()
   driver.get(url)
    
    CRITICAL ASSERTION RULES:
    6. NEVER hardcode expected prices (e.g. DO NOT write `assert total == "$115.00"`).
    7. ALWAYS read values dynamically from the page. 
       - Example: Read the subtotal text, strip the '$', convert to float.
       - Example: Read the shipping cost, convert to float.
       - Calculate the expected total in Python variables.
       - Assert that the displayed total matches your Python calculation.
    8. Return ONLY the Python code. Do not wrap in markdown blocks.
    
    TARGET HTML:
    {html_context}
    """
    
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("user", "Write a script for this test case: {test_case}")
    ])

    # 3. Execution
    print("DEBUG: Sending prompt to Groq (this may take 5-10 seconds)...")
    try:
        chain = prompt_template | llm | StrOutputParser()
        # We limit HTML context to avoid token overflow, though 15k is usually safe for Llama3-70b
        response = chain.invoke({"html_context": html_content[:15000], "test_case": request.test_case})
        print("DEBUG: Response received from Groq!")
        return {"response": response}
    
    except Exception as e:
        print(f"ERROR: LLM Generation failed: {e}")
        return {"response": f"Error generating script: {str(e)}"}