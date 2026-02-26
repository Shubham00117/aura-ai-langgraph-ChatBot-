import os
import subprocess
import sys

def main():
    """
    Launch the Aura AI application.
    
    Architecture (simplified per Notes 13-15):
    - Streamlit frontend talks DIRECTLY to LangGraph (no FastAPI layer)
    - LangGraph uses SqliteSaver for persistent memory
    - Streaming via chatbot.stream(stream_mode='messages') + st.write_stream()
    """
    env = os.environ.copy()
    env["PYTHONPATH"] = os.getcwd()
    
    print("✨ Starting Aura AI (Streamlit + LangGraph Direct)...")
    print("   📦 Using SQLite for persistent chat memory")
    print("   🔄 Streaming via chatbot.stream() + st.write_stream()")
    print()
    
    frontend_cmd = [sys.executable, "-m", "streamlit", "run", "frontend/app.py"]
    
    try:
        process = subprocess.Popen(frontend_cmd, env=env)
        process.wait()
    except KeyboardInterrupt:
        print("\nStopping Aura AI... See you next time!")
        process.terminate()
        process.wait()

if __name__ == "__main__":
    main()
