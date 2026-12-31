from models import get_response
from conversation import conversation
from config import validate_APIs, welcome_message, started_message, NOT_STARTED, RUNNING
import sys


state = NOT_STARTED



print(welcome_message)
# Current Running Session

conversation_length = 0
session = list(conversation)
while True:
    user_input = input("You: ").strip()
    command = user_input.lower()
    if state == NOT_STARTED:
        if not command:
            print("Bot: Input cannot be empty. Type '/start' or 'stop'.\n")
        elif command == "/start":
            api_validation = validate_APIs()
            if api_validation != 4:
                error_messages = {
                    0: "Both LLM's api key and Weatherapi's api key are missing or empty. Provide the necessary keys and then, rerun.\n",
                    1: "LLM's api key is missing or empty. Provide the key and then, rerun.\n",
                    2: "Weatherapi's api key is missing or empty. Provide the key and then, rerun.\n",
                    3: "LLM client initialization failed. Check your configuration and try again.\n"
                }
                print(f"Bot: {error_messages.get(api_validation, "API configuration error.\n")}")
                sys.exit(1)
            state = RUNNING
            print(started_message)
        elif command == "/exit":
            print("Bot: Application Closed. Thank You!\n")
            break
        elif command == "/help":
            print("Bot: Available commands:\n"
                  "/start   - Start a new chat session.\n"
                  "/exit    - Close the application.\n"
                  "/help    - Display available commands.")
        elif command == "/rules":
            print("Bot: Application Rules:\n"
    "1. Type '/start' to begin a chat session.\n"
    "2. Configure the required API keys before starting.\n"
    "3. Use '/help' to view available commands.\n"
    "4. Use '/exit' to close the application.\n"
            )
        else:
            print("Bot: Invalid command. Available commands: '/start', '/exit' and '/help'.\n")


    elif state == RUNNING:
        if not command:
            print("Bot: Prompt cannot be empty. Provide a valid query.\n")
        elif command == "/start":
            print("Bot: Session is already started. Provide the query or end the session with '/exit'\n")
        elif command == "/exit":
            print("Bot: Session Closed. Thank You!")
            break
        elif command == "/restart":
            conversation_length =0
            session = list(conversation)
            print("Bot: New session created successfully!\n")
        elif command == "/printconv":
            print(session)
        elif command == "/help":
            print("Bot: Application Rules:\n"
                  "/restart   - Reset the current session and start a new conversation.\n"
                  "/exit      - Close the application.\n"
                  "/help      - Display available commands.\n"
                  "/printconv - Display the current conversation history.\n")
        elif command == "/rules":
            print("Bot: Session Rules:\n"
     "1. Enter your queries as normal text.\n"
    "2. The assistant can use available tools (Calculator and Weather).\n"
    "3. Maximum 7 user requests per session.\n"
    "4. Maximum 5 LLM calls per request.\n"
    "5. Maximum 4 tool executions per request.\n"
    "6. Use '/restart' to reset the conversation and limits.\n"
    "7. Use '/printconv' to view conversation history.\n"
    "8. Use '/exit' to close the application.\n")
        elif command.startswith("/"):
            print("Bot: Invalid command. Available commands: '/exit', '/restart', '/printconv' and '/help'.\n")
        else:
            if conversation_length == 6:
                    session.append({"role": "system", "content": "User will reach maximum user message request after one more request, so give a concise note below the response. make a final response at the request."})
            if conversation_length >= 7:
                print("Bot: Conversation limit for this session is exceeded. Create new session using '/restart'.\n")
                continue
            session.append({"role": "user", "content": user_input})
            response = get_response(session)
            print(f"Bot: {response}")
            conversation_length += 1
