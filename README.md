# ToolMate AI – AI-Powered CLI Assistant

A Python-based AI assistant that uses DeepSeek and OpenAI-compatible function calling to answer general queries and interact with external tools directly from the command line.

## Overview

**ToolMate AI** is a command-line AI assistant powered by DeepSeek. It can answer general user queries and perform external operations using function calling.

The application integrates two tools:

- **Calculator:** Performs fundamental arithmetic operations, including addition, subtraction, multiplication, and division.
- **Weather:** Retrieves real-time weather information for a specified city using WeatherAPI.

Beyond basic AI interaction, ToolMate AI implements modular architecture, structured tool validation, conversation management, session controls, execution limits, and error handling.

## Features

- **AI-powered conversations:** Answers general queries using DeepSeek.
- **Function calling:** Automatically determines when external tools are required.
- **Calculator:** Performs fundamental arithmetic operations with numerical validation.
- **Real-time weather:** Retrieves current weather information for cities using WeatherAPI.
- **Conversation management:** Maintains conversation history across interactions.
- **Session management:** Supports controlled conversation sessions with restart functionality.
- **Execution safeguards:** Enforces LLM request, tool execution, and session message limits.
- **Input validation:** Validates user inputs and tool arguments.
- **Error handling:** Handles API failures, invalid inputs, and unexpected errors.
- **Logging:** Uses Python's logging module for application error tracking.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12.10 |
| LLM Provider | DeepSeek |
| Model | `deepseek-flash` |
| LLM Integration | OpenAI Python SDK |
| API Compatibility | OpenAI-compatible API |
| Weather Provider | WeatherAPI |
| HTTP Requests | Requests |
| Tool Argument Validation | JSON Schema |
| Environment Management | python-dotenv |
| Logging | Python logging |
| Conversation Management | Python lists and dictionaries |

## Architecture

ToolMate AI follows a modular architecture that separates CLI interaction, LLM communication, tool execution, and conversation management.

### System Architecture

```mermaid
flowchart TD
    A["User"] --> B["CLI Application"]

    B --> C["Command & Session Management"]
    C --> D["Conversation History"]

    D --> E["LLM Interaction Layer"]
    E --> F["DeepSeek API"]

    F --> G{"Tool Required?"}

    G -->|No| H["Generate Final Response"]

    G -->|Yes| I["Function Call"]

    I --> J["Tool Validation"]
    J --> K["Tool Registry"]

    K --> L["Calculator"]
    K --> M["Weather"]

    L --> N["Tool Results"]
    M --> N

    N --> D
    H --> O["Display Response"]
    O --> B
```

### Core Components

| Component | Responsibility |
|---|---|
| CLI Application | Handles user interaction and application commands. |
| Session Management | Controls application states and session limits. |
| Conversation Management | Maintains and manages conversation history. |
| LLM Interaction | Communicates with DeepSeek and processes model responses. |
| Tool Validation | Validates function names and JSON arguments. |
| Tool Registry | Maps registered tool names to their corresponding Python functions. |
| Calculator | Executes arithmetic operations. |
| Weather | Retrieves and validates current weather information. |

### Function Calling Workflow

1. The user submits a query through the CLI.
2. The application sends the conversation history and available tool definitions to DeepSeek.
3. The LLM determines whether a tool is required.
4. If necessary, the LLM generates a function call with structured JSON arguments.
5. The application validates the function name and arguments.
6. The corresponding registered Python function executes.
7. The tool result is appended to the conversation history.
8. The LLM processes the tool result and generates a user-facing response.

If no tool is required, the LLM directly generates a response.

## Project Structure

```text
AI-Powered_CLI_Assistant/
│
├── main.py
├── models.py
├── tools.py
├── conversation.py
├── config.py
│
├── requirements.txt
├── .env.example
├── .gitignore
│
└── README.md
```

### File Responsibilities

