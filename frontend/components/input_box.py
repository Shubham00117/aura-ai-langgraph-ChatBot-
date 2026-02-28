import streamlit as st
import streamlit.components.v1 as components

def render_input_dock():
    """
    Renders the chat input and uses JS to flawlessly anchor the Model Selector
    to the right side of the chat input box (left of the send button).
    Returns: Tuple (user_input, selected_model)
    """

    # 1. Main Chat Input - use standard Streamlit
    user_input = st.chat_input("Message Aura...")

    # 2. Render invisible container holding our selectbox that JS will extract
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
        key="app_model_selector"
    )

    # 3. Dynamic layout script
    # Takes the selectbox, strips margins, and fixed-positions it over the chat input securely.
    js_code = """
    <script>
    const d = window.parent.document;
    function fixLayout() {
        const selectBox = d.querySelector('[data-testid="stSelectbox"]');
        const chatInputFrame = d.querySelector('[data-testid="stChatInput"] > div');
        
        if (selectBox && chatInputFrame) {
            // Apply overlay CSS natively
            selectBox.style.position = 'fixed';
            selectBox.style.zIndex = '999999';
            selectBox.style.width = '200px';
            selectBox.style.marginTop = '0px';
            selectBox.style.marginBottom = '0px';
            
            // Clean up aesthetics to match input box
            const innerWrap = selectBox.querySelector('div[data-baseweb="select"]');
            if (innerWrap) {
                innerWrap.style.background = 'transparent';
                innerWrap.style.border = 'none';
                innerWrap.style.boxShadow = 'none';
            }
            // Fix text rendering color if needed
            const selectValue = selectBox.querySelector('[data-testid="stSelectboxValue"]');
            if (selectValue) {
                selectValue.style.color = '#1f2937';
                selectValue.style.opacity = '0.8';
                selectValue.style.fontSize = '0.9rem';
            }
            
            // Re-calculate dynamically every frame
            const rect = chatInputFrame.getBoundingClientRect();
            
            // Position it inside the right side of the chat input bounds (approx ~70px reserved for File/Send arrows)
            selectBox.style.bottom = Math.max(0, (window.innerHeight - rect.bottom + 10)) + 'px';
            selectBox.style.left = Math.max(rect.left + 5, (rect.right - 270)) + 'px'; 
            
            // Push textarea padding to not overlap our dropdown text
            const textA = chatInputFrame.querySelector('textarea');
            if(textA) {
                textA.style.paddingRight = '280px'; 
            }
        }
    }
    // High frequency loop to keep the illusion perfect even when resizing window or opening sidebar!
    setInterval(fixLayout, 50); 
    // Initial call
    fixLayout();
    </script>
    """
    
    components.html(js_code, height=0)

    return user_input, selected_model
