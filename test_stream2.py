import asyncio
from langchain_core.messages import HumanMessage
from backend.graph import chatbot, stream_chatbot

def run_test():
    CONFIG = {"configurable": {"thread_id": "test1234", "model": "llama-3.1-8b-instant"}}
    for chunk in stream_chatbot({'messages': [HumanMessage(content="Hello")]}, config=CONFIG):
        print("CHUNK:", repr(chunk))

if __name__ == "__main__":
    run_test()
