import os  # it is a built in python library used to read env
import json  # For reading/writing JSON files
from typing import Annotated  # Add metadata to types
from dotenv import load_dotenv  # Load variables from .env file
from langchain_google_genai import ChatGoogleGenerativeAI  # Gemini model
from langchain_tavily import TavilySearch  # Web search tool
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage  # Message types
from langgraph.graph import StateGraph, END  # Graph workflow
from langgraph.graph.message import add_messages  # Append messages to state
from langgraph.prebuilt import ToolNode  # Executes tools automatically
from typing_extensions import TypedDict  # Define state structure

load_dotenv()  # Load API keys from .env

MEMORY_FILE = "chat_memory.json"  # Memory storage file

def load_memory() -> list:  # Load saved chat history
    if not os.path.exists(MEMORY_FILE):  # Check if memory file exists
        return []  # Return empty history

    try:  # Start error handling
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:  # Open memory file
            raw = json.load(f)  # Read JSON data

        messages = []  # Store converted messages

        for item in raw:  # Loop through saved messages
            role = item.get("role")  # Get sender role
            content = item.get("content", "")  # Get message text

            if role == "human":  # User message
                messages.append(HumanMessage(content=content))

            elif role == "ai":  # AI message
                messages.append(AIMessage(content=content))

        return messages  # Return chat history

    except Exception as e:  # Handle loading errors
        print(f"⚠️ Could not load memory: {e}. Starting fresh.")
        return []  # Start with empty history

def save_memory(messages: list):  # Save chat history
    serializable = []  # JSON-friendly list

    for msg in messages:  # Loop through messages

        if isinstance(msg, HumanMessage):  # User message
            serializable.append({
                "role": "human",
                "content": msg.content if isinstance(msg.content, str) else str(msg.content)
            })

        elif isinstance(msg, AIMessage):  # AI message
            content = msg.content  # Get AI text

            if isinstance(content, list):  # Gemini may return list format
                content = " ".join([
                    part.get("text", "") if isinstance(part, dict) else str(part)
                    for part in content
                ]).strip()

            if content:  # Save only non-empty replies
                serializable.append({
                    "role": "ai",
                    "content": content
                })

    with open(MEMORY_FILE, "w", encoding="utf-8") as f:  # Open file for writing
        json.dump(serializable, f, ensure_ascii=False, indent=2)  # Save JSON

def clear_memory():  # Delete memory file
    if os.path.exists(MEMORY_FILE):  # Check file exists
        os.remove(MEMORY_FILE)  # Delete file
    print("🧹 Memory cleared!\n")  # Confirmation message

class State(TypedDict):  # Graph state definition
    messages: Annotated[list, add_messages]  # Conversation history

search_tool = TavilySearch(max_results=3)  # Create web search tool
tools = [search_tool]  # Store tools in list

models_to_try = [  # Gemini fallback models
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-flash-latest",
]

llm = None  # No model selected yet

for model_name in models_to_try:  # Try models one by one
    try:
        test_llm = ChatGoogleGenerativeAI(
            model=model_name,  # Current model
            temperature=0,  # Deterministic output
            google_api_key=os.getenv("GOOGLE_API_KEY"),  # API key
        )

        test_llm.invoke(
            [HumanMessage(content="hi")]
        )

        llm = test_llm  # Save working model

        print(f"✅ Using model: {model_name}")  # Show selected model

        break  # Stop checking more models

    except Exception as e:  # If model fails
        print(f"❌ {model_name} failed: {str(e)[:60]}")
        continue  # Try next model

if llm is None:  # No model worked
    print("❌ All models failed. Check your API key or wait until tomorrow.")
    exit()  # Stop program

llm_with_tools = llm.bind_tools(tools)  # Attach tools to Gemini

def chatbot_node(state: State):  # Main chatbot node

    system_msg = SystemMessage(content=(
        "You are a helpful AI assistant with persistent memory. "
        "Use previous conversations to remember user information. "
        "For current events, latest news, weather, stock prices, sports scores, or time-sensitive information always use the search tool. "
        "Answer clearly and concisely."
    ))  # Instructions for Gemini

    all_messages = [system_msg] + state["messages"]  # Combine prompt + history

    response = llm_with_tools.invoke(all_messages)  # Send to Gemini

    return {"messages": [response]}  # Return AI response

