
# 🤖 AI Chatbot using LangGraph and Groq

An interactive AI chatbot built using **Streamlit, LangGraph, LangChain, and Groq**. It supports real-time streaming responses, multiple conversation threads, conversation history, and persistent storage using SQLite.

## 🚀 Features

- **AI-powered conversations:** Generate responses using Groq LLM.
- **Streaming responses:** Display AI responses token by token.
- **Multiple conversations:** Create and switch between different chat threads.
- **Conversation memory:** Maintain context within individual conversations.
- **Persistent storage:** Store conversations and checkpoints using SQLite.
- **Automatic chat titles:** Generate conversation titles from the first user message.
- **Delete conversations:** Delete individual conversations and their saved history.
- **Interactive UI:** Simple and user-friendly Streamlit interface.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | Frontend interface |
| LangChain | LLM integration |
| LangGraph | Conversation workflow and state management |
| Groq | LLM inference |
| SQLite | Persistent conversation storage |

## 🏗️ Architecture

```text
              User
               |
               v
        Streamlit Interface
               |
               v
        User Input / Thread ID
               |
               v
          LangGraph
               |
               v
          Chatbot Node
               |
               v
           Groq LLM
               |
               v
        Streaming Response
               |
               v
        Streamlit UI

               |
               v
        SQLite Checkpointer
               |
               v
       Persistent Chat History
```

## 📂 Project Structure

```text
Chatbot_Langgraph/
│
├── chatbot/
│   └── graph.py
│
├── .streamlit/
│   └── config.toml
│
├── app.py
├── requirements.txt
├── .gitignore
├── .env
└── chatbot_checkpoints.sqlite
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Chatbot_Langgraph
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root directory:

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from:

https://console.groq.com/keys

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🧠 How It Works

1. The user enters a message through the Streamlit interface.
2. Each conversation is assigned a unique thread ID.
3. LangGraph manages the chatbot workflow and conversation state.
4. The chatbot node sends the conversation messages to the Groq LLM.
5. The generated response is streamed back to the Streamlit interface.
6. LangGraph's SQLite checkpointer saves conversation state.
7. Users can revisit or delete their previous conversations.

## 🔮 Future Enhancements

- Export conversations as PDF.
- Add support for multiple LLM providers.
- Deploy the application to Streamlit Community Cloud.

## 👨‍💻 Author

Abhishek Singh
