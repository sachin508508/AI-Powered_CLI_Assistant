from models import get_response
from conversation import conversation
from config import validate_APIs
import sys

welcome_message = """===================================================
\t\tWelcome To ToolMate AI
===================================================
To use the chatbot, type '/start'.
To end the session, type '/exit'.
---------------------------------------------------
\n"""

start_message = """Bot: Hi! How can I assist you today?
    You can:
        1. Ask general questions.
        2. Ask realtime weather information using location.
        3. Ask to perform fundamental arithmetic operations.
        4. Print the entire conversation with '/printconv'\n"""

print(welcome_message)

# starter query validator function
start_query = "/start"
exit_query = "/exit"
print_conv_query = "/printconv"
restart_query = "/restart"
partial_start_query = ["start", "START",  "Start", "Start()", "start()", "START()"]
partial_exit_query = ["exit", "EXIT", "Exit", "Exit()", "EXIT()", "exit()"]
partial_print_query = ["printcv", "print", "Print", "printconv", "Printconv", "printConv", "Printcon", "PRINTCONV", "printconv()"]
partial_initial_query = partial_start_query+partial_exit_query
partial_session_query = partial_initial_query+partial_print_query

def starter_validate(query):
    if not query.strip():
        return 2
    query = query.strip().lower()

    if query.startswith("/"):
        if query == start_query:
            return 0

        elif query == exit_query:
            return -1
        
        elif query == print_conv_query:
            return -2

        elif query == restart_query: 
            return -4
        
        else: 
            return -3

    elif query in partial_initial_query:
        return 1

    elif query in partial_session_query:
        return 1

    else:
        return 3

# Turning the session on
user_input = input("You: ")
starter_code = starter_validate(user_input)
while True:
    if starter_code == 0:
        api_validation = validate_APIs()
        if api_validation < 3:
            if api_validation == 0: 
                print("Bot: Both LLM's api key and Weatherapi's api key are missing or empty. Provide the necessary keys and then, rerun.")
                sys.exit(1)
            elif api_validation == 1:
                print("Bot: LLM's api key is missing or empty. Provide the key and then, rerun.")
                sys.exit(1)
            else:
                print("Bot: Weatherapi's api key is missing or empty. Provide the key and then, rerun.")
                sys.exit(1)
        else:
            print(start_message)
            user_input = input("You: ")
            break
            
    elif starter_code == 1:
        print("Bot: Enter the exact commands to start/end the session. '/start' or '/exit'\n")
    elif starter_code == 2:
        print("Bot: Query is empty or contains only spaces. Provide a proper query!\n")
    elif starter_code == 3:
        print("Bot: Incorrect command. First, start the chatbot by typing '/start'\n")
    elif starter_code == -1:
        break
    elif starter_code == -2:
        print("Bot: Command cannot be used before session started.\n")
    elif starter_code == -3:
        print("Bot: Invalid Command. Use either '/start' or '/exit'\n")
    else: 
        print("Bot: Some interal errors. Please try again after refreshing.\n")
    user_input = input("You: ")
    starter_code = starter_validate(user_input)

# Current Running Session

conversation_length = 0
session = list(conversation)
while True:
    runner_code = starter_validate(user_input)
    if runner_code == 0:
        print("Bot: Session is already started. Provide the query or end the session with '/exit'\n")

    elif runner_code == -1:
        print("Bot: Session Closed. Thank You!\n")
        break

    elif runner_code == -2:
        print(session)

    elif runner_code == -4:
        conversation_length =0
        session = list(conversation)
        print("Bot: New session created successfully!\n")

    elif runner_code == -3:
        print("Bot: Invalid Command. Use either '/start' or '/exit'\n")
    
    elif runner_code == 1:
        print("Bot: Enter the exact commands to start/end the session. '/start', '/exit' or '/printconv'\n")
        
    elif runner_code == 2:
        print("Bot: Prompt is empty or contains only spaces. Provide a new prompt properly!\n")

    elif runner_code == 3:
        if conversation_length == 6:
            session.append({"role": "system", "content": "User will reach maximum user message request after one more request, so give a concise note below the response. make a final response at the request."})
        elif conversation_length >= 7:
            print("Bot: Conversation limit for this session is exceeded. Create new session using '/restart'.\n")

            user_input = input("You: ")
            continue
        session.append({"role": "user", "content": user_input})
        response = get_response(session)
        session.append({"role": "assistant", "content": response})
        print(f"Bot: {response}")
        conversation_length += 1
        
    else:
        print("Bot: Some interal errors. Please try again after refreshing.\n")
    user_input = input("You: ")

