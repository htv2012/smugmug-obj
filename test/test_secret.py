import pytest

from smugmug_obj.secret import KEY_VAR, SECRET_VAR, get_secret_from_env


@pytest.mark.parametrize(
    "names",
    [
        pytest.param([KEY_VAR], id="missing key"),
        pytest.param([SECRET_VAR], id="missing secret"),
        pytest.param([KEY_VAR, SECRET_VAR], id="missing both"),
    ],
)
def test_missing_env(names, monkeypatch):
    """Raise when environment variables not defined."""
    for name in names:
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(RuntimeError):
        get_secret_from_env()


@pytest.mark.parametrize(
    "names",
    [
        pytest.param([KEY_VAR], id="key"),
        pytest.param([SECRET_VAR], id="secret"),
        pytest.param([KEY_VAR, SECRET_VAR], id="both"),
    ],
)
def test_blank_env(names, monkeypatch):
    for name in names:
        monkeypatch.setenv(name, "")
    with pytest.raises(RuntimeError):
        get_secret_from_env()


def test_happy_path(monkeypatch):
    monkeypatch.setenv(KEY_VAR, "MyKey")
    monkeypatch.setenv(SECRET_VAR, "MySecret")
    assert get_secret_from_env() == ("MyKey", "MySecret")
