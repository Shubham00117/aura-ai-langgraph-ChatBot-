import streamlit as st
import sys
import os

# Setup path so streamlit finds our local packages
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from langchain_core.messages import HumanMessage
from backend.graph import chatbot, stream_chatbot
from frontend.styles.theme import inject_global_styles
from frontend.components.header import render_header
from frontend.components.sidebar import render_sidebar
from frontend.components.chat import render_chat_history
from frontend.components.input_box import render_input_dock
from frontend.utils.helpers import init_session_state, add_thread

# ── Page Config (Note 12: Must be the first Streamlit call) ────
st.set_page_config(
    page_title="Aura AI",
    page_icon="✨",
    layout="centered",
    initial_sidebar_state="expanded"
)
inject_global_styles()

# ── Session Setup (Notes 14 + 15) ─────────────────────────────
init_session_state()


def main():
    # 1. Render Navigation Sidebar & Header
    render_sidebar()
    render_header()
    
    # 2. Capture Input and the floating model selector
    user_input, selected_model = render_input_dock()

    # 3. Update Title if this is the very first message in this thread
    if user_input and not st.session_state['message_history']:
        title = user_input[:30] + ("..." if len(user_input) > 30 else "")
        st.session_state['thread_titles'][st.session_state['thread_id']] = title

    # 4. Render Chat History (Note 12: iterate and display past messages)
    render_chat_history(st.session_state['message_history'])

    # 5. Handle New User Input
    if user_input:
        # Add user message to display history and show it
        st.session_state['message_history'].append({'role': 'user', 'content': user_input})
        with st.chat_message('user'):
            st.markdown(user_input)

        # Register this thread in sidebar (in case it's the first message)
        add_thread(st.session_state['thread_id'])

        # # ── Build CONFIG dynamically from active thread (Note 14) ──
        # CONFIG = {
        #     'configurable': {
        #         'thread_id': st.session_state['thread_id'],
        #         'model': selected_model
        #     }
        # }
        CONFIG = {
            "configurable": {
                "thread_id": st.session_state["thread_id"],
                "model": selected_model
            },
            "metadata": {
                "thread_id": st.session_state["thread_id"]
            },
            "run_name": "chat_turn",
        }

        from langchain_core.messages import AIMessage, ToolMessage

        # ── Stream response using manual iteration ──────────
        with st.chat_message('assistant'):
            status_holder = {"box": None}
            placeholder = st.empty()
            full_response = ""

            for chunk in stream_chatbot(
                {'messages': [HumanMessage(content=user_input)]},
                config=CONFIG
            ):
                # If LLM decides to use a tool, show status
                if isinstance(chunk, ToolMessage):
                    name = getattr(chunk, "name", "tool")
                    if status_holder["box"] is None:
                        status_holder["box"] = st.status(f"✨ Using `{name}`...", expanded=True)
                        status_holder["box"].write(f"Executing tool...")
                    else:
                        status_holder["box"].update(label=f"✅ `{name}` completed.", state="complete", expanded=False)
                        status_holder["box"] = None # Reset for next tool if any

                # Only yield text content for display
                if isinstance(chunk, AIMessage) and chunk.content:
                    if isinstance(chunk.content, str):
                        full_response += chunk.content
                        placeholder.markdown(full_response + "▌")
                    # If content is a list and has strings block items (rare with these models but possible)
                    elif isinstance(chunk.content, list):
                        for item in chunk.content:
                            if isinstance(item, dict) and 'text' in item:
                                full_response += item['text']
                        placeholder.markdown(full_response + "▌")

            placeholder.markdown(full_response)
            if status_holder["box"] is not None:
                status_holder["box"].update(label="✅ Tools completed.", state="complete", expanded=False)

        # Save completed response to history (Note 13)
        st.session_state['message_history'].append(
            {'role': 'assistant', 'content': full_response}
        )


if __name__ == "__main__":
    main()
