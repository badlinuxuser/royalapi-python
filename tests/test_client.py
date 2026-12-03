"""Тесты асинхронного клиента RoyalApi: все эндпоинты и обработка ошибок."""

from types import MappingProxyType
from unittest.mock import AsyncMock, patch

import pytest

from royalapi import RoyalApi
from royalapi.errors import ClashRoyalAPIError

VALID_TOKEN = "test-token-12345"
BASE_URL = RoyalApi.BASE_URL


class _MockResponse:
    """Имитация ответа aiohttp с заданным статусом и JSON-телом."""

    def __init__(self, status: int, json_data: dict, ok: bool = True, url: str = ""):
        self.status = status
        self.ok = ok
        self.url = url

        async def _json():
            return json_data

        self.json = _json

        async def _text():
            return str(json_data)

        self.text = _text

        if ok:

            def _raise_for_status():
                return None

        else:

            def _raise_for_status():
                from aiohttp import ClientResponseError

                raise ClientResponseError(
                    request_info=AsyncMock(),
                    history=(),
                    status=status,
                    message=str(json_data),
                    headers={},
                )

        self.raise_for_status = _raise_for_status


class _MockResponseContext:
    """Асинхронный контекстный менеджер, возвращающий _MockResponse."""

    def __init__(self, status: int, json_data: dict, ok: bool = True, url: str = ""):
        self.resp = _MockResponse(status, json_data, ok, url)

    async def __aenter__(self):
        return self.resp

    async def __aexit__(self, *args):
        return False


# ---------------------------------------------------------------------------
# init
# ---------------------------------------------------------------------------


def test_init_stores_token_and_headers():
    api = RoyalApi(token=VALID_TOKEN)
    assert api.token == VALID_TOKEN
    assert api.headers == {"Authorization": f"Bearer {VALID_TOKEN}"}


def test_init_rejects_empty_token():
    with pytest.raises(ValueError, match="Invalid API token"):
        RoyalApi(token="")


def test_init_rejects_none_token():
    with pytest.raises(ValueError, match="Invalid API token"):
        RoyalApi(token=None)  # type: ignore[arg-type]


def test_init_rejects_non_string_token():
    with pytest.raises(ValueError, match="Invalid API token"):
        RoyalApi(token=123)  # type: ignore[arg-type]


def test_base_url():
    assert RoyalApi.BASE_URL == "https://api.clashroyale.com/v1"


def test_headers_are_readonly_mapping():
    api = RoyalApi(token=VALID_TOKEN)
    assert isinstance(api.headers, MappingProxyType)
    with pytest.raises(TypeError):
        api.headers["X-Custom"] = "value"  # type: ignore[misc]


def test_token_setter_updates_headers():
    api = RoyalApi(token=VALID_TOKEN)
    api.token = "new-token-67890"
    assert api.token == "new-token-67890"
    assert api.headers == {"Authorization": "Bearer new-token-67890"}


# ---------------------------------------------------------------------------
# _request
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_request_success():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": [{"name": "The Log", "id": 26000000}]}

    mock_ctx = _MockResponseContext(200, expected, ok=True, url=f"{BASE_URL}/cards")

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api._request("/cards")

    assert result == expected
    mock_get.assert_called_once_with(f"{BASE_URL}/cards", params=None)


@pytest.mark.asyncio
async def test_request_with_params():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}
    params = {"limit": 10}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/cards"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api._request("/cards", params=params)

    assert result == expected
    mock_get.assert_called_once_with(f"{BASE_URL}/cards", params=params)


