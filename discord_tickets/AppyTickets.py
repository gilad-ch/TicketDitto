import logging
import os
import json
import time
import asyncio
from playwright.async_api import async_playwright
import requests
from AppyParser import AppyParser
from SessionManager import SessionManager
from AppyConfig import SERVER_ID

logger = logging.getLogger(__name__)


class AppyTickets:
    appy_parser = AppyParser()

    @staticmethod
    async def onboard_session(save_path: str):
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
    def _get_ticket_ids(
        session_manager: SessionManager, server_id: str, max_pages: int = 100
    ):
        session = session_manager.load_requests_session()
        ticket_ids = []
        page = 1
        url = "https://appy.bot/api/trpc/ticket.getPaginated"
        while True and (max_pages is None or page <= max_pages):
            input_data = {
                "0": {
                    "json": {
                        "guildId": server_id,
                        "status": ["CLOSED"],
                        "page": page,
                    }
                }
            }

            params = {"batch": "1", "input": json.dumps(input_data)}

            try:
                print(f"Fetching tickets from page {page}...")
                response = session.get(url, params=params)
                response.raise_for_status()
                data = response.json()

                batch_ticket_ids = AppyTickets.appy_parser.get_ticket_ids(data)
                if not batch_ticket_ids:
                    logger.info("No tickets found.")
                    return ticket_ids

                ticket_ids.extend(batch_ticket_ids)
                page += 1
                time.sleep(0.5)

            except requests.exceptions.HTTPError as e:
                print(f"HTTP Error: {e}")
                if e.response.status_code == 429:
                    print("Rate limited! Waiting longer...")
                    time.sleep(20)
                else:
                    break
            except Exception as e:
                print(f"An error occurred: {e}")
            except json.JSONDecodeError:
                print("Failed to decode JSON from the response.")
                print("Response text:", response.text)

    @staticmethod
    async def _fetch_ticket(
        session_manager: SessionManager, ticket_id: str, server_id: str
    ):
        page = await session_manager.load_playwright_page()
        url = f"https://appy.bot/dashboard/{server_id}/tickets/transcripts/{ticket_id}/view"
        try:
            await page.goto(url)
            # sleep 10 seconds
            await asyncio.sleep(10)

        except Exception as e:
            print(f"An error occurred: {e}")


async def main():
    session_path = "sessions/appy_session.json"

    async with SessionManager(
        session_path=session_path, headless=False
    ) as session_manager:

        ticket_ids = AppyTickets._get_ticket_ids(session_manager, SERVER_ID)
        print(f"Found {len(ticket_ids)} tickets.")

        for ticket_id in ticket_ids:
            print(f"Fetching ticket {ticket_id}...")
            await AppyTickets._fetch_ticket(session_manager, ticket_id, SERVER_ID)
            time.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
