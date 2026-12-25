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


def test_the_live_site_accepts_own_files_only_when_the_owner_switches_it_on(monkeypatch):
    monkeypatch.delenv("UPLOADS", raising=False)
    assert Settings.from_env().uploads == "test"
    monkeypatch.setenv("RENDER", "true")
    monkeypatch.setenv("ACCESS_CODE", "sinov-kodi-uzun")
    assert Settings.from_env().uploads == "samples"
    monkeypatch.setenv("UPLOADS", "off")
    assert Settings.from_env().uploads == "off"
    monkeypatch.setenv("UPLOADS", "paid")
    assert Settings.from_env().uploads == "on"
    monkeypatch.setenv("UPLOADS", "free")
    assert Settings.from_env().uploads == "free"
    monkeypatch.setenv("UPLOADS", "fre")  # a typing mistake must not open it
    assert Settings.from_env().uploads == "samples"
