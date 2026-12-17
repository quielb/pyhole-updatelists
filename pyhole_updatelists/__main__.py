import logging
import sys


from . import settings
from .const import PIHOLE_ACTIONS
from .pihole_api import get_auth_token, deauth, update_gravity
from .pyhole_updatelists import update_lists


_LOGGER = logging.getLogger(__name__)


def main() -> int:

    settings.load_settings()
    logging.basicConfig(
        level=settings.app_config.get("LOG_LEVEL", logging.ERROR).upper()
    )

    # If PiHole API key or URL not specified then bail.
    if settings.app_config.get("PIHOLE_API_KEY", None) is None:
        _LOGGER.error("Missing Pi-Hole API key, exiting.")
        return 1
    pihole_urls = (settings.app_config.get("PIHOLE_URL") or "").split()
    if not pihole_urls:
        _LOGGER.error("Missing Pi-Hole URL, exiting.")
        return 1

    for pihole_url in pihole_urls:
        settings.app_config["PIHOLE_URL"] = pihole_url.rstrip("/")
        _LOGGER.info("Updating lists on Pi-Hole server %s", pihole_url)
        # attempt to connect to PiHole API and get an auth token
        get_auth_token()
        try:
            for element in PIHOLE_ACTIONS:
                update_lists(element_type=element)
            if settings.app_config["UPDATE_GRAVITY"]:
                update_gravity()
        finally:
            try:
                deauth()
            finally:
                settings.app_config.pop("AUTH_TOKEN", None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
