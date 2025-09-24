import json
import requests
import os

from playwright.async_api import async_playwright, Page


class SessionManager:
    def __init__(self, session_path: str = None, headless: bool = False):
        self.session_path = session_path
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.requsts_session = None

    async def __aenter__(self):
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=self.headless)
        return self

    async def __aexit__(self, exc_type, exc, tb):
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

    async def load_playwright_page(self) -> Page:
        if self.page is not None:
            return self.page

        if not os.path.exists(self.session_path):
            raise FileNotFoundError(f"Session file not found: {self.session_path}")

        self.context = await self.browser.new_context(storage_state=self.session_path)
        self.page = await self.context.new_page()
        return self.page

    def load_requests_session(self) -> requests.Session:
        if self.requsts_session is not None:
            return self.requsts_session

        if not os.path.exists(self.session_path):
            raise FileNotFoundError(f"Session file not found: {self.session_path}")

        self.requsts_session = requests.Session()

        with open(self.session_path, "r") as f:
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
            self.requsts_session.cookies.set(
                cookie["name"],
                cookie["value"],
                domain=cookie.get("domain"),
                path=cookie.get("path"),
            )

        self.requsts_session.headers.update(headers)
        return self.requsts_session
