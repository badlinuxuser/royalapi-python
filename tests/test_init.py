"""Тесты инициализации RoyalApi."""

import os
import pytest

from royalapi import RoyalApi
from royalapi.errors import ClashRoyalAPIError


VALID_TOKEN = "test-token-12345"


def test_init_stores_token_and_headers():
    """При инициализации токен и заголовки сохраняются корректно."""
    api = RoyalApi(token=VALID_TOKEN)
    assert api.token == VALID_TOKEN
    assert api.headers == {
        "Authorization": f"Bearer {VALID_TOKEN}",
    }


def test_init_rejects_empty_token():
    """Пустой токен вызывает ValueError."""
    with pytest.raises(ValueError, match="Invalid API token"):
        RoyalApi(token="")


def test_init_rejects_none_token():
    """None вместо токена вызывает ValueError."""
    with pytest.raises(ValueError, match="Invalid API token"):
        RoyalApi(token=None)  # type: ignore[arg-type]


def test_init_rejects_non_string_token():
    """Нестрока вместо токена вызывает ValueError."""
    with pytest.raises(ValueError, match="Invalid API token"):
        RoyalApi(token=123)  # type: ignore[arg-type]


def test_base_url():
    """Базовый URL указан корректно."""
    assert RoyalApi.BASE_URL == "https://api.clashroyale.com/v1"


def test_headers_are_readonly_mapping():
    """headers возвращают MappingProxyType (нельзя изменить извне)."""
    from types import MappingProxyType

    api = RoyalApi(token=VALID_TOKEN)
    assert isinstance(api.headers, MappingProxyType)
    with pytest.raises(TypeError):
        api.headers["X-Custom"] = "value"  # type: ignore[misc]


def test_token_setter_updates_headers():
    """При смене токена через сеттер заголовки обновляются."""
    api = RoyalApi(token=VALID_TOKEN)
    api.token = "new-token-67890"
    assert api.token == "new-token-67890"
    assert api.headers == {"Authorization": "Bearer new-token-67890"}


def test_env_token_fixture(monkeypatch):
    """Токен можно передать из переменной окружения."""
    monkeypatch.setenv("CLASH_ROYAL_TOKEN", "env-token-abc")
    api = RoyalApi(token=os.environ["CLASH_ROYAL_TOKEN"])
    assert api.token == "env-token-abc"
