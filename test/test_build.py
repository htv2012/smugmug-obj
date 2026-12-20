import pytest

from smugmug_obj.url import SMUGMUG_ORIGIN, build_url_and_params


@pytest.mark.parametrize(
    "uri, expected_url, expected_params",
    [
        pytest.param(
            "/api/v2/node/abcde!children?start=11&count=10",
            f"{SMUGMUG_ORIGIN}/api/v2/node/abcde!children",
            {"start": "11", "count": "10"},
            id="full",
        ),
        pytest.param(
            "/api/v2/node/abcde!children",
            f"{SMUGMUG_ORIGIN}/api/v2/node/abcde!children",
            {},
            id="no param",
        ),
    ],
)
def test_build_url_and_params(uri, expected_url, expected_params):
    actual_url, actual_params = build_url_and_params(uri)
    assert actual_url == expected_url
    assert actual_params == expected_params
