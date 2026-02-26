import streamlit as st

def render_input_dock():
    """
    Renders the bottom-pinned model selector and chat input.
    Returns: Tuple (user_input, selected_model)
    """
    # 1. Model Selector Pinned to Bottom
    st.markdown('<div class="model-selector-container">', unsafe_allow_html=True)
    _, right_col = st.columns([3, 1])
    with right_col:
        selected_model = st.selectbox(
            "Model",
            [
                "llama-3.1-8b-instant", 
                "llama-3.3-70b-versatile", 
                "qwen/qwen3-32b", 
                "openai/gpt-oss-120b", 
                "moonshotai/kimi-k2-instruct"
            ],
            index=0,
            label_visibility="collapsed",
            key="model_selector"
        )
    st.markdown('</div>', unsafe_allow_html=True)

    # 2. Main Chat Input
    user_input = st.chat_input("Message Aura...")
    
    return user_input, selected_model
