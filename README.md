# AI Chatbot with Persistent Memory and Web Search

## Overview

This project is an AI-powered chatbot built using LangGraph, LangChain, and Google's Gemini models. The chatbot supports persistent memory across sessions and can perform real-time web searches using Tavily when current information is required.

The application stores conversation history in a JSON file, allowing the chatbot to remember previous interactions even after restarting the program.

## Features

* Persistent memory across sessions
* Real-time web search using Tavily Search
* Automatic tool calling with LangGraph
* Gemini AI integration
* Model fallback mechanism
* Memory reset functionality
* Command-line chat interface
* JSON-based conversation storage

## Technologies Used

* Python
* LangChain
* LangGraph
* Google Gemini
* Tavily Search API
* Python Dotenv
* JSON

## Project Structure

```text
AI-Chatbot/
│
├── chatbot.py
├── chat_memory.json
├── requirements.txt
├── README.md
├── .gitignore
└── .env
```

## Architecture

```text
User Input
     ↓
Persistent Memory
     ↓
LangGraph Workflow
     ↓
Tool Decision
     ↓
Tavily Search (if required)
     ↓
Gemini Model
     ↓
AI Response
     ↓
Save Memory
```

## How It Works

1. The chatbot loads previous conversations from a JSON memory file.
2. User input is added to the conversation history.
3. LangGraph processes the conversation.
4. If current information is required, Tavily Search is automatically invoked.
5. Gemini generates a response using memory and search results.
6. The updated conversation is saved back to memory.

## Installation

### Clone the Repository

```bash
git clone https://github.com/your-username/your-repository.git
cd your-repository
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

### Activate the Virtual Environment

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root and add:

```env
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key
```

## Run the Application

```bash
python chatbot.py
```

## Commands

| Command      | Description             |
| ------------ | ----------------------- |
| quit         | Exit the chatbot        |
| exit         | Exit the chatbot        |
| bye          | Exit the chatbot        |
| clear memory | Delete all saved memory |

## Sample Conversation

```text
You: My name is Aditya

Bot: Nice to meet you, Aditya. I'll remember that.

You: What is my name?

Bot: Your name is Aditya.

You: What is the latest news in AI?

Bot: [Uses Tavily Search and provides current information]
```

## Future Enhancements

* Streamlit web interface
* SQLite database memory
* Voice assistant support
* Memory summarization
* Multi-user support
* Conversation export feature

## Notes

* Conversation history is stored locally in a JSON file.
* API keys are loaded securely from environment variables.
* Real-time information is retrieved using Tavily Search.
* Gemini models are automatically switched if a model becomes unavailable.

## Author

Aditya Shinde

## License

This project is created for learning, experimentation, and portfolio purposes.
