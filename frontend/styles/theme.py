import streamlit as st
import os

def get_theme_config():
    """
    Returns a unified theme configuration.
    Centralized source of truth for all UI colors and constants.
    """
    return {
        "colors": {
            "primary": "#4F46E5",  # Indigo
            "accent": "#8B5CF6",   # Purple
            "bg_light": "#F9FAFB",
            "bg_dark": "#111827",
            "text_light": "#1F2937",
            "text_dark": "#F3F4F6",
            "border": "rgba(229, 231, 235, 0.5)",
            "shadow": "0 4px 6px -1px rgba(0, 0, 0, 0.05)"
        },
        "spacing": "8px",
        "radius": "16px"
    }

def inject_global_styles():
    """
    Reads and injects the global.css file into the Streamlit app.
    """
    css_path = os.path.join(os.path.dirname(__file__), "global.css")
    if os.path.exists(css_path):
        with open(css_path, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        st.warning("Global CSS file not found.")
