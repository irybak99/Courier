from datetime import datetime
import analysis

IMAGE_HOST = "https://cdn.cloudflare.steamstatic.com"

GAME_MODES = {
    1: "All Pick",
    2: "Captains Mode",
    3: "Random Draft",
    4: "Single Draft",
    5: "All Random",
    16: "Captains Draft",
    22: "All Pick",
    23: "Turbo",
}


def hero_info(heroes: dict, hero_id) -> dict:
    """Imię i wizerunek postaci według identyfikatora."""
    hero = heroes.get(str(hero_id))
    if not hero:
        return {"name": f"Hero #{hero_id}", "img": None}
    return {"name": hero["localized_name"], "img": IMAGE_HOST + hero["img"]}


def build_top_heroes(player_heroes: list, heroes: dict, limit: int = 10) -> list:
    result = []
    for h in player_heroes:
        if h["games"] == 0:
            continue
        info = hero_info(heroes, h["hero_id"])
        result.append({
            **info,
            "games": h["games"],
            "win": h["win"],
            "winrate": analysis.winrate(h["win"], h["games"]),
        })
        if len(result) == limit:
            break
    return result


def build_recent_matches(matches: list, heroes: dict) -> list:
    result = []
    for m in matches:
        is_radiant = m["player_slot"] < 128
        won = is_radiant == m["radiant_win"]
        minutes, seconds = divmod(m["duration"], 60)

        result.append({
            **hero_info(heroes, m["hero_id"]),
            "match_id": m["match_id"],
            "won": won,
            "kda": f'{m["kills"]}/{m["deaths"]}/{m["assists"]}',
            "duration": f"{minutes}:{seconds:02d}",
            "mode": GAME_MODES.get(m["game_mode"], "Inny tryb"),
            "date": datetime.fromtimestamp(m["start_time"]).strftime("%d.%m.%Y %H:%M"),
        })
    return result