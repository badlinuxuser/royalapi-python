# royalapi

Асинхронный Python-клиент для [Clash Royale API](https://developer.clashroyale.com) (`https://api.clashroyale.com/v1`).

## Требования

- Python >= 3.14
- aiohttp >= 3.14.5, < 4.0.0

## Установка

```bash
# из корня проекта
pip install -e .
# или с зависимостями для разработки
pip install -e ".[dev]"
```

## Быстрый старт

```python
import asyncio
from royalapi import RoyalApi
from royalapi.errors import ClashRoyalAPIError

TOKEN = "ваш-api-токен"

async def main():
    api = RoyalApi(token=TOKEN)

    try:
        player = await api.players("PLAYER_TAG")
        print(player["name"])
    except ClashRoyalAPIError as e:
        print(f"Ошибка API: {e.status} — {e.message}")

asyncio.run(main())
```

## Инициализация

```python
api = RoyalApi(token="abc123")

api.token           # str — текущий токен
api.headers         # MappingProxyType — только для чтения, Authorization: Bearer <токен>
api.BASE_URL        # "https://api.clashroyale.com/v1"
```

Токен обязателен: пустая строка, `None` или не строка вызывают `ValueError`.  
Сеттер `api.token = "..."` обновляет заголовки автоматически.

## Методы клиента

Все методы асинхронные и возвращают `dict` с телом JSON-ответа API.

### Карты

```python
await api.cards(*, limit=None, after=None, before=None)
# GET /cards
```

### Кланы

```python
await api.clans_list(*, name=None, location_id=None, min_members=None,
                     max_members=None, limit=None, after=None, before=None)
# GET /clans

await api.clans_warlog(clan_tag, *, limit=None, after=None, before=None)
# GET /clans/%23{clan_tag}/warlog

await api.clans_riverracelog(clan_tag, *, limit=None, after=None, before=None)
# GET /clans/%23{clan_tag}/riverracelog

await api.clans_currentwar(clan_tag)
# GET /clans/%23{clan_tag}/currentwar

await api.clans(clan_tag)
# GET /clans/{clan_tag}

await api.clans_members(clan_tag, *, limit=None, after=None, before=None)
# GET /clans/%23{clan_tag}/members

await api.clans_currentriverrace(clan_tag)
# GET /clans/%23{clan_tag}/currentriverrace
```

### Игроки

```python
await api.players(player_tag)
# GET /players/%23{player_tag}

await api.players_upcomingchests(player_tag)
# GET /players/%23{player_tag}/upcomingchests

await api.players_battlelog(player_tag)
# GET /players/%23{player_tag}/battlelog
```

### Турниры

```python
await api.tournaments_list(*, name=None, limit=None, after=None, before=None)
# GET /tournaments

await api.tournaments(tournament_tag)
# GET /tournaments/%23{tournament_tag}
```

### Рейтинги

```python
await api.rankings_clans(location_id, *, limit=None, after=None, before=None)
# GET /locations/{location_id}/rankings/clans

await api.rankings_players(location_id, *, limit=None, after=None, before=None)
# GET /locations/{location_id}/rankings/players

await api.rankings_clanwars(location_id, *, limit=None, after=None, before=None)
# GET /locations/{location_id}/rankings/clanwars

await api.rankings_tournaments(tournament_tag, *, limit=None, after=None, before=None)
# GET /locations/global/rankings/tournaments/{tournament_tag}
```

### Путь легенд

```python
await api.global_pathoflegends(season_id, *, limit=None, after=None, before=None)
# GET /locations/global/pathoflegend/{season_id}/rankings/players

await api.pathoflegends_players(location_id, *, limit=None, after=None, before=None)
# GET /locations/{location_id}/pathoflegend/players
```

### Сезоны и локации

```python
await api.seasons(season_id)
# GET /locations/global/seasons/{season_id}

await api.global_players(season_id, *, limit=None, after=None, before=None)
# GET /locations/global/seasons/{season_id}/rankings/players

await api.seasons_list()
# GET /locations/global/seasons

await api.locations_list(*, limit=None, after=None, before=None)
# GET /locations

await api.seasons_v2()
# GET /locations/global/seasonsV2

await api.locations(location_id)
# GET /locations/{location_id}
```

### События

```python
await api.events()
# GET /events

await api.events_details()
# GET /events/details
```

### Лидерборды

```python
await api.leaderboards(leaderboard_id, *, limit=None, after=None, before=None)
# GET /leaderboard/{leaderboard_id}

await api.leaderboards_list()
# GET /leaderboards

await api.leaderboard_leagues(leaderboard_id, league_id, *, limit=None, after=None, before=None)
# GET /leaderboard/{leaderboard_id}/leagues/{league_id}
```

### Глобальные турниры

```python
await api.globaltournaments()
# GET /globaltournaments
```

## Обработка ошибок

При HTTP-ошибке (статус >= 400) выбрасывается `ClashRoyalAPIError`:

```python
from royalapi.errors import ClashRoyalAPIError

try:
    await api.players("INVALID")
except ClashRoyalAPIError as e:
    print(e.status)  # HTTP-код ответа
    print(e.message)  # тело ответа (строка)
    print(e.url)      # запрошенный URL
```

## Тесты

```bash
# все тесты
.venv/bin/python -m pytest

# только тесты клиента
.venv/bin/python -m pytest tests/test_client.py

# с подробным выводом
.venv/bin/python -m pytest tests/ -v
```

Тесты покрывают:
- инициализацию и валидацию токена;
- базовый запрос `_request` (успех, параметры, ошибки 401/404/500);
- все 28 публичных методов клиента (успешный ответ и правильный URL);
- проброс `ClashRoyalAPIError` из каждого метода при ошибке API.

Все методы используют именованные аргументы после первого обязательного параметра (`*`), поэтому теги и ID передаются позиционно, а опциональные фильтры — по именам.

## Структура проекта

```
royalapi/
├── pyproject.toml        # зависимости и настройки pytest
├── README.md
├── src/
│   └── royalapi/
│       ├── __init__.py   # RoyalApi — асинхронный клиент
│       └── errors.py     # ClashRoyalAPIError
└── tests/
    ├── test_client.py    # тесты клиента и всех эндпоинтов
    └── test_init.py      # тесты инициализации
```

## Лицензия

Личный проект. Токен API Clash Royale получайте на [developer.clashroyale.com](https://developer.clashroyale.com).
