import streamlit as st


def render_chat_history(messages):
    """
    Renders all past messages using Streamlit's chat UI.
    Uses st.markdown() inside chat_message for proper formatting (Note 12).
    """
    for message in messages:
        with st.chat_message(message['role']):
            st.markdown(message['content'])
