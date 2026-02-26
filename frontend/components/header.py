import streamlit as st

def render_header(title="Aura AI", subtitle="Intelligent Personal Assistant"):
    """
    Renders a clean, centered header for the application.
    """
    st.markdown(f'''
        <div class="aura-header">
            <h1 class="aura-title">✨ {title}</h1>
            <p style="color: #6B7280; font-size: 1.1rem;">{subtitle}</p>
        </div>
    ''', unsafe_allow_html=True)
