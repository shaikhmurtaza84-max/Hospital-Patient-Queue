import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from config import API_BASE_URL, SERVER_ERROR


class ApiError(Exception):
    """An error returned by or encountered while contacting the existing API."""


def api_request(path, data=None):
    body = None if data is None else json.dumps(data).encode("utf-8")
    headers = {} if body is None else {"Content-Type": "application/json"}
    request = Request(API_BASE_URL + path, data=body, headers=headers)
    try:
        with urlopen(request, timeout=5) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        try:
            result = json.loads(error.read().decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ApiError(SERVER_ERROR) from error
        raise ApiError(result.get("error", SERVER_ERROR)) from error
    except (
        URLError,
        TimeoutError,
        ConnectionError,
        UnicodeDecodeError,
        json.JSONDecodeError,
    ) as error:
        raise ApiError(SERVER_ERROR) from error
