import re
import httpx

BASE_URL = "https://api.opendota.com/api"
STEAM64_OFFSET = 76561197960265728


class OpenDotaError(Exception):
    """Nasz błąd: podczas nawiązywania połączenia z OpenDota wystąpił problem."""


async def _get(path: str):
    """Jedyne miejsce, w którym wysyłamy żądanie do API."""
    async with httpx.AsyncClient(timeout=10) as client:
        try:
            response = await client.get(f"{BASE_URL}{path}")
        except httpx.RequestError:
            raise OpenDotaError("Nie udało się połączyć z OpenDota")

    if response.status_code != 200:
        raise OpenDotaError(f"Serwis OpenDota zwrócił błąd {response.status_code}")

    return response.json()


async def get_player(account_id: int):
    return await _get(f"/players/{account_id}")


async def get_winloss(account_id: int):
    return await _get(f"/players/{account_id}/wl")


def parse_account_id(query: str) -> int | None:
    """Wyodrębnia z tekstu identyfikator – na przykład „123456789” – lub link do profilu."""
    match = re.search(r"\d+", query)
    if not match:
        return None
    number = int(match.group())
    if number > STEAM64_OFFSET:  # To jest identyfikator Steam64; przekonwertujmy go na identyfikator znajomego (Friend ID).
        number -= STEAM64_OFFSET
    return number

_heroes_cache: dict | None = None

async def get_heroes():
    """Referencja do obiektu typu „hero”. Pobieramy raz i przechowujemy w pamięci."""
    global _heroes_cache
    if _heroes_cache is None:
        _heroes_cache = await _get("/constants/heroes")
    return _heroes_cache


async def get_player_heroes(account_id: int):
    return await _get(f"/players/{account_id}/heroes")


async def get_recent_matches(account_id: int):
    return await _get(f"/players/{account_id}/recentMatches")