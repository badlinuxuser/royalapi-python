import aiohttp
from typing import Final, Any
from types import MappingProxyType
from royalapi.errors import ClashRoyalAPIError

class RoyalApi:

    BASE_URL: Final[str] = "https://api.clashroyale.com/v1"

    def __init__(self, token: str) -> None:
        self.token = token

    @property
    def token(self) -> str:
        return self._token

    @token.setter
    def token(self, value: str) -> None:
        if not value or not isinstance(value, str):
            raise ValueError("Invalid API token.")
        self._token = value
        self._headers: dict[str, str] = {"Authorization": f"Bearer {value}"}

    @property
    def headers(self) -> MappingProxyType[str, str]:
       return MappingProxyType(self._headers)

    async def _build_params(self, local_vars: dict[str, Any]) -> dict:
       return {k: v for k, v in local_vars.items() if k != "self" and v != None}

    async def _request(self, path: str, params: None | dict = None) -> dict[Any, Any]:
       async with aiohttp.ClientSession(headers=self.headers) as session: # noqa: SIM117
           async with session.get(f"{self.BASE_URL}{path}", params=params) as resp:
               try:
                   resp.raise_for_status()
               except aiohttp.ClientResponseError as e:
                   text = await resp.text()
                   raise ClashRoyalAPIError(e.status, text, str(resp.url)) from e
               return await resp.json()

    async def clans_list(self, *,
                    name: str | None = None,
                    location_id: int | None = None,
                    min_members: int | None = None,
                    max_members: int | None = None,
                    limit: int | None = None,
                    after: str | None = None,
                    before: str | None = None
                    ) -> dict:
        params = await self._build_params(locals())
        return await self._request("/clans", params=params)

    async def clans_warlog(self,
                           clan_tag: str,
                           *,
                           limit: int | None = None,
                           after: str | None = None,
                           before: str | None = None
                           ) -> dict:
       params = await self._build_params(locals())
       return await self._request(f"/clans/%23{clan_tag}/warlog", params=params)

    async def clans_riverracelog(self,
                                 clan_tag: str,
                                 *,
                                 limit: int | None = None,
                                 after: str | None = None,
                                 before: str | None = None,
                                 ) -> dict:
        params = await self._build_params(locals())
        return await self._request(f"/clans/%23{clan_tag}/riverracelog", params=params)

    async def clans_currentwar(self, clan_tag: str) -> dict:
        return await self._request(f"/clans/%23{clan_tag}/currentwar")

    async def clans(self, clan_tag: str) -> dict:
        return await self._request(f"/clans/{clan_tag}")

    async def clans_members(self,
                            clan_tag: str,
                            *,
                            limit: int | None = None,
                            after: str | None = None,
                            before: str | None = None,
                            ) -> dict:
        params = await self._build_params(locals())
        return await self._request(f"/clans/%23{clan_tag}/members", params=params)

    async def clans_currentriverrace(self, clan_tag: str) -> dict:
        return await self._request(f"/clans/%23{clan_tag}/currentriverrace")

    async def players(self, player_tag: str) -> dict:
        return await self._request(f"/players/%23{player_tag}")

    async def players_upcomingchests(self, player_tag: str) -> dict:
        return await self._request(f"/players/%23{player_tag}/upcomingchests")

    async def players_battlelog(self, player_tag: str) -> dict:
        return await self._request(f"/players/%23{player_tag}/battlelog")

    async def cards(self,
                    *,
                    limit: int | None = None,
                    after: str | None = None,
                    before: str | None = None
                    ) -> dict:
        params = await self._build_params(locals())
        return await self._request("/cards", params=params)

    async def tournaments_list(self,
                          *,
                          name: str | None = None,
                          limit: int | None = None,
                          after: str | None = None,
                          before: str | None = None
                          ) -> dict:
        params = await self._build_params(locals())
        return await self._request("/tournaments", params=params)

    async def tournaments(self, tournament_tag: str) -> dict:
        return await self._request(f"/tournaments/%23{tournament_tag}")

    async def rankings_clans(self,
                             location_id: str,
                             *,
                             limit: int | None = None,
                             after: str | None = None,
                             before: str | None = None
                             ) -> dict:
        params = await self._build_params(locals())
        return await self._request(f"/locations/{location_id}/rankings/clans", params=params)

    async def rankings_players(self,
                               location_id: str,
                               *,
                               limit: int | None = None,
                               after: str | None = None,
                               before: str | None = None
                               ) -> dict:
        params = await self._build_params(locals())
        return await self._request(f"/locations/{location_id}/rankings/players", params=params)

    async def rankings_clanwars(self,
                                location_id: str,
                                limit: int | None = None,
                                after: str | None = None,
                                before: str | None = None
                                ) -> dict:
        params = await self._build_params(locals())
        return await self._request(f"/locations/{location_id}/rankings/clanwars", params=params)

    async def global_pathoflegends(self,
                                   season_id: str,
                                   *,
                                   limit: int | None = None,
                                   after: str | None = None,
                                   before: str | None = None
                                   ) -> dict:
        params = await self._build_params(locals())
        return await self._request(f"/locations/global/pathoflegend/{season_id}/rankings/players", params=params)

    async def seasons(self, season_id: str) -> dict:
        return await self._request(f"/locations/global/seasons/{season_id}")

    async def global_players(self,
                             season_id: str,
                             *,
                             limit: int | None = None,
                             after: str | None = None,
                             before: str | None = None
                             ) -> dict:
        params = await self._build_params(locals())
        return await self._request(f"/locations/global/seasons/{season_id}/rankings/players", params=params)

    async def seasons_list(self) -> dict:
        return await self._request("/locations/global/seasons")

    async def locations_list(self,
                        *,
                        limit: int | None = None,
                        after: str | None = None,
                        before: str | None = None
                        ) -> dict:
        params = await self._build_params(locals())
        return await self._request("/locations", params=params)

    async def seasons_v2(self) -> dict:
        return await self._request("/locations/global/seasonsV2")

    async def locations(self, location_id: str) -> dict:
        return await self._request(f"/locations/{location_id}")

    async def rankings_tournaments(self,
                                   tournament_tag: str,
                                   *,
                                   limit: int | None = None,
                                   after: str | None = None,
                                   before: str | None = None
                                   ) -> dict:
        params = await self._build_params(locals())
        return await self._request(f"/locations/global/rankings/tournaments/{tournament_tag}", params=params)

    async def pathoflegends_players(self,
                                    location_id: str,
                                    *,
                                    limit: int | None = None,
                                    after: str | None = None,
                                    before: str | None = None
                                    ) -> dict:
        params = await self._build_params(locals())
        return await self._request(f"/locations/{location_id}/pathoflegend/players", params=params)

    async def events(self) -> dict:
        return await self._request("/events")

    async def events_details(self) -> dict:
        return await self._request("/events/details")

    async def leaderboards(self,
                           leaderboard_id: int,
                           *,
                           limit: int | None = None,
                           after: str | None = None,
                           before: str | None = None
                           ) -> dict:
        params = await self._build_params(locals())
        return await self._request(f"/leaderboard/{leaderboard_id}", params=params)

    async def leaderboards_list(self) -> dict:
        return await self._request("/leaderboards")

    async def leaderboard_leagues(self,
                                  leaderboard_id: int,
                                  league_id: int,
                                  *,
                                  limit: int | None = None,
                                  after: str | None = None,
                                  before: str | None = None
                                  ) -> dict:
        params = await self._build_params(locals())
        return await self._request(f"leaderboard/{leaderboard_id}/leagues/{league_id}")

    async def globaltournaments(self) -> dict:
        return await self._request("/globaltournaments")
