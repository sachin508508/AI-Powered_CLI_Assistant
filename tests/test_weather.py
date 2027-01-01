
import pytest
import requests
from unittest.mock import Mock, patch, ANY

from tools import weather


def valid_weather_data():
    return {
        "location": {
            "name": "Chennai",
            "country": "India"
        },
        "current": {
            "temp_c": 30.5,
            "feelslike_c": 34.0,
            "wind_kph": 12.0,
            "humidity": 65,
            "condition": {
                "text": "Partly cloudy"
            }
        }
    }


# Sentinel to distinguish omitted data from explicitly supplied None
DEFAULT = object()


def mock_response(status_code=200, data=DEFAULT):
    response = Mock()
    response.status_code = status_code
    response.json.return_value = (
        valid_weather_data() if data is DEFAULT else data
    )
    return response


# 1. Successful response

@patch("tools.requests.get")
def test_valid_city(mock_get):
    mock_get.return_value = mock_response()

    result = weather("Chennai")

    assert result == {
        "City": "Chennai",
        "Country": "India",
        "Temperature (in Celsius)": 30.5,
        "feels_like_c": 34.0,
        "Wind Speed (in kph)": 12.0,
        "Humidity": 65,
        "Condition": "Partly cloudy"
    }

    mock_get.assert_called_once_with(
        url="https://api.weatherapi.com/v1/current.json",
        params={
            "key": ANY,
            "q": "Chennai",
            "aqi": "no"
        },
        timeout=20
    )


# 2. Empty or invalid city

@pytest.mark.parametrize("city", [None, "", "   ", 123])
def test_invalid_city(city):
    result = weather(city)

    assert result == {
        "error": "city name is empty or invalid."
    }


# 3. HTTP request exceptions

@pytest.mark.parametrize(
    "exception, expected_error",
    [
        (
            requests.exceptions.Timeout,
            "Request Timeout Exception."
        ),
        (
            requests.exceptions.ConnectionError,
            "Error occured during connection."
        ),
        (
            requests.exceptions.RequestException,
            "Exception occured based on the request."
        )
    ]
)
@patch("tools.requests.get")
def test_request_exceptions(mock_get, exception, expected_error):
    mock_get.side_effect = exception("Test exception")

    result = weather("Chennai")

    assert result == {"error": expected_error}


# 4. Invalid JSON response

@patch("tools.requests.get")
def test_invalid_json(mock_get):
    response = mock_response()

    response.json.side_effect = requests.exceptions.JSONDecodeError(
        "Invalid JSON",
        "invalid response",
        0
    )

    mock_get.return_value = response

    result = weather("Chennai")

    assert result == {
        "error": "Error loading or getting proper JSON response."
    }


# 5. Unexpected response structure

@pytest.mark.parametrize(
    "data",
    [
        [],
        "invalid response",
        None
    ]
)
@patch("tools.requests.get")
def test_invalid_response_structure(mock_get, data):
    response = mock_response(data=data)
    mock_get.return_value = response

    result = weather("Chennai")

    assert result == {
        "error": "Unexpected WeatherAPI response structure."
    }


# 6. HTTP status errors

@pytest.mark.parametrize(
    "status, expected_error",
    [
        (
            401,
            "WeatherAPI Key provided is invalid. Check the WEATHERAPI Key."
        ),
        (
            403,
            "WeatherAPI access denied. Check your API Permission."
        ),
        (
            404,
            "WeatherAPI endpoint not found."
        ),
        (
            429,
            "WeatherAPI rate limit exceeded. Try again after some time."
        ),
        (
            500,
            "WeatherAPI server error. Try again later."
        )
    ]
)
@patch("tools.requests.get")
def test_http_status_errors(mock_get, status, expected_error):
    mock_get.return_value = mock_response(
        status_code=status,
        data={}
    )

    result = weather("Chennai")

    assert result == {"error": expected_error}


# 7. City not found

@patch("tools.requests.get")
def test_city_not_found(mock_get):
    data = {
        "error": {
            "code": 1006,
            "message": "No location found"
        }
    }

    mock_get.return_value = mock_response(data=data)

    result = weather("InvalidCity")

    assert result == {
        "error": "City or location not found."
    }


# 8. Missing location or current data

@pytest.mark.parametrize(
    "data",
    [
        {"current": valid_weather_data()["current"]},
        {"location": valid_weather_data()["location"]},
        {
            "location": None,
            "current": valid_weather_data()["current"]
        }
    ]
)
@patch("tools.requests.get")
def test_missing_weather_data(mock_get, data):
    mock_get.return_value = mock_response(data=data)

    result = weather("Chennai")

    assert result == {
        "error": "WeatherAPI response is missing location or current data."
    }


# 9. Invalid numeric values

@pytest.mark.parametrize(
    "field, invalid_value",
    [
        ("temp_c", "30"),
        ("feelslike_c", float("inf")),
        ("wind_kph", -1),
        ("humidity", 101),
        ("humidity", True)
    ]
)
@patch("tools.requests.get")
def test_invalid_numeric_values(mock_get, field, invalid_value):
    data = valid_weather_data()
    data["current"][field] = invalid_value

    mock_get.return_value = mock_response(data=data)

    result = weather("Chennai")

    assert "error" in result
