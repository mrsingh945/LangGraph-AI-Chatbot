
import streamlit as st
import uuid

from chatbot.graph import (
    get_streaming_response,
    get_conversation_history,
    create_conversation,
    get_all_conversations,
    update_conversation_title,
    delete_conversation
)

st.set_page_config(
    page_title="AI Chatbot",
    page_icon="🤖",
    layout="centered"
)

# Load saved conversations
if "threads" not in st.session_state:
    saved_conversations = get_all_conversations()

    st.session_state.threads = [
        item["thread_id"] for item in saved_conversations
    ]

    st.session_state.chat_titles = {
        item["thread_id"]: item["title"]
        for item in saved_conversations
    }

# Initialize active conversation
if "thread_id" not in st.session_state:
    if st.session_state.threads:
        st.session_state.thread_id = st.session_state.threads[0]
    else:
        new_id = str(uuid.uuid4())
        create_conversation(new_id)

        st.session_state.thread_id = new_id
        st.session_state.threads.insert(0, new_id)
        st.session_state.chat_titles[new_id] = "New Chat"

# Load active conversation history
if "messages" not in st.session_state:
    history = get_conversation_history(
        st.session_state.thread_id
    )

    st.session_state.messages = [
        {
            "role": "user" if message.type == "human" else "assistant",
            "content": message.content
        }
        for message in history
        if message.type in ["human", "ai"]
    ]

# Sidebar
with st.sidebar:
    st.title("🤖 AI Chatbot")

    if st.button("➕ New Chat", use_container_width=True):
        new_thread_id = str(uuid.uuid4())
        create_conversation(new_thread_id)

        st.session_state.thread_id = new_thread_id
        st.session_state.threads.insert(0, new_thread_id)
        st.session_state.chat_titles[new_thread_id] = "New Chat"
        st.session_state.messages = []

        st.rerun()

    st.divider()
    st.subheader("My Conversations")

    for thread_id in st.session_state.threads:

        chat_title = st.session_state.chat_titles.get(
            thread_id, "New Chat"
        )

        col1, col2 = st.columns([5, 1])

        with col1:
            if thread_id == st.session_state.thread_id:
                button_label = f"🟢 {chat_title}"
            else:
                button_label = f"💬 {chat_title}"

            if st.button(
                button_label,
                key=f"thread_{thread_id}",
                use_container_width=True
            ):
                st.session_state.thread_id = thread_id

                history = get_conversation_history(thread_id)

                st.session_state.messages = [
                    {
                        "role": "user" if message.type == "human" else "assistant",
                        "content": message.content
                    }
                    for message in history
                    if message.type in ["human", "ai"]
                ]

                st.rerun()

        with col2:
            if st.button(
                "🗑️",
                key=f"delete_{thread_id}",
                help="Delete this conversation"
            ):
                delete_conversation(thread_id)

                st.session_state.threads.remove(thread_id)
                st.session_state.chat_titles.pop(thread_id, None)

                if st.session_state.thread_id == thread_id:
                    st.session_state.messages = []

                    if st.session_state.threads:
                        st.session_state.thread_id = st.session_state.threads[0]

                        history = get_conversation_history(
                            st.session_state.thread_id
                        )

                        st.session_state.messages = [
                            {
                                "role": "user" if message.type == "human" else "assistant",
                                "content": message.content
                            }
                            for message in history
                            if message.type in ["human", "ai"]
                        ]
                    else:
                        new_id = str(uuid.uuid4())
                        create_conversation(new_id)

                        st.session_state.thread_id = new_id
                        st.session_state.threads.insert(0, new_id)
                        st.session_state.chat_titles[new_id] = "New Chat"

                st.rerun()

# Main chat area
st.title("🤖 AI Chatbot")
st.caption("Your intelligent assistant powered by LangGraph + Groq")
st.divider()

# Display messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
user_input = st.chat_input("Ask me anything...")

if user_input:
    current_thread_id = st.session_state.thread_id

    # Generate automatic title
    if st.session_state.chat_titles.get(current_thread_id) == "New Chat":
        title = user_input.strip().replace("\n", " ")

        if len(title) > 30:
            title = title[:30] + "..."

        update_conversation_title(current_thread_id, title)
        st.session_state.chat_titles[current_thread_id] = title

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        try:
            response = st.write_stream(
                get_streaming_response(
                    user_input,
                    current_thread_id
                )
            )

            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })

            st.rerun()

        except Exception as e:
            st.error(f"Error: {e}")
