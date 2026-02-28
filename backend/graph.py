import asyncio
import threading
import sqlite3
import aiosqlite
import os
from typing import Annotated, TypedDict, List
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import BaseMessage
from langchain_community.tools.ddg_search import DuckDuckGoSearchRun
from langchain_mcp_adapters.client import MultiServerMCPClient

from backend.llm import get_llm
from backend.tools import calculator, get_stock_price, query_pdf

# ── 1. Async Bridge — allows Streamlit (sync) to call async functions ──
_ASYNC_LOOP = asyncio.new_event_loop()
_ASYNC_THREAD = threading.Thread(target=_ASYNC_LOOP.run_forever, daemon=True)
_ASYNC_THREAD.start()

def run_async(coro):
    """Bridge sync -> async calls."""
    future = asyncio.run_coroutine_threadsafe(coro, _ASYNC_LOOP)
    return future.result()

# ── 2. MCP Client setup ─────────────────────────────────────────────
# We connect to our local MCP server file
mcp_server_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "mcp_server.py"))
mcp_client = MultiServerMCPClient({
    "arith_mcp": {
        "transport": "stdio",
        "command": "python3",
        "args": [mcp_server_path],
    }
})

def load_mcp_tools():
    """Fetch tools dynamically from MCP servers."""
    try:
        return run_async(mcp_client.get_tools())
    except Exception as e:
        print(f"Error loading MCP tools: {e}")
        return []

# ── 3. State definition ────────────────────────────────────────────
class ChatState(TypedDict):
    messages: Annotated[list, add_messages]

# ── 4. Nodes ──────────────────────────────────────────────────────
async def call_model(state: ChatState, config: RunnableConfig):
    """Talks to the LLM (async) and returns a response."""
    model_name = config["configurable"].get("model", "llama-3.1-8b-instant")
    llm = get_llm(model_name)
    
    # Bind all tools (Local + MCP)
    llm_with_tools = llm.bind_tools(ALL_TOOLS)
    
    # Use await for async invoke
    response = await llm_with_tools.ainvoke(state["messages"])
    return {"messages": [response]}

# ── 5. Initialize Checkpointer & Tools ───────────────────────────
async def _init_checkpointer():
    # Use aiosqlite for async persistence
    db_path = "chatbot.db"
    conn = await aiosqlite.connect(db_path, check_same_thread=False)
    return AsyncSqliteSaver(conn)

# Initialize components synchronously at module load using our bridge
checkpointer = run_async(_init_checkpointer())
mcp_tools = load_mcp_tools()

# Combine: Local Tools + DuckDuckGo + MCP Tools
ALL_TOOLS = [calculator, get_stock_price, query_pdf, DuckDuckGoSearchRun()] + mcp_tools
tool_node = ToolNode(ALL_TOOLS)

# ── 6. Build & Compile Graph ────────────────────────────────────
builder = StateGraph(ChatState)
builder.add_node("agent", call_model)
builder.add_node("tools", tool_node)

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")

chatbot = builder.compile(checkpointer=checkpointer)

# ── 7. Helper — Retrieve All Threads (Async version) ──────────
async def _alist_threads():
    all_threads = set()
    async for checkpoint in checkpointer.alist(None):
        thread_id = checkpoint.config['configurable']['thread_id']
        all_threads.add(thread_id)
    return list(all_threads)

def retrieve_all_threads():
    """Sync wrapper for Streamlit sidebar."""
    return run_async(_alist_threads())

# ── 8. Helper — Stream Chat (Bridge async -> sync generator) ──
import queue
from langchain_core.messages import AIMessage, ToolMessage

def stream_chatbot(input_data, config):
    """
    Bridges chatbot.astream (async) to a sync generator for Streamlit etc.
    Uses a Queue to pass chunks from the background loop to the main thread.
    """
    q = queue.Queue()
    
    async def run_astream():
        try:
            async for chunk, _ in chatbot.astream(
                input_data, 
                config=config, 
                stream_mode="messages"
            ):
                if chunk:
                    q.put(chunk)
        except Exception as e:
            print(f"Streaming error: {e}")
        finally:
            q.put(None) # Signal completion

    # Send to background thread
    asyncio.run_coroutine_threadsafe(run_astream(), _ASYNC_LOOP)
    
    # Yield in main thread
    while True:
        chunk = q.get()
        if chunk is None:
            break
        yield chunk

# ── 9. Helper — Load Conversation ─────────────────────────────
def load_conversation(thread_id):
    """Sync wrapper to load past messages."""
    config = {'configurable': {'thread_id': str(thread_id)}}
    async def get_messages():
        state = await chatbot.aget_state(config)
        return state.values.get('messages', [])
    return run_async(get_messages())

# ── 10. Delete Thread ─────────────────────────────────────────
def delete_thread(thread_id):
    """Sync cleanup of SQLite data."""
    thread_id_str = str(thread_id)
    # Simple DELETE using sync connection
    sync_conn = sqlite3.connect("chatbot.db")
    try:
        sync_conn.execute("DELETE FROM checkpoints WHERE thread_id = ?", (thread_id_str,))
        sync_conn.execute("DELETE FROM writes WHERE thread_id = ?", (thread_id_str,))
        sync_conn.commit()
    except Exception:
        pass
    finally:
        sync_conn.close()
