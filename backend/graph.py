import sqlite3
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain_core.runnables import RunnableConfig
from backend.llm import get_llm

# ── 1. State — what the AI remembers ──────────────────────────
class ChatState(TypedDict):
    messages: Annotated[list, add_messages]

# ── 2. Node — the brain ──────────────────────────────────────
def call_model(state: ChatState, config: RunnableConfig):
    """Talks to the LLM and returns a response."""
    model_name = config["configurable"].get("model", "llama-3.1-8b-instant")
    llm = get_llm(model_name)
    # Use sync invoke — required for chatbot.stream() (sync API from Streamlit)
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

# ── 3. SQLite Checkpointer — persists to disk ─────────────────
# Note 15: SqliteSaver replaces InMemorySaver so conversations survive restarts
conn = sqlite3.connect(database="chatbot.db", check_same_thread=False)
checkpointer = SqliteSaver(conn)

# ── 4. Build & Compile Graph ──────────────────────────────────
builder = StateGraph(ChatState)
builder.add_node("agent", call_model)
builder.add_edge(START, "agent")
builder.add_edge("agent", END)

chatbot = builder.compile(checkpointer=checkpointer)

# ── 5. Retrieve All Threads from SQLite (Note 15) ─────────────
def retrieve_all_threads():
    """
    Query SQLite for all saved thread IDs.
    Uses a set() to deduplicate — one thread has many checkpoints.
    """
    all_threads = set()
    for checkpoint in checkpointer.list(None):
        thread_id = checkpoint.config['configurable']['thread_id']
        all_threads.add(thread_id)
    return list(all_threads)

# ── 6. Load Conversation from LangGraph Memory (Note 14) ──────
def load_conversation(thread_id):
    """
    Fetches past messages from LangGraph checkpointer for a given thread_id.
    Returns a list of LangChain message objects.
    """
    config = {'configurable': {'thread_id': str(thread_id)}}
    state = chatbot.get_state(config)
    return state.values.get('messages', [])

# ── 7. Delete Thread from SQLite DB ───────────────────────────
def delete_thread(thread_id):
    """
    Deletes all checkpoint data for a thread from the SQLite database.
    Without this, deleted chats reappear on refresh because
    retrieve_all_threads() reads from the DB.
    """
    thread_id_str = str(thread_id)
    try:
        conn.execute("DELETE FROM checkpoints WHERE thread_id = ?", (thread_id_str,))
        conn.execute("DELETE FROM writes WHERE thread_id = ?", (thread_id_str,))
        conn.commit()
    except Exception:
        # Tables might have different names depending on version, try to commit anyway
        conn.commit()

