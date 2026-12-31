from typing import Dict, Callable
import requests
from dotenv import load_dotenv
from config import weatherapi_key, MAX_VALUE
from math import isfinite
from jsonschema import validate, ValidationError, SchemaError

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
        if not isinstance(operand1, (int, float)) or not isinstance(operand2, (int, float)):
            return {"error": "Operands must be integers or floating-point numbers."}
        def valid_numbers(value):
            if isinstance(value, float) and not isfinite(value):
                return False
            return abs(value)<= MAX_VALUE
        if not valid_numbers(operand1) or not valid_numbers(operand2):
            return {"error": "Operand exceeds the supported numerical range."}
        
        try:
            num1 = operand1
            num2 = operand2
        except (TypeError, ValueError, OverflowError):
            return {"error": "Invalid operands provided."}
        
        if not isfinite(num1) or not isfinite(num2):
            return {"error": "Values cannot be 'NaN' or 'infinity'."}
        try:
            if operation == "addition":
                result = num1 + num2

            elif operation == "subtraction":
                result = num1 - num2

            elif operation == "multiplication":
                result = num1 * num2

            elif operation == "division":
                try:
                    result = num1 / num2
                except ZeroDivisionError:
                    return {"error": "Any value divided by zero is undefined."}

            if not valid_numbers(result):
                return {"error": "Result exceeds the supported numerical range."}
            return {"result": result}

                
        except OverflowError:
            return {"error": "Result is too large and exceeds the supporting numerical range."}
    else:
        return {"error": f"Invalid operation {operation}!"}

# Tool 2: WeatherAPI
def weather(city):
    def error(message):
        return {"error": message}
    if city is None or not isinstance(city, str) or not city.strip():
        return error("city name is empty or invalid.")
    try:
        response = requests.api.get(
            url="https://api.weatherapi.com/v1/current.json",
            params={
                "key":weatherapi_key, 
                "q":city, 
                "aqi": "no"
                },
            timeout=20)
    except requests.exceptions.Timeout:
        return  error("Request Timeout Exception.")
    except requests.exceptions.ConnectionError:
        return error("Error occured during connection.")
    except requests.exceptions.RequestException:
        return error("Exception occured based on the request.")
    
    try:
        data = response.json()
    except requests.exceptions.JSONDecodeError:
        return error("Error loading or getting proper JSON response.")

    if not isinstance(data, dict):
        return error("Unexpected WeatherAPI response structure.")

    status = response.status_code
    if status == 401:
        return error("WeatherAPI Key provided is invalid. Check the WEATHERAPI Key.")
    if status == 403:
        return error("WeatherAPI access denied. Check your API Permission.")
    if status == 404:
        return error("WeatherAPI endpoint not found.")
    if status == 429:
        return error("WeatherAPI rate limit exceeded. Try again after some time.")
    if status >= 500:
        return error("WeatherAPI server error. Try again later.")
    if status < 200 or status >= 300:
        return error(f"WeatherAPI request failed with status {status}")

    api_error = data.get("error")
    if api_error is not None:
        if isinstance(api_error, dict):
            code = api_error.get("code")
            messages = {
                1006: "City or location not found.",
                2006: "Invalid WeatherAPI key.",
                2007: "WeatherAPI request limit exceeded.",
                2008: "WeatherAPI key has been disabled.",
                2009: "WeatherAPI access denied."
            }
            return error(messages.get(code, "WeatherAPI returned an error."))
        return error("Unexpected WeatherAPI error response.")

    location = data.get("location")
    current = data.get("current")

    if not isinstance(location, dict) or not isinstance(current, dict):
        return error("WeatherAPI response is missing location or current data.")

    condition = current.get("condition")

    if not isinstance(condition, dict):
        return error("Weather condition data is invalid.")

    city_name = location.get("name")
    country = location.get("country")
    condition_text = condition.get("text")

    if not all(
        isinstance(value, str) and value.strip()
        for value in (city_name, country, condition_text)
    ):
        return error("WeatherAPI returned invalid text fields.")

    numeric_fields = [
        "temp_c",
        "feelslike_c",
        "wind_kph",
        "humidity"
    ]

    values = {}

    for field in numeric_fields:
        value = current.get(field)
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not isfinite(value)
        ):
            return error(f"Invalid numeric value: {field}")
        values[field] = value
    if values ["wind_kph"] < 0:
        return error("Invalid wind speed received.")
    if not 0 <= values["humidity"] <= 100:
        return error("Invalid humdity value received.")
    if not -100 <= values["feelslike_c"] <= 80:
        return error("Invalid feels like temperature value received.")
    if not -100 <= values["temp_c"] <= 80:
        return error("Invalid temperature value received.")
  
    return {
        "City": city_name,
        "Country": country,  
        "Temperature (in Celsius)": values["temp_c"],
        "feels_like_c": values["feelslike_c"],
        "Wind Speed (in kph)": values["wind_kph"], 
        "Humidity": values["humidity"], 
        "Condition": condition_text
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
            "description": "Provide current weather information including temperature, feels-like temperature, wind speed, humidity and weather condition for a city.",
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

"""
Tool Arguments Validation
"""
def validate_tool_arguments(function_name, arguments):
    tool_definition = next(
        (
            item["function"]
            for item in tools
            if item["function"]["name"] == function_name
        ),
        None
    )
    if tool_definition is None:
        return {"error": "Unknown Tool."}
    schema = tool_definition["parameters"]
    try:
        validate(instance=arguments, schema=schema)
    except ValidationError as e:
        return {"error": f"Invalid Tool arguments. {e.message}"}
    except SchemaError:
        return {"error": "Tool schema configuration is invalid."}
    return None

# city_name = "chennai"
# data = weather(city_name)
# print(data)