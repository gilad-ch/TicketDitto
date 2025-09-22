from playwright.async_api import async_playwright, Page
import os


async def load_session(session_path: str, headless: bool = False) -> Page:

    if not os.path.exists(session_path):
        raise FileNotFoundError(f"Session file not found: {session_path}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)
        context = await browser.new_context(storage_state=session_path)
        page = await context.new_page()
        return page
