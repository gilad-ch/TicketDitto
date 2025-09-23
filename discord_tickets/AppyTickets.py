import logging
import os
import json
import time
from playwright.async_api import async_playwright
import requests
from AppyParser import AppyParser
from SessionManager import load_requests_session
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
    def _get_ticket_ids(session_path: str, server_id: str, max_pages: int = 100):
        session = load_requests_session(session_path)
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


if __name__ == "__main__":
    tickets = AppyTickets._get_ticket_ids("sessions/appy_session.json", str(SERVER_ID))
    print(tickets)
