from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

import opendota
import asyncio
import services

app = FastAPI()
templates = Jinja2Templates(directory="templates")


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(request, "index.html", {})


@app.get("/search")
async def search(request: Request, query: str):
    account_id = opendota.parse_account_id(query)

    if account_id is None:
        return templates.TemplateResponse(
            request, "index.html",
            {"error": "W żądaniu nie znaleziono identyfikatora. Wprowadź liczbę lub link."},
            status_code=400,
        )

    return RedirectResponse(url=f"/profile/{account_id}", status_code=303)


@app.get("/profile/{account_id}")
async def profile(request: Request, account_id: int):
    try:
        player, wl, player_heroes, recent, heroes = await asyncio.gather(
            opendota.get_player(account_id),
            opendota.get_winloss(account_id),
            opendota.get_player_heroes(account_id),
            opendota.get_recent_matches(account_id),
            opendota.get_heroes(),
        )
    except opendota.OpenDotaError as e:
        return templates.TemplateResponse(
            request, "index.html", {"error": str(e)}, status_code=502
        )

    if not player.get("profile"):
        return templates.TemplateResponse(
            request, "index.html",
            {"error": "Nie znaleziono gracza lub profil jest prywatny."},
            status_code=404,
        )

    total = wl["win"] + wl["lose"]
    winrate = round(wl["win"] / total * 100, 1) if total else 0

    return templates.TemplateResponse(
        request,
        "profile.html",
        {
            "name": player["profile"]["personaname"],
            "avatar": player["profile"].get("avatarfull"),
            "win": wl["win"],
            "lose": wl["lose"],
            "winrate": winrate,
            "top_heroes": services.build_top_heroes(player_heroes, heroes),
            "matches": services.build_recent_matches(recent, heroes),
        },
    )