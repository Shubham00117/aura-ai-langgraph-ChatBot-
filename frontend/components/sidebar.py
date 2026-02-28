import streamlit as st
from frontend.utils.helpers import reset_chat, resume_conversation
from backend.graph import delete_thread


def _handle_delete(thread_id):
    """
    Safely deletes a thread from session state.
    Called when user clicks the 🗑️ button.
    """
    # 1. Delete from SQLite DB so it doesn't reappear on refresh
    delete_thread(thread_id)
    
    # 2. Remove from session state thread list
    if thread_id in st.session_state['chat_threads']:
        st.session_state['chat_threads'].remove(thread_id)
    
    # 2. Remove title
    st.session_state.get('thread_titles', {}).pop(thread_id, None)
    
    # 3. If we just deleted the active thread, switch to another
    if st.session_state['thread_id'] == thread_id:
        if st.session_state['chat_threads']:
            resume_conversation(st.session_state['chat_threads'][-1])
        else:
            reset_chat()


def render_sidebar():
    """
    Renders the sidebar with:
    - App title
    - 'New Chat' button → triggers reset_chat() (Note 14)
    - 'My Conversations' section with clickable thread buttons
    - Click thread → load_conversation from LangGraph memory (Note 14)
    """
    with st.sidebar:
        st.markdown("### ✨ Aura AI")
        
        # New Chat button → triggers reset_chat() (Note 14)
        if st.button("➕ New Chat", use_container_width=True, type="primary"):
            reset_chat()
            st.rerun()

        st.divider()
        st.markdown("#### 📄 Document QA")
        uploaded_file = st.file_uploader("Upload PDF for RAG", type=["pdf"])
        if uploaded_file is not None:
            # Check if this precise file has been processed during this session
            if st.session_state.get('last_uploaded_file') != uploaded_file.name:
                with st.spinner("Processing PDF for RAG..."):
                    import tempfile
                    import os
                    from backend.tools import process_pdf
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                        tmp.write(uploaded_file.getvalue())
                        tmp_path = tmp.name
                    
                    try:
                        process_pdf(tmp_path)
                        st.session_state['last_uploaded_file'] = uploaded_file.name
                        st.success("PDF processed successfully! You can now ask questions about it.")
                    except Exception as e:
                        st.error(f"Error processing PDF: {str(e)}")
                    finally:
                        if os.path.exists(tmp_path):
                            os.unlink(tmp_path)
            else:
                st.success("PDF processed successfully! You can now ask questions about it.")

        st.divider()
        st.markdown("#### 📂 My Conversations")

        # IMPORTANT: iterate over a COPY of the list (list(...))
        # so that .remove() inside delete handler doesn't crash mid-iteration
        for thread_id in list(reversed(st.session_state['chat_threads'])):
            is_active = (thread_id == st.session_state['thread_id'])
            
            # Get a display title — first 30 chars of first message, or thread_id
            title = st.session_state.get('thread_titles', {}).get(thread_id, thread_id[:12] + "...")
            icon = "💬" if is_active else "📄"
            
            col1, col2 = st.columns([4, 1])
            
            with col1:
                if st.button(
                    f"{icon} {title}",
                    key=f"select_{thread_id}",
                    use_container_width=True,
                    type="primary" if is_active else "secondary"
                ):
                    resume_conversation(thread_id)
                    st.rerun()
            
            with col2:
                if st.button("🗑️", key=f"del_{thread_id}", help="Delete chat"):
                    _handle_delete(thread_id)
                    st.rerun()

        st.markdown("---")
        st.caption("Aura AI v2.0 • Powered by LangGraph")
