
import os
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from pathlib import Path
from typing import TypedDict, Annotated
from langchain_core.messages import AIMessageChunk
from dotenv import load_dotenv

from langchain_core.messages import (
    BaseMessage,
    HumanMessage
)

from langchain_groq import ChatGroq

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver


# Load environment variables
load_dotenv()

# Initialize Groq LLM
model = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)


# 1. Define chatbot state
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# 2. Define chatbot node
def chatbot(state: ChatState):
    response = model.invoke(state["messages"])

    return {
        "messages": [response]
    }


# 3. Build LangGraph
graph_builder = StateGraph(ChatState)

graph_builder.add_node("chatbot", chatbot)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)


# 4. Add memory using checkpointer
# --------------------------------
# SQLite Persistent Checkpointer
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "chatbot_checkpoints.sqlite"

sqlite_connection = sqlite3.connect(
    str(DB_PATH),
    check_same_thread=False
)
# --------------------------------
# Conversation Metadata Table
# --------------------------------

with sqlite_connection:
    sqlite_connection.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            thread_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
checkpointer = SqliteSaver(sqlite_connection)

graph = graph_builder.compile(
    checkpointer=checkpointer
)


# 5. Function to interact with chatbot
def get_response(user_input: str, thread_id: str):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    response = graph.invoke(
        {
            "messages": [
                HumanMessage(content=user_input)
            ]
        },
        config=config
    )

    return response["messages"][-1].content 


# Streaming response function
def get_streaming_response(user_input: str, thread_id: str):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    # Stream graph execution
    for message_chunk, metadata in graph.stream(
        {
            "messages": [
                HumanMessage(content=user_input)
            ]
        },
        config=config,
        stream_mode="messages"
    ):

        # Process only chatbot node's AI response
        if (
            metadata.get("langgraph_node") == "chatbot"
            and isinstance(message_chunk, AIMessageChunk)
        ):

            content = message_chunk.content

            if isinstance(content, str):
                yield content

            elif isinstance(content, list):
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "text":
                        yield block.get("text", "")

def get_conversation_history(thread_id: str):
    """
    Retrieve conversation messages for a specific thread.
    """
    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    state = graph.get_state(config)

    if not state.values:
        return []

    return state.values.get("messages", [])
# --------------------------------
# Conversation Management
# --------------------------------

def create_conversation(thread_id: str, title: str = "New Chat"):
    with sqlite_connection:
        sqlite_connection.execute(
            """
            INSERT OR IGNORE INTO conversations (thread_id, title)
            VALUES (?, ?)
            """,
            (thread_id, title)
        )


def get_all_conversations():
    cursor = sqlite_connection.execute(
        """
        SELECT thread_id, title
        FROM conversations
        ORDER BY created_at DESC
        """
    )

    return [
        {"thread_id": row[0], "title": row[1]}
        for row in cursor.fetchall()
    ]


def update_conversation_title(thread_id: str, title: str):
    with sqlite_connection:
        sqlite_connection.execute(
            """
            UPDATE conversations
            SET title = ?
            WHERE thread_id = ?
            """,
            (title, thread_id)
        ) 
def delete_conversation(thread_id: str):
    """
    Delete conversation metadata and its LangGraph checkpoints.
    """

    # Delete LangGraph checkpoint history
    checkpointer.delete_thread(thread_id)

    # Delete conversation metadata
    with sqlite_connection:
        sqlite_connection.execute(
            """
            DELETE FROM conversations
            WHERE thread_id = ?
            """,
            (thread_id,)
        )