"""
HubSpot Data Fetcher Module

Fetches companies, deals, and line items from HubSpot API.
"""

import pandas as pd
from typing import Optional
from hubspot.crm.companies import ApiException as CompaniesApiException
from hubspot.crm.deals import ApiException as DealsApiException
from hubspot.crm.line_items import ApiException as LineItemsApiException

from hubspot_client import get_hubspot_client


def fetch_all_pages(api_call, limit: int = 100) -> list:
    """
    Fetch all pages of results from a HubSpot API endpoint.

    Args:
        api_call: Function that takes 'after' and 'limit' parameters
        limit: Number of records per page

    Returns:
        List of all results
    """
    results = []
    after = None

    while True:
        response = api_call(limit=limit, after=after)
        results.extend(response.results)

        if not response.paging or not response.paging.next:
            break
        after = response.paging.next.after

    return results


def fetch_companies(properties: Optional[list] = None) -> pd.DataFrame:
    """
    Fetch all companies from HubSpot.

    Args:
        properties: List of properties to fetch. If None, fetches default properties.

    Returns:
        DataFrame with company data
    """
    client = get_hubspot_client()

    if properties is None:
        properties = [
            "name", "domain", "industry", "city", "state", "country",
            "numberofemployees", "annualrevenue", "lifecyclestage",
            "createdate", "hs_lastmodifieddate", "hubspot_owner_id"
        ]

    def api_call(limit, after):
        return client.crm.companies.basic_api.get_page(
            limit=limit,
            after=after,
            properties=properties
        )

    results = fetch_all_pages(api_call)

    if not results:
        return pd.DataFrame()

    records = []
    for company in results:
        record = {"id": company.id}
        record.update(company.properties)
        records.append(record)

    return pd.DataFrame(records)


def fetch_deals(properties: Optional[list] = None) -> pd.DataFrame:
    """
    Fetch all deals from HubSpot.

    Args:
        properties: List of properties to fetch. If None, fetches default properties.

    Returns:
        DataFrame with deal data
    """
    client = get_hubspot_client()

    if properties is None:
        properties = [
            "dealname", "amount", "dealstage", "pipeline",
            "closedate", "createdate", "hs_lastmodifieddate",
            "hubspot_owner_id", "hs_deal_stage_probability",
            "start_date", "end_date"
        ]

    def api_call(limit, after):
        return client.crm.deals.basic_api.get_page(
            limit=limit,
            after=after,
            properties=properties
        )

    results = fetch_all_pages(api_call)

    if not results:
        return pd.DataFrame()

    records = []
    for deal in results:
        record = {"id": deal.id}
        record.update(deal.properties)
        records.append(record)

    return pd.DataFrame(records)


def fetch_line_items(properties: Optional[list] = None) -> pd.DataFrame:
    """
    Fetch all line items from HubSpot.

    Args:
        properties: List of properties to fetch. If None, fetches default properties.

    Returns:
        DataFrame with line item data
    """
    client = get_hubspot_client()

    if properties is None:
        properties = [
            "name", "description", "price", "quantity", "amount",
            "discount", "hs_product_id", "hs_sku",
            "createdate", "hs_lastmodifieddate", "billing_frequency"
        ]

    def api_call(limit, after):
        return client.crm.line_items.basic_api.get_page(
            limit=limit,
            after=after,
            properties=properties
        )

    results = fetch_all_pages(api_call)

    if not results:
        return pd.DataFrame()

    records = []
    for item in results:
        record = {"id": item.id}
        record.update(item.properties)
        records.append(record)

    return pd.DataFrame(records)


def fetch_deal_to_company_associations() -> pd.DataFrame:
    """
    Fetch associations between deals and companies.

    Returns:
        DataFrame with deal_id and company_id columns
    """
    client = get_hubspot_client()

    # First get all deals
    def api_call(limit, after):
        return client.crm.deals.basic_api.get_page(
            limit=limit,
            after=after,
            associations=["companies"]
        )

    results = fetch_all_pages(api_call)

    associations = []
    for deal in results:
        if deal.associations and "companies" in deal.associations:
            for company in deal.associations["companies"].results:
                associations.append({
                    "deal_id": deal.id,
                    "company_id": company.id
                })

    return pd.DataFrame(associations)


def fetch_deal_to_line_item_associations() -> pd.DataFrame:
    """
    Fetch associations between deals and line items.

    Returns:
        DataFrame with deal_id and line_item_id columns
    """
    client = get_hubspot_client()

    # First get all deals with line item associations
    def api_call(limit, after):
        return client.crm.deals.basic_api.get_page(
            limit=limit,
            after=after,
            associations=["line_items"]
        )

    results = fetch_all_pages(api_call)

    associations = []
    for deal in results:
        if deal.associations and "line_items" in deal.associations:
            for line_item in deal.associations["line_items"].results:
                associations.append({
                    "deal_id": deal.id,
                    "line_item_id": line_item.id
                })

    return pd.DataFrame(associations)


def fetch_all_data() -> dict:
    """
    Fetch all data from HubSpot: companies, deals, line items, and associations.

    Returns:
        Dictionary containing all DataFrames
    """
    print("Fetching companies...")
    companies = fetch_companies()
    print(f"  Found {len(companies)} companies")

    print("Fetching deals...")
    deals = fetch_deals()
    print(f"  Found {len(deals)} deals")

    print("Fetching line items...")
    line_items = fetch_line_items()
    print(f"  Found {len(line_items)} line items")

    print("Fetching deal-company associations...")
    deal_companies = fetch_deal_to_company_associations()
    print(f"  Found {len(deal_companies)} associations")

    print("Fetching deal-line item associations...")
    deal_line_items = fetch_deal_to_line_item_associations()
    print(f"  Found {len(deal_line_items)} associations")

    return {
        "companies": companies,
        "deals": deals,
        "line_items": line_items,
        "deal_companies": deal_companies,
        "deal_line_items": deal_line_items
    }


if __name__ == "__main__":
    # Test fetching data
    data = fetch_all_data()
    for name, df in data.items():
        print(f"\n{name}: {len(df)} records")
        if not df.empty:
            print(df.head())
