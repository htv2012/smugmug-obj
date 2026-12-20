from collections.abc import Mapping, Sequence
from typing import Any, cast

import pytest

from smugmug_obj.jsonlib import get_dot_key


@pytest.fixture(scope="module")
def payload():
    return {
        "Response": {
            "Node": [
                {"Name": "Albums", "Uri": "/api/v2/node/abc"},
                {"Name": "Galleries", "Uri": "/api/v2/node/def"},
            ]
        }
    }


@pytest.mark.parametrize(
    "path, expected",
    [
        pytest.param("Response.Node.0.Name", "Albums", id="first name"),
        pytest.param("Response.Node.0.Uri", "/api/v2/node/abc", id="first uri"),
        pytest.param("Response.Node.1.Name", "Galleries", id="second name"),
        pytest.param("Response.Node.1.Uri", "/api/v2/node/def", id="second uri"),
    ],
)
def test_happy_path(payload, path, expected):
    assert get_dot_key(payload, path) == expected


@pytest.mark.parametrize(
    "path, exception",
    [
        pytest.param(".Response", KeyError, id="starts with separator"),
        pytest.param("Response.", KeyError, id="ends with separator"),
        pytest.param("Response..Node", KeyError, id="consecutive separators"),
        pytest.param(".", KeyError, id="only separator"),
        pytest.param("", KeyError, id="empty path"),
        pytest.param(1, TypeError, id="int type"),
        pytest.param(("a", "b"), TypeError, id="tuple type"),
        pytest.param(["a", "b"], TypeError, id="list type"),
    ],
)
def test_path_error(payload, path, exception):
    with pytest.raises(exception):
        get_dot_key(payload, path)


@pytest.mark.parametrize(
    "separator", [pytest.param("", id="empty"), pytest.param(None, id="None")]
)
def test_separator_error(payload, separator):
    with pytest.raises(ValueError):
        get_dot_key(payload, "Response.Node", separator=separator)


def test_custom_separator_for_dotted_keys() -> None:
    payload = {"example.com": {"v2.node": {"Name": "Root"}}}

    assert get_dot_key(payload, "example.com/v2.node/Name", separator="/") == "Root"


@pytest.mark.parametrize(
    ("data", "path"),
    [
        pytest.param({"a": 1}, "a.b.c", id="KeyError"),
        pytest.param(["a", "b"], "5", id="IndexError"),
        pytest.param(["a", "b"], "abc", id="TypeError"),
        pytest.param("not-a-container", "0", id="Not a container: str"),
        pytest.param(123, "a", id="Not a container: int"),
    ],
)
def test_returns_default(
    data: object,
    path: str,
) -> None:
    sentinel = object()
    container = cast(Mapping[str, Any] | Sequence[Any], data)
    assert get_dot_key(container, path, default=sentinel) is sentinel


@pytest.mark.parametrize(
    "allow, expected",
    [
        pytest.param(False, "not found", id="not allowed"),
        pytest.param(True, "Galleries", id="allowed"),
    ],
)
def test_negative_index_policy(allow, expected):
    payload = ["Album", "Galleries"]
    assert (
        get_dot_key(payload, "-1", default="not found", allow_negative_index=allow)
        == expected
    )
