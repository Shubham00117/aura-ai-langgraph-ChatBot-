import streamlit as st
import sys
import os

# Setup path so streamlit finds our local packages
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from langchain_core.messages import HumanMessage
from backend.graph import chatbot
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
    # 1. Capture Input first (visually stays at bottom due to CSS)
    user_input, selected_model = render_input_dock()

    # 2. Update Title if this is the very first message in this thread
    if user_input and not st.session_state['message_history']:
        title = user_input[:30] + ("..." if len(user_input) > 30 else "")
        st.session_state['thread_titles'][st.session_state['thread_id']] = title

    # 3. Render Navigation Sidebar & Header
    render_sidebar()
    render_header()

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

        # ── Build CONFIG dynamically from active thread (Note 14) ──
        CONFIG = {
            'configurable': {
                'thread_id': st.session_state['thread_id'],
                'model': selected_model
            }
        }

        # ── Stream response using st.write_stream() (Note 13) ─────
        # st.write_stream() accepts a generator and renders tokens live
        # It returns the complete final string when done
        with st.chat_message('assistant'):
            ai_message = st.write_stream(
                message_chunk.content
                for message_chunk, metadata in chatbot.stream(
                    {'messages': [HumanMessage(content=user_input)]},
                    config=CONFIG,
                    stream_mode='messages'
                )
                if message_chunk.content  # Only yield non-empty content
            )

        # Save completed response to history (Note 13)
        st.session_state['message_history'].append(
            {'role': 'assistant', 'content': ai_message}
        )


if __name__ == "__main__":
    main()
