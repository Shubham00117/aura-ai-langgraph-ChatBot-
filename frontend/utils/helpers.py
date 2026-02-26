import streamlit as st
import uuid
import sys
import os

# Setup path so we can import backend modules directly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from langchain_core.messages import HumanMessage
from backend.graph import chatbot, retrieve_all_threads, load_conversation


# ── Generate Thread ID (Note 14) ───────────────────────────────
def generate_thread_id():
    """Creates a unique ID for each conversation using uuid.uuid4()."""
    return str(uuid.uuid4())


# ── Add Thread to Sidebar List (Note 14) ───────────────────────
def add_thread(thread_id):
    """Adds a thread_id to the sidebar list — prevents duplicates."""
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)


# ── Reset Chat — New Chat Handler (Note 14) ───────────────────
def reset_chat():
    """
    Called when user clicks 'New Chat'.
    Generates a fresh thread, registers it, and clears display history.
    """
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(thread_id)                         # register in sidebar list
    st.session_state['message_history'] = []      # clear chat display
    st.session_state['thread_titles'][thread_id] = "New Chat"


# ── Resume Chat — Load Conversation from Memory (Note 14) ─────
def resume_conversation(thread_id):
    """
    Loads a past conversation from LangGraph checkpointer memory.
    Converts LangChain message objects to {'role', 'content'} dicts
    for Streamlit display.
    """
    messages = load_conversation(thread_id)
    
    temp_messages = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            role = 'user'
        else:
            role = 'assistant'
        temp_messages.append({'role': role, 'content': msg.content})
    
    # Replace session message history with loaded conversation
    st.session_state['message_history'] = temp_messages
    st.session_state['thread_id'] = thread_id


# ── Session State Initialization (Notes 14 + 15) ──────────────
def init_session_state():
    """
    Initializes all 3 required session state keys.
    On first load, populates chat_threads from SQLite DB (Note 15).
    """
    if 'message_history' not in st.session_state:
        st.session_state['message_history'] = []
    
    if 'thread_id' not in st.session_state:
        st.session_state['thread_id'] = generate_thread_id()
    
    if 'chat_threads' not in st.session_state:
        # Note 15: Load from SQLite DB instead of empty list
        st.session_state['chat_threads'] = retrieve_all_threads()
    
    if 'thread_titles' not in st.session_state:
        # Load titles from DB — use the first human message as the title
        titles = {}
        for thread_id in st.session_state['chat_threads']:
            messages = load_conversation(thread_id)
            # Find the first human message to use as the title
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    text = msg.content[:30] + ("..." if len(msg.content) > 30 else "")
                    titles[thread_id] = text
                    break
            # If no human message found, use a default label
            if thread_id not in titles:
                titles[thread_id] = "Chat"
        st.session_state['thread_titles'] = titles
    
    # Register the current thread (new or existing)
    add_thread(st.session_state['thread_id'])