@pytest.mark.asyncio
async def test_request_raises_on_error():
    api = RoyalApi(token=VALID_TOKEN)

    mock_ctx = _MockResponseContext(
        401, {"message": "Invalid token"}, ok=False, url=f"{BASE_URL}/cards"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        with pytest.raises(ClashRoyalAPIError) as exc:
            await api._request("/cards")

    assert exc.value.status == 401
    assert "Invalid token" in exc.value.message


@pytest.mark.asyncio
async def test_request_raises_on_404():
    api = RoyalApi(token=VALID_TOKEN)

    mock_ctx = _MockResponseContext(
        404, {"message": "Not found"}, ok=False, url=f"{BASE_URL}/cards"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        with pytest.raises(ClashRoyalAPIError) as exc:
            await api._request("/cards")

    assert exc.value.status == 404


# ---------------------------------------------------------------------------
# helper for endpoint tests
# ---------------------------------------------------------------------------


async def _call_endpoint(method, path, payload, args=(), kwargs=None):
    api = RoyalApi(token=VALID_TOKEN)
    kwargs = kwargs or {}
    url = f"{BASE_URL}{path}"
    mock_ctx = _MockResponseContext(200, payload, ok=True, url=url)

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await method(*args, **kwargs)

    assert result == payload
    mock_get.assert_called_once_with(url, params=kwargs.get("params") or None)
    return result


async def _call_endpoint_raises(method, path, args=(), kwargs=None):
    api = RoyalApi(token=VALID_TOKEN)
    kwargs = kwargs or {}
    url = f"{BASE_URL}{path}"
    mock_ctx = _MockResponseContext(
        500, {"message": "Internal error"}, ok=False, url=url
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        with pytest.raises(ClashRoyalAPIError) as exc:
            await method(*args, **kwargs)

    assert exc.value.status == 500


# ---------------------------------------------------------------------------
# cards
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_cards_endpoint():
    expected = {
        "items": [
            {"name": "The Log", "id": 26000000, "maxLevel": 13},
            {"name": "Arrows", "id": 26000001, "maxLevel": 13},
        ]
    }
    api = RoyalApi(token=VALID_TOKEN)

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/cards"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.cards()

    assert result == expected
    assert len(result["items"]) == 2
    assert result["items"][0]["name"] == "The Log"


@pytest.mark.asyncio
async def test_cards_endpoint_with_params():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/cards"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.cards(limit=10, after="abc")

    assert result == expected


@pytest.mark.asyncio
async def test_cards_endpoint_propagates_error():
    api = RoyalApi(token=VALID_TOKEN)
    mock_ctx = _MockResponseContext(
        500, {"message": "Internal error"}, ok=False, url=f"{BASE_URL}/cards"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        with pytest.raises(ClashRoyalAPIError):
            await api.cards()


# ---------------------------------------------------------------------------
# clans
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_clans_list():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": [{"tag": "#ABC", "name": "Clan"}]}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/clans"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.clans_list(name="Royal", limit=5)

    assert result == expected


@pytest.mark.asyncio
async def test_clans_warlog():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/clans/%23ABC/warlog"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.clans_warlog("ABC")

    assert result == expected


@pytest.mark.asyncio
async def test_clans_riverracelog():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/clans/%23ABC/riverracelog"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.clans_riverracelog("ABC")

    assert result == expected


@pytest.mark.asyncio
async def test_clans_currentwar():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"state": "warDay"}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/clans/%23ABC/currentwar"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.clans_currentwar("ABC")

    assert result == expected


@pytest.mark.asyncio
async def test_clans():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"tag": "#ABC", "name": "Royal Clan"}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/clans/ABC"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.clans("ABC")

    assert result == expected


@pytest.mark.asyncio
async def test_clans_members():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": [{"name": "Player1"}]}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/clans/%23ABC/members"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.clans_members("ABC", limit=25)

    assert result == expected


@pytest.mark.asyncio
async def test_clans_currentriverrace():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"clan": {"tag": "#ABC"}}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/clans/%23ABC/currentriverrace"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.clans_currentriverrace("ABC")

    assert result == expected


# ---------------------------------------------------------------------------
# players
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_players():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"tag": "#PLAYER", "name": "Player"}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/players/%23PLAYER"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.players("PLAYER")

    assert result == expected


@pytest.mark.asyncio
async def test_players_upcomingchests():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/players/%23PLAYER/upcomingchests"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.players_upcomingchests("PLAYER")

    assert result == expected


@pytest.mark.asyncio
async def test_players_battlelog():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/players/%23PLAYER/battlelog"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.players_battlelog("PLAYER")

    assert result == expected


# ---------------------------------------------------------------------------
# tournaments
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_tournaments_list():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/tournaments"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.tournaments_list(name="Cup", limit=10)

    assert result == expected


@pytest.mark.asyncio
async def test_tournaments():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"tag": "#TOUR", "name": "Tournament"}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/tournaments/%23TOUR"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.tournaments("TOUR")

    assert result == expected


# ---------------------------------------------------------------------------
# rankings
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_rankings_clans():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/locations/1/rankings/clans"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.rankings_clans("1")

    assert result == expected


@pytest.mark.asyncio
async def test_rankings_players():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/locations/1/rankings/players"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.rankings_players("1")

    assert result == expected


@pytest.mark.asyncio
async def test_rankings_clanwars():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/locations/1/rankings/clanwars"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.rankings_clanwars("1")

    assert result == expected


# ---------------------------------------------------------------------------
# path of legends / seasons / locations
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_global_pathoflegends():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200,
        expected,
        ok=True,
        url=f"{BASE_URL}/locations/global/pathoflegend/202401/rankings/players",
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.global_pathoflegends("202401")

    assert result == expected