tool_node = ToolNode(tools)  # Tool execution node

def should_use_tool(state: State):  # Decide next step

    last_message = state["messages"][-1]  # Latest message

    if hasattr(last_message, "tool_calls") and len(last_message.tool_calls) > 0:
        return "use_tool"  # Tool requested

    return END  # End workflow

graph_builder = StateGraph(State)  # Create graph

graph_builder.add_node("chatbot", chatbot_node)  # Add chatbot node
graph_builder.add_node("tools", tool_node)  # Add tool node

graph_builder.set_entry_point("chatbot")  # Start from chatbot

graph_builder.add_conditional_edges(
    "chatbot",  # From chatbot
    should_use_tool,  # Decision function
    {"use_tool": "tools", END: END}  # Routing logic
)

graph_builder.add_edge("tools", "chatbot")  # Return to chatbot after tool

app = graph_builder.compile()  # Build executable graph

# ============================================================
# CHAT LOOP — memory persists across restarts via JSON file
# ============================================================
print("\n🤖 Chatbot ready! Type 'quit' to exit, 'clear memory' to forget everything.\n")  # Startup message

full_message_history = load_memory()  # Load saved chat history

if full_message_history:  # Check if previous memory exists
    print(f"💾 Loaded {len(full_message_history)} messages from previous session.\n")
else:
    print("🆕 Starting a fresh conversation.\n")  # Fresh start

while True:  # Infinite chat loop

    user_input = input("You: ").strip()  # Get user input and remove spaces

    if user_input.lower() in ["quit", "exit", "bye"]:  # Exit commands
        print("Bot: Goodbye! Your memory has been saved. See you next time!")
        MAX_MESSAGES = 50
        if len(full_message_history) > MAX_MESSAGES:
            full_message_history = full_message_history[-MAX_MESSAGES:]
        save_memory(full_message_history)  # Save memory before exiting
        break  # Stop loop

    if user_input.lower() == "clear memory":  # Clear memory command
        clear_memory()  # Delete memory file
        full_message_history = []  # Reset current memory
        continue  # Start next loop iteration

    if not user_input:  # Empty input check
        continue  # Ignore blank messages

    full_message_history.append(
        HumanMessage(content=user_input)
    )  # Add user message to history

    try:  # Main chatbot execution

        result = app.invoke(
            {"messages": full_message_history}
        )  # Run LangGraph workflow

        full_message_history = result["messages"]  # Update memory with new messages

        bot_reply = result["messages"][-1].content  # Get latest AI response

        if isinstance(bot_reply, list):  # Gemini may return list format
            bot_reply = " ".join([
                part.get("text", "") if isinstance(part, dict)
                else str(part)
                for part in bot_reply
            ])

        if not bot_reply or bot_reply.strip() == "":  # Empty response check
            bot_reply = "Sorry, I could not get a response. Please try again."

        print(f"Bot: {bot_reply}\n")  # Display AI response

        save_memory(full_message_history)  # Save memory after every reply

    except Exception as e:  # Handle errors

        error_msg = str(e)  # Convert error to string

        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            # API rate limit reached

            print("⚠️ Rate limit hit. Switching model...\n")

            for model_name in models_to_try:  # Try fallback models

                try:
                    new_llm = ChatGoogleGenerativeAI(
                        model=model_name,
                        temperature=0,
                        google_api_key=os.getenv("GOOGLE_API_KEY"),
                    )  # Create new model

                    new_llm.invoke("hi")  # Test model

                    llm_with_tools = new_llm.bind_tools(tools)
                    # Attach tools to new model

                    print(f"✅ Switched to: {model_name}\n")

                    break  # Stop after successful switch

                except Exception:
                    continue  # Try next model

        else:  # Other errors

            full_message_history.pop()  # Remove last user message

            print(
                f"⚠️ Something went wrong: {error_msg[:120]}\n"
            )  # Show error