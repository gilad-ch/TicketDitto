import json
import logging
import os

logger = logging.getLogger(__name__)

PATH_TO_TICKETS = [0, "result", "data", "json", "tickets"]


def safe_get(data: dict | list, keys: list, default=None, optinal=False):
    current = data
    for i, key in enumerate(keys):
        if isinstance(current, dict):
            if key not in current:
                if not optinal:
                    logging.error(
                        f"Failed at key '{key}' (index {i}): Key '{key}' not found in {current}"
                    )
                return default
            current = current.get(key, default)
        elif isinstance(current, list):
            try:
                key = int(key)
                current = current[key]
            except (ValueError, IndexError):
                if not optinal:
                    logging.error(
                        f"Failed at index '{key}' (index {i}): Invalid index or out of range in {current}"
                    )
                return default
        else:
            if not optinal:
                logging.error(
                    f"Failed at key '{key}' (index {i}): Expected a dictionary or list but got {type(current)}"
                )
            return default
    return current


class AppyParser:

    @staticmethod
    def get_ticket_ids(response_data):
        tickets = safe_get(response_data, PATH_TO_TICKETS, default=[], optinal=False)
        return [
            safe_get(ticket, ["id"], default=None, optinal=False)
            for ticket in tickets
            if ticket
        ]
