import httpx
from fastapi import Request
from fastapi.templating import Jinja2Templates
from fastapi import FastAPI, HTTPException
templates = Jinja2Templates(directory="templates")
app = FastAPI()

BASE_URL = "https://api.opendota.com/api"


@app.get("/")
async def home():
    return {"message": "Hello, Dota!"}


@app.get("/player/{account_id}")
async def get_player(account_id: int):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/players/{account_id}")

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="OpenDota is not answering")

    return response.json()
@app.get("/profile/{account_id}")
async def profile(request: Request, account_id: int):
    async with httpx.AsyncClient() as client:
        player = (await client.get(f"{BASE_URL}/players/{account_id}")).json()
        wl = (await client.get(f"{BASE_URL}/players/{account_id}/wl")).json()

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