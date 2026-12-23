import pytest

from app import config
from app.config import Settings


@pytest.fixture(autouse=True)
def no_env_file(monkeypatch):
    monkeypatch.setattr(config, "load_dotenv", lambda path: None)
    for name in ("ACCESS_CODE", "RENDER", "PUBLIC_ACCESS"):
        monkeypatch.delenv(name, raising=False)


def test_a_forgotten_code_stops_the_live_site_from_starting(monkeypatch):
    assert Settings.from_env().access_code == ""  # fine on the developer's computer
    monkeypatch.setenv("RENDER", "true")
    with pytest.raises(ValueError, match="ACCESS_CODE"):
        Settings.from_env()
    monkeypatch.setenv("PUBLIC_ACCESS", "true")
    assert Settings.from_env().access_code == ""


@pytest.mark.parametrize("code", ["qisqa", "кириллча-код-узун"])
def test_a_short_or_cyrillic_code_is_refused_without_showing_it(monkeypatch, code):
    monkeypatch.setenv("ACCESS_CODE", code)
    with pytest.raises(ValueError) as failure:
        Settings.from_env()
    assert code not in str(failure.value)
