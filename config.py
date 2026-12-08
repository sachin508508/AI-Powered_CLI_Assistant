from os import getenv
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

weatherapi_key = getenv("WEATHERAPI_KEY")
api_key = getenv("DEEPSEEK_API_KEY")
base_url = "https://api.deepseek.com"

try:
    model = OpenAI(api_key=api_key,
               base_url=base_url)
except Exception as e:
    print(f"API Initialization exception {e}")
    model = None
model_name = "deepseek-flash"

def validate_APIs():
    if api_key is None or not api_key.strip():
        if weatherapi_key is None or not weatherapi_key.strip():
            return 0
        else:
            return 1
    else:
        if weatherapi_key is None or not weatherapi_key.strip():
            return 2
        else: 
            return 3