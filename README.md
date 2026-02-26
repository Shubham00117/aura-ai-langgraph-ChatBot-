# ✨ Aura AI (Simplified Edition)

Welcome to **Aura AI**, a clean, modular, and highly readable AI assistant. This project has been refactored by a Senior Architect to prioritize **clarity over cleverness**. It demonstrates how to build a production-ready AI app with FastAPI, LangGraph, and Streamlit without unnecessary complexity.

---

## 🏗️ The Simple Architecture

We follow a clean, linear data flow:
**Frontend (Streamlit)** ➡️ **API (FastAPI)** ➡️ **Engine (LangGraph)** ➡️ **LLM (Groq/Llama-3)**

### 📂 Folder Structure
```text
.
├── backend/
│   ├── main.py      # Entry point: Initializes FastAPI and connects routes.
│   ├── routes.py    # The API: Defines the /chat endpoint and handles streaming.
│   ├── graph.py     # The Brain: Defines the LangGraph workflow and memory.
│   └── llm.py       # The Engine: Initializes the Groq Llama-3 model.
├── frontend/
│   └── app.py       # The UI: Single-file Streamlit interface with premium styling.
├── .env             # Your API Keys.
├── requirements.txt # Project dependencies.
└── start_aura.py    # One-click launcher script.
```

---

## 📖 File Explanations

### 1. `backend/llm.py`
- **What it does**: Connects to the Groq Cloud API.
- **Why it exists**: To isolate the LLM configuration in one place. If you want to switch from Groq to OpenAI, you only change this file.
- **Data Flow**: Output is a ready-to-use LLM object used by the Graph.

### 2. `backend/graph.py`
- **What it does**: Defines a "Workflow" using LangGraph.
- **Why it exists**: LangGraph allows the AI to have "State" (memory). It ensures the conversation follows a specific logic (Input -> Thinking -> Response).
- **Data Flow**: Receives a list of messages, passes them to the LLM, and returns the AI's response.

### 3. `backend/routes.py`
- **What it does**: Defines how the outside world (Frontend) talks to the Brain.
- **Why it exists**: It handles the complexities of "Streaming" responses so they appear word-by-word in the UI.
- **Data Flow**: Receives a JSON request from the Frontend ➡️ Runs the Graph ➡️ Streams back chunks of text.

### 4. `backend/main.py`
- **What it does**: Sets up the web server.
- **Why it exists**: It's the "Front Door" of your backend, handling security (CORS) and routing.

### 5. `frontend/app.py`
- **What it does**: Provides the beautiful chat interface.
- **Why it exists**: To give users a professional way to interact with the AI. It handles the "typing" visual effect and session history management.

---

## 🚀 How to Run

1. **Install Requirements**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set API Key**:
   Ensure `GROQ_API_KEY` is in your `.env` file.

3. **Launch**:
   ```bash
   python start_aura.py
   ```

*Open [http://localhost:8501](http://localhost:8501) to start chatting!*
