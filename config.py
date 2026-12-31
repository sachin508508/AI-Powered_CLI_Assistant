from os import getenv
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

weatherapi_key = getenv("WEATHERAPI_KEY")
api_key = getenv("DEEPSEEK_API_KEY")
base_url = "https://api.deepseek.com"
MAX_LLM_CALL = 5
MAX_TOOL_CALL= 4
MAX_VALUE = 1e308
model = None
if api_key and api_key.strip():
    try:
        model = OpenAI(api_key=api_key,
                base_url=base_url)
    except Exception as e:
        model = None
model_name = "deepseek-flash"


def validate_APIs():

    if not api_key or not api_key.strip():
        if not weatherapi_key or not weatherapi_key.strip():
            return 0
        return 1

    if not weatherapi_key or not weatherapi_key.strip():
        return 2

    if model is None:
        return 3

    return 4


welcome_message = """
===================================================
            Welcome To ToolMate AI
===================================================
To use the chatbot, type '/start'.
To end the session, type '/exit'.
---------------------------------------------------
\n"""

started_message = """
Bot: Hi! How can I assist you today?
You can:
    1. Ask general questions.
    2. Ask realtime weather information using location.
    3. Ask to perform fundamental arithmetic operations.
    4. Print the entire conversation with '/printconv'\n"""


NOT_STARTED = "NOT_STARTED"
RUNNING = "RUNNING"