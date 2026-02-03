"""
HubSpot API Client Module

Provides a configured HubSpot client for interacting with the HubSpot API.
"""

import os
from dotenv import load_dotenv
from hubspot import HubSpot

# Load environment variables from .env file
load_dotenv()


def get_hubspot_client() -> HubSpot:
    """
    Create and return a configured HubSpot client.

    Returns:
        HubSpot: Authenticated HubSpot client instance

    Raises:
        ValueError: If HUBSPOT_ACCESS_TOKEN is not set
    """
    access_token = os.getenv("HUBSPOT_ACCESS_TOKEN")

    if not access_token:
        raise ValueError(
            "HUBSPOT_ACCESS_TOKEN environment variable is not set. "
            "Please add it to your .env file."
        )

    return HubSpot(access_token=access_token)


def test_connection() -> dict:
    """
    Test the HubSpot connection by fetching account info.

    Returns:
        dict: Account information if successful
    """
    client = get_hubspot_client()

    # Get account info using the account info API
    account_info = client.settings.users.api.get_page()

    return {
        "status": "connected",
        "message": "Successfully connected to HubSpot",
        "users_found": len(account_info.results) if account_info.results else 0
    }
