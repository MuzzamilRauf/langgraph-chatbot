# backend.py
from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langchain_openai import ChatOpenAI
from langgraph.graph.message import add_messages

# ✅ Import Postgres checkpointer
from postgres_setup import checkpointer


# ==========================
# 1. Define Chat State
# ==========================
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# ==========================
# 2. Define Node Function
# ==========================
llm = ChatOpenAI()

def chat_node(state: ChatState):
    messages = state['messages']
    response = llm.invoke(messages)
    return {"messages": [response]}


# ==========================
# 3. Define Graph
# ==========================
graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

# ✅ Compile with Postgres checkpointer
chatbot = graph.compile(checkpointer=checkpointer)


# ==========================
# 4. Helper Functions
# ==========================
def retrieve_all_threads():
    """Return all stored conversation thread IDs from Postgres."""
    all_threads = set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
    return list(all_threads)