@pytest.mark.asyncio
async def test_seasons():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"id": "202401", "name": "January"}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/locations/global/seasons/202401"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.seasons("202401")

    assert result == expected


@pytest.mark.asyncio
async def test_global_players():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200,
        expected,
        ok=True,
        url=f"{BASE_URL}/locations/global/seasons/202401/rankings/players",
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.global_players("202401")

    assert result == expected


@pytest.mark.asyncio
async def test_seasons_list():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/locations/global/seasons"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.seasons_list()

    assert result == expected


@pytest.mark.asyncio
async def test_locations_list():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/locations"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.locations_list()

    assert result == expected


@pytest.mark.asyncio
async def test_seasons_v2():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/locations/global/seasonsV2"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.seasons_v2()

    assert result == expected


@pytest.mark.asyncio
async def test_locations():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"id": "1", "name": "Global"}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/locations/1"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.locations("1")

    assert result == expected


# ---------------------------------------------------------------------------
# remaining endpoints
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_rankings_tournaments():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200,
        expected,
        ok=True,
        url=f"{BASE_URL}/locations/global/rankings/tournaments/%23TOUR",
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.rankings_tournaments("TOUR")

    assert result == expected


@pytest.mark.asyncio
async def test_pathoflegends_players():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/locations/1/pathoflegend/players"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.pathoflegends_players("1")

    assert result == expected


@pytest.mark.asyncio
async def test_events():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/events"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.events()

    assert result == expected


@pytest.mark.asyncio
async def test_events_details():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/events/details"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.events_details()

    assert result == expected


@pytest.mark.asyncio
async def test_leaderboards():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/leaderboard/1"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.leaderboards(1)

    assert result == expected


@pytest.mark.asyncio
async def test_leaderboards_list():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/leaderboards"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.leaderboards_list()

    assert result == expected


@pytest.mark.asyncio
async def test_leaderboard_leagues():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/leaderboard/1/leagues/2"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.leaderboard_leagues(1, 2)

    assert result == expected


@pytest.mark.asyncio
async def test_globaltournaments():
    api = RoyalApi(token=VALID_TOKEN)
    expected = {"items": []}

    mock_ctx = _MockResponseContext(
        200, expected, ok=True, url=f"{BASE_URL}/globaltournaments"
    )

    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_get.return_value = mock_ctx
        result = await api.globaltournaments()

    assert result == expected


# ---------------------------------------------------------------------------
# error propagation for every method
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_each_method_raises_on_error():
    api = RoyalApi(token=VALID_TOKEN)

    calls = [
        (api._request, ("/cards",), {}),
        (api.cards, (), {}),
        (api.cards, (), {"limit": 5}),
        (api.clans_list, (), {"name": "Royal", "limit": 5}),
        (api.clans_warlog, ("ABC",), {}),
        (api.clans_riverracelog, ("ABC",), {}),
        (api.clans_currentwar, ("ABC",), {}),
        (api.clans, ("ABC",), {}),
        (api.clans_members, ("ABC",), {"limit": 25}),
        (api.clans_currentriverrace, ("ABC",), {}),
        (api.players, ("PLAYER",), {}),
        (api.players_upcomingchests, ("PLAYER",), {}),
        (api.players_battlelog, ("PLAYER",), {}),
        (api.tournaments_list, (), {"name": "Cup", "limit": 10}),
        (api.tournaments, ("TOUR",), {}),
        (api.rankings_clans, ("1",), {}),
        (api.rankings_players, ("1",), {}),
        (api.rankings_clanwars, ("1",), {}),
        (api.global_pathoflegends, ("202401",), {}),
        (api.seasons, ("202401",), {}),
        (api.global_players, ("202401",), {}),
        (api.seasons_list, (), {}),
        (api.locations_list, (), {}),
        (api.seasons_v2, (), {}),
        (api.locations, ("1",), {}),
        (api.rankings_tournaments, ("TOUR",), {}),
        (api.pathoflegends_players, ("1",), {}),
        (api.events, (), {}),
        (api.events_details, (), {}),
        (api.leaderboards, (1,), {}),
        (api.leaderboards_list, (), {}),
        (api.leaderboard_leagues, (1, 2), {}),
        (api.globaltournaments, (), {}),
    ]

    for method, args, kwargs in calls:
        path = args[0] if args else "/cards"
        mock_ctx = _MockResponseContext(
            500, {"message": "Internal error"}, ok=False, url=f"{BASE_URL}{path}"
        )

        with patch("aiohttp.ClientSession.get") as mock_get:
            mock_get.return_value = mock_ctx
            with pytest.raises(ClashRoyalAPIError) as exc:
                await method(*args, **kwargs)

        assert exc.value.status == 500
