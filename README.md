# royalapi-python

[![Python](https://img.shields.io/badge/Python-3.14+-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![API](https://img.shields.io/badge/API-Clash%20Royale%20Official-EA0014)](https://developer.clashroyale.com)

**royalapi-python** is an asynchronous Python client for the official Clash Royale API.
It provides a typed, lightweight interface for retrieving player, clan, tournament,
ranking, event, season, leaderboard, and Path of Legends data.

> [!IMPORTANT]
> A valid Clash Royale API developer token is required. Create one from the
> [official developer portal](https://developer.clashroyale.com).

## Features

- Async-first API built on `aiohttp`
- Coverage for cards, clans, players, tournaments, rankings, seasons, events, and leaderboards
- Automatic encoding of player and clan tags
- Pagination support through `limit`, `after`, and `before`
- Immutable HTTP headers exposed through `MappingProxyType`
- Structured API errors with status code, message, and request URL
- Minimal dependency surface
- Mock-friendly implementation for testing

## Requirements

- Python **3.14 or newer**
- A Clash Royale API developer token
- Internet access to `api.clashroyale.com`

## Installation

### From PyPI

Requires Python **3.14 or newer**.

```bash
python -m pip install royalapi
```

### From source

```bash
git clone https://github.com/badlinuxuser/royalapi-python.git
cd royalapi-python
python -m pip install -e .
```

### Using Poetry

```bash
poetry install
```

For development dependencies:

```bash
poetry install --with dev
```

## Quick Start

```python
import asyncio

from royalapi import RoyalApi


async def main() -> None:
    api = RoyalApi(token="YOUR_API_TOKEN")

    cards = await api.cards(limit=10)
    print(cards)


if __name__ == "__main__":
    asyncio.run(main())
```

## Authentication

Pass a valid developer token when constructing the client:

```python
api = RoyalApi(token="YOUR_API_TOKEN")
```

The token can also be loaded from the environment:

```bash
export CLASH_ROYAL_TOKEN="YOUR_API_TOKEN"
```

```python
import os

from royalapi import RoyalApi

api = RoyalApi(token=os.environ["CLASH_ROYAL_TOKEN"])
```

Never commit API tokens or share them in public issues, logs, or screenshots.

## API Examples

### Players

```python
player = await api.players("2PP")
chests = await api.players_upcomingchests("2PP")
battlelog = await api.players_battlelog("2PP")
```

Player and clan tags should be supplied without the leading `#` character.

### Clans

```python
clans = await api.clans_list(name="Royal", limit=10)
clan = await api.clans("2CCCP")
members = await api.clans_members("2CCCP", limit=25)
warlog = await api.clans_warlog("2CCCP", limit=10)
river_race = await api.clans_currentriverrace("2CCCP")
```

### Cards and Tournaments

```python
cards = await api.cards(limit=50)
tournaments = await api.tournaments_list(name="Grand", limit=10)
tournament = await api.tournaments("ABC123")
```

### Rankings and Seasons

```python
clan_rankings = await api.rankings_clans("32000006", limit=50)
player_rankings = await api.rankings_players("32000006", limit=50)
seasons = await api.seasons_list()
locations = await api.locations_list(limit=50)
```

### Events and Leaderboards

```python
events = await api.events()
event_details = await api.events_details()
leaderboards = await api.leaderboards_list()
```

## Pagination

Methods that support pagination accept the following optional parameters:

- `limit` — maximum number of results
- `after` — cursor for the next page
- `before` — cursor for the previous page

```python
page = await api.cards(limit=20, after="CURSOR")
```

## Error Handling

HTTP errors are converted into `ClashRoyalAPIError`:

```python
import asyncio

from royalapi import RoyalApi
from royalapi.errors import ClashRoyalAPIError


async def main() -> None:
    api = RoyalApi(token="YOUR_API_TOKEN")

    try:
        await api.players("INVALID")
    except ClashRoyalAPIError as exc:
        print(f"Status: {exc.status}")
        print(f"Message: {exc.message}")
        print(f"URL: {exc.url}")


asyncio.run(main())
```

The exception exposes:

| Attribute | Description |
|---|---|
| `status` | HTTP response status code |
| `message` | Response body returned by the API |
| `url` | Full request URL that failed |

## Token and Header Safety

The client validates tokens during initialization and prevents invalid values:

- `""` raises `ValueError`
- `None` raises `ValueError`
- Non-string values raise `ValueError`

HTTP headers are read-only and exposed as a `MappingProxyType`. Updating the
`token` property automatically updates the Authorization header.

## Testing

Run the complete test suite:

```bash
python -m pytest
```

Run a specific test file:

```bash
python -m pytest tests/test_client.py -v
```

The tests use mocked `aiohttp` responses and cover client initialization,
endpoint behavior, pagination parameters, HTTP failures, and error propagation.

## Project Structure

```text
royalapi-python/
├── pyproject.toml
├── poetry.lock
├── README.md
├── src/
│   └── royalapi/
│       ├── __init__.py       # Public RoyalApi client
│       └── errors.py         # API exception types
└── tests/
    ├── test_init.py
    └── test_client.py
```

## Compatibility

- Python: `>= 3.14`
- `aiohttp`: `>= 3.14.5, < 4.0.0`
- `requests`: `>= 2.34.2, < 3.0.0`
- Test stack: `pytest`, `pytest-asyncio`, `aioresponses`

## Contributing

Contributions are welcome. Before submitting a change:

1. Create a focused branch.
2. Keep public methods consistent with the official API resource names.
3. Add or update pytest coverage for new behavior.
4. Run the complete test suite.
5. Open a pull request with a clear description and reproducible example.

Please do not include real API credentials in commits or tests.

## License

This project’s original code is licensed under the [MIT License](LICENSE).
This license does not apply to Supercell’s games, names, trademarks, artwork,
or API data. Use of the official API remains subject to Supercell’s terms and
policies.

## Disclaimer

This project is an independent community implementation and is not affiliated
with, endorsed by, or sponsored by Supercell. Clash Royale and all related names
and assets belong to their respective owners.