import json
import requests
import os

from playwright.async_api import async_playwright, Page


async def load_playwright_session(session_path: str, headless: bool = False) -> Page:

    if not os.path.exists(session_path):
        raise FileNotFoundError(f"Session file not found: {session_path}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)
        context = await browser.new_context(storage_state=session_path)
        page = await context.new_page()
        return page


def load_requests_session(session_path: str) -> requests.Session:
    if not os.path.exists(session_path):
        raise FileNotFoundError(f"Session file not found: {session_path}")

    session = requests.Session()

    with open(session_path, "r") as f:
        session_data = json.load(f)

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Content-Type": "application/json",
        "authority": "appy.bot",
    }
    cookies = session_data.get("cookies", [])

    for cookie in cookies:
        session.cookies.set(
            cookie["name"],
            cookie["value"],
            domain=cookie.get("domain"),
            path=cookie.get("path"),
        )

    session.headers.update(headers)
    return session


if __name__ == "__main__":
    requests_session = load_requests_session("sessions/appy_session.json")
    response = requests_session.get(
        "https://appy.bot/dashboard/958043578490314752/tickets/transcripts/1454529/view"
    )
    print(response.status_code)
