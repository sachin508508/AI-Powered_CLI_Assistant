from typing import Dict, Callable
import requests
from dotenv import load_dotenv
from config import weatherapi_key
from math import isfinite

load_dotenv()


"""
Available tools
"""
# Tool 1: Calculator
def calculator(operation: str, operand1: int | float, operand2: int | float):
    available_operations = ["addition", "subtraction", "multiplication", "division"]
    if operation in available_operations:
        if operand1 is None or operand2 is None:
            return{"error": "Values (arguments) is not provided."}
        if isinstance(operand1, bool) or isinstance(operand2, bool):
            return {"error": "Values cannot be a boolean value."}
        try:
            num1 = float(operand1)
            num2 = float(operand2)
        except (TypeError, ValueError, OverflowError):
            return {"error": "Invalid operands provided."}
        
        if not isfinite(num1) or not isfinite(num2):
            return {"error": "Values cannot be 'NaN' or 'infinity'."}
        try:
            if operation == "addition":
                return {"result": num1 + num2}

            elif operation == "subtraction":
                return {"result": num1 - num2}

            elif operation == "multiplication":
                return {"result": num1 * num2}

            elif operation == "division":
                try:
                    return {"result": num1 / num2}
                except ZeroDivisionError:
                    return {"error": "Any value divided by zero is undefined."}
        except OverflowError:
            return {"error": "Result is too large and exceeds the supporting numerical range."}
    else:
        return {"error": f"Invalid operation {operation}!"}

# Tool 2: WeatherAPI
def weather(city):
    if city is None or not isinstance(city, str) or not city.strip():
        return {"error": "city name is empty or invalid."}
    try:
        response = requests.api.get(
            url="https://api.weatherapi.com/v1/current.json",
            params={"key":weatherapi_key, "q":city, "aqi": "no"},
            timeout=20)
    except requests.exceptions.Timeout:
        return {
            "error": "Request Timeout Exception."
        }
    except requests.exceptions.ConnectionError:
        return {
            "error": "Error occured during connection."
        }
    except requests.exceptions.RequestException:
        return {
            "error": "Exception occured based on the request."
        }
    except (requests.exceptions.JSONDecodeError, requests.exceptions.InvalidJSONError):
        return {
            "error": "Error loading or getting proper JSON response."
        }
    if not response.ok:
        try:
            data = response.json()
        except requests.exceptions.JSONDecodeError:
            return {"error": "Error loading or getting proper JSON response."}
        error_data = data.get("error") if isinstance(data, dict) else None
        message = error_data.get("message") if isinstance(error_data, dict) else None

        return {"error" : message or "Weather API request failed."}
    else:
        try:
            data = response.json()
        except requests.exceptions.JSONDecodeError:
            return {"error": "Error loading or getting proper JSON response."}
        if (
            isinstance(data, dict) 
            and isinstance(data.get("location"), dict) 
            and isinstance(data.get("current"), dict)
            and isinstance(data.get('current', {}).get('condition'), dict)
            and all(key in data["location"] for key in ("name", "country"))
            and all(key in data["current"] for key in ("temp_c", "wind_kph", "humidity"))
            and "text" in data["current"]["condition"]
            ):
            return {
                "City":data["location"]["name"], 
                "Country": data["location"]["country"], 
                "Temperature (in Celsius)": data["current"]["temp_c"],
                "Wind Speed (in kph)": data["current"]["wind_kph"], 
                "Humidity": data["current"]["humidity"], 
                "Condition": data["current"]["condition"]["text"]
                }
        else:
            return {
                "error": "Received json is invalid and cannot be processed."
            }
    
"""
Tool Definitions
"""
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Perform primary arithmetic operations with 2 values",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": ["addition", "subtraction", "multiplication", "division"],
                        "description": "Arithmetic operation name"
                    },
                    "operand1": {
                        "type": "number",
                        "description": "First operand or value"
                    },
                    "operand2": {
                        "type": "number",
                        "description": "Second operand or value"
                    },
                },
                "required": ["operation", "operand1", "operand2"],
                "additionalProperties": False
            },
        }
              
    },
    {
        "type": "function",
        "function": {
            "name": "weather",
            "description": "Provide weather information based on location",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Location/City name"
                    }
                },
                "required": ["city"],
                "additionalProperties": False
            }
        }
    }
]

"""
Tool Registry
"""
tool_register: Dict[str, Callable] = {
    "calculator": calculator,
    "weather": weather
}

# city_name = "chennai"
# data = weather(city_name)
# print(data)