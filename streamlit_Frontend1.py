# streamlit_app.py
import streamlit as st
from langgraph_database_backend1 import chatbot, retrieve_all_threads
from langchain_core.messages import HumanMessage
import uuid

# **************************************** utility functions *************************
def generate_thread_id():
    return str(uuid.uuid4())

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []
    st.session_state['conversation_titles'][thread_id] = "New Chat"

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('messages', [])

# **************************************** Session Setup ******************************
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()

if 'conversation_titles' not in st.session_state:
    st.session_state['conversation_titles'] = {}

add_thread(st.session_state['thread_id'])

# **************************************** Sidebar UI *********************************
with st.sidebar:
    # ✅ Logo and sidebar header
    st.markdown("### 🤖 MyBot")

    if st.button('➕ New Chat'):
        reset_chat()

    # ✅ Sidebar toggle button
    show_sidebar = st.session_state.get("show_sidebar", True)
    toggle = st.button("👁 Hide Sidebar" if show_sidebar else "👁 Show Sidebar")
    if toggle:
        st.session_state["show_sidebar"] = not show_sidebar
        st.rerun()

    if show_sidebar:
        st.subheader('My Conversations')

        for thread_id in st.session_state['chat_threads'][::-1]:
            # ✅ Show first 5 words of first user question
            title = st.session_state['conversation_titles'].get(thread_id, str(thread_id)[:8])
            if st.button(title, key=thread_id):
                st.session_state['thread_id'] = thread_id
                messages = load_conversation(thread_id)

                temp_messages = []
                for msg in messages:
                    role = 'user' if isinstance(msg, HumanMessage) else 'assistant'
                    temp_messages.append({'role': role, 'content': msg.content})

                st.session_state['message_history'] = temp_messages

                # ✅ Save conversation preview
                if len(temp_messages) > 0:
                    first_user_msg = next((m['content'] for m in temp_messages if m['role'] == 'user'), "")
                    if first_user_msg:
                        st.session_state['conversation_titles'][thread_id] = " ".join(first_user_msg.split()[:5])

# **************************************** Main UI ************************************
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input('Type here')

if user_input:
    # Add user input
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    CONFIG = {
        "configurable": {"thread_id": st.session_state["thread_id"]},
        "metadata": {"thread_id": st.session_state["thread_id"]},
        "run_name": "chat_turn",
    }

    with st.chat_message('assistant'):
        ai_message = st.write_stream(
            chunk.content for chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode='messages'
            )
        )

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})

    # ✅ Update preview title (first 5 words of first question)
    if st.session_state['thread_id'] not in st.session_state['conversation_titles']:
        st.session_state['conversation_titles'][st.session_state['thread_id']] = " ".join(user_input.split()[:5])
