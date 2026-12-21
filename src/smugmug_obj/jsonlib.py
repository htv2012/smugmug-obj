"""Retrieve values from deeply nested JSON-like objects."""

from collections.abc import Mapping, Sequence
from typing import Any

SEPARATOR = "."


def get_value(
    json_object: Mapping[str, Any] | Sequence[Any],
    path: str,
    *,
    default: Any = None,
    separator: str = SEPARATOR,
    allow_negative_index: bool = False,
) -> Any:
    """
    Retrieve a value from a nested dict/list structure using a delimited path.

    :param json_object: Root mapping or sequence decoded from JSON.
    :param path: Delimited key/index path (e.g. Response.Node.Name).
    :param default: Fallback value when the path is missing or invalid.
    :param separator: Delimiter separating path segments (defaults to '.').
    :param allow_negative_index: Whether list indices like "-1" are allowed.
    :return: The matched value, or ``default`` if not found.

    >>> get_value({"a": {"b": {"c": 5}}}, "a.b.c")
    5
    >>> get_value({"a.b": {"c": 5}}, "a.b/c", separator="/")
    5
    >>> get_value([{"name": "Ada"}], "0.name")
    'Ada'
    """
    # Validate path and separator
    if not isinstance(path, str):
        raise TypeError(f"Expect string path, but got {path!r}")
    if not path:
        raise KeyError(f"Expect non-empty path, but got {path!r}")

    parts = [part for part in path.split(separator)]
    if "" in parts:
        raise KeyError(
            "Path should not start with, or end with a separator. "
            "It should not contain multiple consecutive separators."
        )

    if not isinstance(separator, str):
        raise TypeError(f"Expect string separator, but got {separator!r}")
    if not separator:
        raise ValueError(f"Expect non-empty separator, but got {separator!r}")

    # Get the value
    current: Any = json_object
    try:
        for part in parts:
            if isinstance(current, Sequence) and not isinstance(current, (str, bytes)):
                index = int(part)
                if index < 0 and not allow_negative_index:
                    return default
                current = current[index]
            elif isinstance(current, Mapping):
                current = current[part]
            else:
                return default
        return current
    except (KeyError, IndexError, TypeError, ValueError):
        return default