| File | Responsibility |
|---|---|
| `main.py` | Application entry point and CLI interaction. |
| `models.py` | LLM communication and function-calling workflow. |
| `tools.py` | Calculator and weather tool implementations, validation, and execution. |
| `conversation.py` | Conversation history management. |
| `config.py` | Configuration, API validation, application settings, and system instructions. |
| `requirements.txt` | Python package dependencies. |
| `.env.example` | Example environment variable configuration. |
| `.gitignore` | Files and directories excluded from Git tracking. |

## Prerequisites

Before running ToolMate AI, ensure you have:

- Python 3.12.10 or a compatible Python 3.12 installation.
- A DeepSeek API key.
- A WeatherAPI API key.
- Git installed on your system.

### API Key Configuration

**1. DeepSeek API Key**

- Visit [DeepSeek Platform](https://platform.deepseek.com/).
- Create an account.
- Generate an API key.

**2. WeatherAPI Key**

- Visit [WeatherAPI](https://www.weatherapi.com/).
- Create an account.
- Generate an API key.

Both API keys are required to use the application's full functionality.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/sachin508508/AI-Powered_CLI_Assistant.git

cd AI-Powered_CLI_Assistant
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment.

**macOS / Linux:**

```bash
source venv/bin/activate
```

**Windows:**

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add your API keys:

```env
DEEPSEEK_API_KEY=your_deepseek_api_key
WEATHERAPI_KEY=your_weatherapi_api_key
```

Replace the placeholder values with your actual API keys.

**Important:** Never commit your `.env` file or expose your API keys publicly.

### 5. Run the Application

```bash
python main.py
```

## Usage

After launching the application, the welcome screen appears.

Start a conversation using:

```text
/start
```

Once the session starts, you can interact with the assistant by entering natural language queries.

### Available CLI Commands

The application uses two states: `NOT_STARTED` and `RUNNING`. Commands are available depending on the current state.

**NOT_STARTED State**

| Command | Description |
|---|---|
| `/start` | Starts a new conversation. |
| `/exit` | Closes the application. |
| `/help` | Displays available commands. |
| `/rules` | Displays application rules. |

**RUNNING State**

| Command | Description |
|---|---|
| `/restart` | Resets conversation history and session counters. |
| `/exit` | Closes the application. |
| `/help` | Displays available commands. |
| `/rules` | Displays session rules. |
| `/printconv` | Displays the conversation history, excluding system and tool messages. |

Commands unavailable in the current state are not supported.

## Tool Capabilities

### 1. Calculator

The calculator performs four fundamental arithmetic operations.

| Operation | Description |
|---|---|
| Addition | Adds two numerical values. |
| Subtraction | Subtracts one value from another. |
| Multiplication | Multiplies two values. |
| Division | Divides one value by another. |

**Validation and safeguards:**

- Validates numerical operands.
- Rejects Boolean values.
- Rejects NaN and infinity.
- Enforces numerical boundaries.
- Handles division by zero.
- Handles overflow and excessively large results.

### 2. Weather

The weather tool uses WeatherAPI to retrieve current weather information for a specified city.

**Information retrieved:**

| Parameter | Description |
|---|---|
| City | City name. |
| Country | Country name. |
| Temperature | Current temperature in °C. |
| Feels Like | Feels-like temperature in °C. |
| Wind Speed | Wind speed in km/h. |
| Humidity | Relative humidity in percentage. |
| Condition | Current weather condition. |

**Validation and safeguards:**

- Validates city input.
- Handles timeout and connection errors.
- Handles invalid API keys and access restrictions.
- Handles API rate limits and server errors.
- Validates API response structure and data types.
- Checks reasonable temperature, humidity, and wind-speed values.

## Usage Examples

The following examples demonstrate actual application interactions.

### Example 1: Starting a Conversation

```text
You: /start

Bot: Hi! How can I assist you today?

You can:
    1. Ask general questions.
    2. Ask realtime weather information using location.
    3. Ask to perform fundamental arithmetic operations.
    4. Print the entire conversation with '/printconv'
```

### Example 2: General Conversation

```text
You: What can you do?

Bot: I can help with two things:

1. Calculator – Perform addition, subtraction,
   multiplication, and division using two values.

2. Weather – Provide current weather info
   (temperature, feels-like, wind speed, humidity,
   and conditions) for a city.

What would you like to do?
```

### Example 3: Calculator Tool

```text
You: Calculate 132 multiplied by 12.

Bot: 132 × 12 = 1584
```

### Example 4: Weather Tool

```text
You: What is the current weather in Chennai, Tamil Nadu?

Bot: Current weather in Chennai, India:

- Temperature: 27.5°C (feels like 29.2°C)
- Wind speed: 16.6 kph
- Humidity: 65%
- Condition: Smoky haze
```

*Note: Weather information is time-sensitive. The output above is an example from an earlier application run.*

### Example 5: Handling Incomplete Queries

```text
You: Calculate the result.

Bot: I'd be happy to help, but I need more details.
Please provide:

1. The two numbers
2. The operation (addition, subtraction,
   multiplication, or division)
```

## Execution Limits and Safeguards

ToolMate AI implements execution limits to control API usage and prevent excessive operations.

| Limit | Maximum | Scope |
|---|---:|---|
| User Requests | 7 | Per session |
| LLM Calls | 5 | Per user request |
| Tool Executions | 4 | Per user request |

### Limit Management

- The application enforces a maximum of 7 user requests per session.
- Each user request is restricted to a maximum of 5 LLM calls.
- Each user request is restricted to a maximum of 4 tool executions.
- The application forces a final LLM response when the tool execution limit is reached.
- Further tool calling is disabled on the final LLM call.
- The assistant receives instructions to provide a final response when approaching the session limit.
- Users can reset the session and its counters using `/restart`.

## Validation and Error Handling

The application implements validation and error handling across multiple layers.

| Layer | Handled Errors |
|---|---|
| Configuration | Missing API keys and client initialization failures. |
| LLM API | Authentication, permission, rate limit, timeout, connection, and server errors. |
| Tool Calling | Invalid JSON, unknown tools, and invalid arguments. |
| Calculator | Invalid numerical values, division by zero, and overflow. |
| Weather | Invalid locations, API errors, and malformed responses. |
| CLI | Empty prompts and invalid commands. |

Unexpected errors are logged using Python's logging module, while concise error messages are returned to the user.

## Testing

The application should be validated at multiple levels:

- **Unit Testing:** Test calculator and weather functionality independently.
- **Integration Testing:** Verify LLM communication and tool-calling workflows.
- **CLI Testing:** Verify command handling and state transitions.
- **Limit Testing:** Verify session, LLM request, and tool execution limits.
- **End-to-End Testing:** Verify complete user interactions involving general queries and external tools.
- **Error Handling Testing:** Verify behaviour under invalid inputs and API failures.

## Configuration Reference

| Configuration | Value |
|---|---|
| DeepSeek Base URL | `https://api.deepseek.com` |
| Model | `deepseek-flash` |
| Thinking Mode | Disabled |
| Maximum LLM Calls | 5 |
| Maximum Tool Executions | 4 |
| Maximum User Requests | 7 |
| Maximum Numerical Value | `1e308` |

## Future Improvements

Potential improvements for future versions include:

- Support for additional external tools.
- Support for multiple LLM providers.
- Improved conversation persistence.
- Automated unit and integration test suites.
- Enhanced CLI user experience.
- More advanced mathematical operations.
- Additional weather-related capabilities.

## License

This project is licensed under the [MIT License](LICENSE).

## Author

**Sachin Sureshkumar**

GitHub: [@sachin508508](https://github.com/sachin508508)

---

If you find this project useful, consider giving the repository a ⭐ on GitHub.