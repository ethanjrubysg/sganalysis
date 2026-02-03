#!/usr/bin/env python3
"""
Test script to verify HubSpot connection.
"""

from hubspot_client import get_hubspot_client


def main():
    print("Testing HubSpot connection...")
    print("-" * 40)

    try:
        client = get_hubspot_client()

        # Test by fetching contacts (limited to 1 to minimize API usage)
        contacts_response = client.crm.contacts.basic_api.get_page(limit=1)

        print("Connection successful!")
        print(f"Total contacts accessible: {contacts_response.total or 'N/A'}")

        if contacts_response.results:
            print(f"Sample contact ID: {contacts_response.results[0].id}")

        print("-" * 40)
        print("Your HubSpot account is connected and ready to use.")

    except Exception as e:
        print(f"Connection failed: {e}")
        print("\nPlease check:")
        print("1. Your HUBSPOT_ACCESS_TOKEN in .env is correct")
        print("2. The token has the required scopes/permissions")
        print("3. Your network connection is working")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
