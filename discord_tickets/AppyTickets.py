import logging
import os
from playwright.async_api import async_playwright
from discord_tickets.AppyParser import AppyParser
from discord_tickets.SessionManager import load_session
from discord_tickets.AppyConfig import SERVER_ID

logger = logging.getLogger(__name__)


class AppyTickets:
    appy_parser = AppyParser()

    @staticmethod
    async def manual_login(save_path: str):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context()
            page = await context.new_page()
            try:
                await page.goto("https://appy.bot/login?callbackUrl=/dashboard")
                logger.info("Please log in to your Discord account account.")

                await page.wait_for_url("https://appy.bot/dashboard", timeout=300_000)
                logger.info("Login successful")

                os.makedirs(os.path.dirname(save_path), exist_ok=True)
                await context.storage_state(path=save_path)
                logger.info(f"Appy session saved to {save_path}")
                return {"output_path": save_path}

            except Exception as e:
                logger.error(f"Manual login failed: {e}")
                return {"error": "Manual login was unsuccessful + " + str(e)}
            finally:
                await browser.close()

    @staticmethod
    async def dump_tickets(session_path: str, server_id: str, headless: bool = True):
        page = await load_session(session_path, headless=headless)
        response_handled = {"flag": False}
        ticket_ids = []

        async def handle_overview_response(response):
            
