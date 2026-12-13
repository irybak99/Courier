from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

import opendota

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
        player = await opendota.get_player(account_id)
        wl = await opendota.get_winloss(account_id)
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
            "win": wl["win"],
            "lose": wl["lose"],
            "winrate": winrate,
        },
    )