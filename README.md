# Aura AI - LangGraph Chatbot

Aura AI is an advanced agentic chatbot built using LangGraph, LangChain, and Streamlit. It features a modern, user-friendly web interface and equips the AI agent with a dynamic set of tools, allowing it to perform calculations, search the web, mock fetch stock prices, and even "read" uploaded PDF documents using Retrieval-Augmented Generation (RAG).

## Features

- **Agentic Workflow**: Built with [LangGraph](https://python.langchain.com/docs/langgraph) to manage stateful, multi-step agent reasoning.
- **Dynamic Tool Calling**: The agent can autonomously decide when and how to use various tools.
- **Tools Included**:
  - `calculator`: Perform basic arithmetic operations.
  - `DuckDuckGoSearchRun`: Search the web for real-time information.
  - `get_stock_price`: Mock tool to fetch stock prices.
  - `query_pdf`: Extensively query content from uploaded PDF documents.
- **PDF Document QA (RAG)**: Users can upload a PDF document in the sidebar. The application uses a local FAISS vector store and Hugging Face Embeddings to index the document, enabling the LLM to contextually answer questions about it.
- **Model Context Protocol (MCP)**: Dynamic tool binding via MCP local server integrations.
- **Conversation Persistence**: Chat history and threads are automatically saved via SQLite (`aiosqlite`) to maintain persistent sessions across different runs.
- **Streamlit Frontend**: A polished, responsive, chat-like web application UI.

## Prerequisites

- **Python 3.9+**
- **Git**

## Setup and Installation

1. **Clone the repository** (if you haven't already) or simply navigate to the project directory:
   ```bash
   cd "ChatBot Using LangGraph"
   ```

2. **Install the dependencies**:
   Make sure you have an active Python virtual environment, then install the required packages.
   ```bash
   pip3 install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Create or modify the `.env` file in the project's root directory and add your necessary API keys. At a minimum, you'll need the `GROQ_API_KEY` (which is the default LLM provider configured in `backend/llm.py`).

   Example `.env` content:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   
   # Optional LangSmith tracing:
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_API_KEY=your_langchain_api_key_here
   LANGCHAIN_PROJECT=ChatBot-Project
   ```

## Running the Application

To start the Aura AI Chatbot, run the application using Streamlit:

```bash
streamlit run start_aura.py
```

This will launch a local web server, and you can access the application in your browser (usually at `http://localhost:8501`).

## How to used the Document QA (RAG) Feature

1. Open the left sidebar in the application.
2. Locate the **Document QA** section.
3. Upload a locally saved `.pdf` file.
4. Wait a few seconds for the document to be processed (the backend will chunk the document and index it using a local FAISS database).
5. Once you see the success message, you can chat with Aura AI and ask questions directly related to the PDF! (e.g., *"Summarize the document I uploaded."* or *"What does the PDF say about X?"*).

## Project Structure

- `start_aura.py` - The entry point for the Streamlit application.
- `backend/` - Contains the Core LangGraph AI logic.
  - `graph.py` - The state graph defining the LangGraph workflow, checkpointer, and tools binding.
  - `llm.py` - Manages LLM instantiation (uses Groq by default).
  - `tools.py` - Defines custom agent tools (calculator, RAG query via PDF, stock fetch).
  - `mcp_server.py` - Local MCP server implementation for dynamically extending tools.
- `frontend/` - Contains the Streamlit visual components.
  - `app.py` - The main UI application logic and layout.
  - `components/` - Sub-components like sidebar, chat bubble, and input box.
- `faiss_index/` - Automatically generated directory to persistently store vector embeddings of uploaded PDFs.
- `chatbot.db` - Automatically generated SQLite database file for LangGraph conversation persistence.

## Architecture

This application employs an asynchronous bridging technique because LangGraph extensively uses `asyncio` while Streamlit operates synchronously. The bridge allows a seamless UI experience overlaying the complex internal asynchronous state traversals required by the Agent nodes.
