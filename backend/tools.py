from langchain_core.tools import tool
import requests
import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

INDEX_PATH = os.path.join(os.path.dirname(__file__), "..", "faiss_index")

def process_pdf(file_path: str):
    """Process a PDF and update the FAISS index."""
    loader = PyPDFLoader(file_path)
    docs = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)
    
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    if os.path.exists(INDEX_PATH):
        vectorstore = FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
        vectorstore.add_documents(splits)
    else:
        vectorstore = FAISS.from_documents(splits, embeddings)
    
    vectorstore.save_local(INDEX_PATH)

@tool
def query_pdf(query: str) -> str:
    """Use this tool to fetch data from the uploaded PDF document to answer questions about it. Provide the query to search."""
    if not os.path.exists(INDEX_PATH):
        return "No PDF document has been uploaded or processed yet."
    
    try:
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        vectorstore = FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
        retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
        docs = retriever.invoke(query)
        if not docs:
            return "No relevant information found in the document."
        
        context = "\n\n".join(doc.page_content for doc in docs)
        return f"Context from document:\n{context}\n\nNote: Use this context to answer the user's question."
    except Exception as e:
        return f"Error querying document: {str(e)}"

@tool
def calculator(a: float, b: float, operation: str) -> str:
    """Perform basic arithmetic operations: add, subtract, multiply, divide."""
    if operation == "add":
        return str(a + b)
    elif operation == "subtract":
        return str(a - b)
    elif operation == "multiply":
        return str(a * b)
    elif operation == "divide":
        if b == 0:
            return "Error: Division by zero"
        return str(a / b)
    else:
        return "Error: Unknown operation"

@tool
def get_stock_price(symbol: str) -> str:
    """Fetch the current stock price for a given symbol (e.g., AAPL)."""
    # Using a public API or a mock for demonstration
    try:
        # Note: In a real app, you'd use a real API key.
        # This is a mock response for demonstration.
        return f"The current price of {symbol} is $150.00 (Mock Data)"
    except Exception as e:
        return f"Error fetching stock price: {str(e)}"
