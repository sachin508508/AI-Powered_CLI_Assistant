
import json
from types import SimpleNamespace
from unittest.mock import Mock

import models
from config import MAX_TOOL_CALL


def make_tool_call(call_id, name, arguments):
    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(
            name=name,
            arguments=json.dumps(arguments)
        )
    )


def make_llm_response(content=None, tool_calls=None):
    message = SimpleNamespace(
        content=content,
        tool_calls=tool_calls
    )
    return SimpleNamespace(
        choices=[SimpleNamespace(message=message)]
    )


def setup_mock_llm(monkeypatch, responses):
    mock_create = Mock(side_effect=responses)

    fake_model = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(create=mock_create)
        )
    )

    monkeypatch.setattr(models, "model", fake_model)
    return mock_create


# 1. Calculator tool round trip
def test_calculator_integration(monkeypatch):
    responses = [
        make_llm_response(tool_calls=[
            make_tool_call(
                "call_1",
                "calculator",
                {
                    "operation": "addition",
                    "operand1": 10,
                    "operand2": 20
                }
            )
        ]),
        make_llm_response(content="The answer is 30.")
    ]

    mock_create = setup_mock_llm(monkeypatch, responses)

    conversation = []
    result = models.get_response(conversation)

    assert result == "The answer is 30."
    assert mock_create.call_count == 2

    second_request = mock_create.call_args_list[1].kwargs["messages"]

    tool_message = next(
        message for message in second_request
        if message.get("role") == "tool"
    )

    assert json.loads(tool_message["content"]) == {"result": 30}

    assert conversation[-1] == {
        "role": "assistant",
        "content": "The answer is 30."
    }


# 2. Weather tool round trip
def test_weather_integration(monkeypatch):
    weather_result = {
        "City": "Chennai",
        "Country": "India",
        "Temperature (in Celsius)": 30,
        "Wind Speed (in kph)": 12,
        "Humidity": 65,
        "Condition": "Sunny"
    }

    weather_mock = Mock(return_value=weather_result)

    monkeypatch.setitem(
        models.tool_register,
        "weather",
        weather_mock
    )

    responses = [
        make_llm_response(tool_calls=[
            make_tool_call(
                "call_2",
                "weather",
                {"city": "Chennai"}
            )
        ]),
        make_llm_response(content="Chennai is currently sunny.")
    ]

    mock_create = setup_mock_llm(monkeypatch, responses)

    conversation = []
    result = models.get_response(conversation)

    assert result == "Chennai is currently sunny."
    weather_mock.assert_called_once_with(city="Chennai")
    assert mock_create.call_count == 2

    second_request = mock_create.call_args_list[1].kwargs["messages"]

    tool_message = next(
        message for message in second_request
        if message.get("role") == "tool"
    )

    assert json.loads(tool_message["content"]) == weather_result


# 3. Multiple tools in one LLM response
def test_multiple_tool_calls(monkeypatch):
    weather_result = {"City": "Chennai", "Temperature": 30}

    weather_mock = Mock(return_value=weather_result)

    monkeypatch.setitem(
        models.tool_register,
        "weather",
        weather_mock
    )

    responses = [
        make_llm_response(tool_calls=[
            make_tool_call(
                "call_3",
                "calculator",
                {
                    "operation": "multiplication",
                    "operand1": 5,
                    "operand2": 10
                }
            ),
            make_tool_call(
                "call_4",
                "weather",
                {"city": "Chennai"}
            )
        ]),
        make_llm_response(content="The result is 50. Chennai is 30°C.")
    ]

    mock_create = setup_mock_llm(monkeypatch, responses)

    conversation = []
    result = models.get_response(conversation)

    assert result == "The result is 50. Chennai is 30°C."
    weather_mock.assert_called_once_with(city="Chennai")

    second_request = mock_create.call_args_list[1].kwargs["messages"]

    tool_messages = [
        message for message in second_request
        if message.get("role") == "tool"
    ]

    assert len(tool_messages) == 2

    results = {
        message["tool_call_id"]: json.loads(message["content"])
        for message in tool_messages
    }

    assert results["call_3"] == {"result": 50}
    assert results["call_4"] == weather_result

    # One assistant tool-call message, followed by two tool responses.
    assert conversation[0]["role"] == "assistant"
    assert len(conversation[0]["tool_calls"]) == 2
    assert sum(m["role"] == "tool" for m in conversation) == 2


# 4. Tool execution limit
def test_tool_execution_limit(monkeypatch):
    calculator_mock = Mock(
        wraps=models.tool_register["calculator"]
    )

    monkeypatch.setitem(
        models.tool_register,
        "calculator",
        calculator_mock
    )

    tool_calls = [
        make_tool_call(
            f"call_{i}",
            "calculator",
            {
                "operation": "addition",
                "operand1": 1,
                "operand2": 2
            }
        )
        for i in range(MAX_TOOL_CALL + 1)
    ]

    responses = [
        make_llm_response(tool_calls=tool_calls),
        make_llm_response(content="I reached the tool execution limit.")
    ]

    mock_create = setup_mock_llm(monkeypatch, responses)

    conversation = []
    result = models.get_response(conversation)

    assert result == "I reached the tool execution limit."

    # No more than the configured number of tools should execute.
    assert calculator_mock.call_count == MAX_TOOL_CALL

    # The next LLM call must not permit additional tool calls.
    assert mock_create.call_args_list[1].kwargs["tool_choice"] == "none"

    # Every requested tool call must have a corresponding tool response.
    tool_messages = [
        message for message in mock_create.call_args_list[1].kwargs["messages"]
        if message.get("role") == "tool"
    ]

    assert len(tool_messages) == MAX_TOOL_CALL + 1
