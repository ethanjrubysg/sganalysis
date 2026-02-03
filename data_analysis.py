"""
Data Analysis Module

Combines and analyzes HubSpot data for companies, deals, and line items.
"""

import pandas as pd
import numpy as np
from typing import Optional


def prepare_dataframes(data: dict) -> dict:
    """
    Clean and prepare dataframes for analysis.

    Args:
        data: Dictionary containing raw dataframes

    Returns:
        Dictionary containing cleaned dataframes
    """
    companies = data["companies"].copy() if not data["companies"].empty else pd.DataFrame()
    deals = data["deals"].copy() if not data["deals"].empty else pd.DataFrame()
    line_items = data["line_items"].copy() if not data["line_items"].empty else pd.DataFrame()
    deal_companies = data["deal_companies"].copy() if not data["deal_companies"].empty else pd.DataFrame()
    deal_line_items = data["deal_line_items"].copy() if not data["deal_line_items"].empty else pd.DataFrame()

    # Convert numeric columns
    if not companies.empty:
        for col in ["numberofemployees", "annualrevenue"]:
            if col in companies.columns:
                companies[col] = pd.to_numeric(companies[col], errors="coerce")

    if not deals.empty:
        for col in ["amount", "hs_deal_stage_probability"]:
            if col in deals.columns:
                deals[col] = pd.to_numeric(deals[col], errors="coerce")

        # Convert date columns
        for col in ["closedate", "createdate", "hs_lastmodifieddate", "start_date", "end_date"]:
            if col in deals.columns:
                deals[col] = pd.to_datetime(deals[col], errors="coerce")

    if not line_items.empty:
        for col in ["price", "quantity", "amount", "discount"]:
            if col in line_items.columns:
                line_items[col] = pd.to_numeric(line_items[col], errors="coerce")

    return {
        "companies": companies,
        "deals": deals,
        "line_items": line_items,
        "deal_companies": deal_companies,
        "deal_line_items": deal_line_items
    }


def create_deals_with_companies(data: dict) -> pd.DataFrame:
    """
    Join deals with their associated companies.

    Returns:
        DataFrame with deal information and associated company details
    """
    deals = data["deals"]
    companies = data["companies"]
    deal_companies = data["deal_companies"]

    if deals.empty or deal_companies.empty:
        return deals

    # Merge deals with associations
    merged = deals.merge(
        deal_companies,
        left_on="id",
        right_on="deal_id",
        how="left"
    )

    # Merge with company details
    if not companies.empty:
        company_cols = ["id", "name", "industry", "annualrevenue", "numberofemployees"]
        company_cols = [c for c in company_cols if c in companies.columns]

        merged = merged.merge(
            companies[company_cols],
            left_on="company_id",
            right_on="id",
            how="left",
            suffixes=("", "_company")
        )
        if "name_company" in merged.columns:
            merged = merged.rename(columns={"name_company": "company_name"})

    return merged


def create_deals_with_line_items(data: dict) -> pd.DataFrame:
    """
    Join deals with their associated line items.

    Returns:
        DataFrame with deal information and associated line item details
    """
    deals = data["deals"]
    line_items = data["line_items"]
    deal_line_items = data["deal_line_items"]

    if deals.empty or deal_line_items.empty:
        return pd.DataFrame()

    # Merge line items with associations
    merged = deal_line_items.merge(
        line_items,
        left_on="line_item_id",
        right_on="id",
        how="left"
    )

    # Merge with deal details
    deal_cols = ["id", "dealname", "dealstage", "pipeline", "closedate", "amount"]
    deal_cols = [c for c in deal_cols if c in deals.columns]

    merged = merged.merge(
        deals[deal_cols],
        left_on="deal_id",
        right_on="id",
        how="left",
        suffixes=("", "_deal")
    )

    return merged


def calculate_deal_metrics(data: dict) -> dict:
    """
    Calculate key metrics for deals.

    Returns:
        Dictionary with deal metrics
    """
    deals = data["deals"]

    if deals.empty:
        return {
            "total_deals": 0,
            "total_value": 0,
            "average_deal_value": 0,
            "deals_by_stage": {},
            "value_by_stage": {}
        }

    total_deals = len(deals)
    total_value = deals["amount"].sum() if "amount" in deals.columns else 0
    avg_value = deals["amount"].mean() if "amount" in deals.columns else 0

    # Deals by stage
    deals_by_stage = {}
    value_by_stage = {}
    if "dealstage" in deals.columns:
        deals_by_stage = deals["dealstage"].value_counts().to_dict()
        if "amount" in deals.columns:
            value_by_stage = deals.groupby("dealstage")["amount"].sum().to_dict()

    return {
        "total_deals": total_deals,
        "total_value": total_value,
        "average_deal_value": avg_value,
        "deals_by_stage": deals_by_stage,
        "value_by_stage": value_by_stage
    }


def calculate_company_metrics(data: dict) -> dict:
    """
    Calculate key metrics for companies.

    Returns:
        Dictionary with company metrics
    """
    companies = data["companies"]
    deal_companies = data["deal_companies"]
    deals = data["deals"]

    if companies.empty:
        return {
            "total_companies": 0,
            "companies_with_deals": 0,
            "companies_by_industry": {},
            "revenue_by_industry": {}
        }

    total_companies = len(companies)

    # Companies with deals
    companies_with_deals = 0
    if not deal_companies.empty:
        companies_with_deals = deal_companies["company_id"].nunique()

    # By industry
    companies_by_industry = {}
    revenue_by_industry = {}
    if "industry" in companies.columns:
        companies_by_industry = companies["industry"].value_counts().to_dict()
        if "annualrevenue" in companies.columns:
            revenue_by_industry = companies.groupby("industry")["annualrevenue"].sum().to_dict()

    return {
        "total_companies": total_companies,
        "companies_with_deals": companies_with_deals,
        "companies_by_industry": companies_by_industry,
        "revenue_by_industry": revenue_by_industry
    }


def calculate_line_item_metrics(data: dict) -> dict:
    """
    Calculate key metrics for line items.

    Returns:
        Dictionary with line item metrics
    """
    line_items = data["line_items"]

    if line_items.empty:
        return {
            "total_line_items": 0,
            "total_revenue": 0,
            "average_price": 0,
            "top_products": {}
        }

    total_items = len(line_items)
    total_revenue = line_items["amount"].sum() if "amount" in line_items.columns else 0
    avg_price = line_items["price"].mean() if "price" in line_items.columns else 0

    # Top products by revenue
    top_products = {}
    if "name" in line_items.columns and "amount" in line_items.columns:
        top_products = line_items.groupby("name")["amount"].sum().nlargest(10).to_dict()

    return {
        "total_line_items": total_items,
        "total_revenue": total_revenue,
        "average_price": avg_price,
        "top_products": top_products
    }


def get_deal_trends(data: dict) -> pd.DataFrame:
    """
    Calculate deal trends over time.

    Returns:
        DataFrame with monthly deal counts and values
    """
    deals = data["deals"]

    if deals.empty or "createdate" not in deals.columns:
        return pd.DataFrame()

    deals_with_date = deals.dropna(subset=["createdate"]).copy()
    deals_with_date["month"] = deals_with_date["createdate"].dt.to_period("M")

    trends = deals_with_date.groupby("month").agg({
        "id": "count",
        "amount": "sum"
    }).reset_index()

    trends.columns = ["month", "deal_count", "total_value"]
    trends["month"] = trends["month"].astype(str)

    return trends


def get_pipeline_analysis(data: dict) -> pd.DataFrame:
    """
    Analyze deal pipeline stages.

    Returns:
        DataFrame with pipeline stage analysis
    """
    deals = data["deals"]

    if deals.empty or "dealstage" not in deals.columns:
        return pd.DataFrame()

    pipeline = deals.groupby("dealstage").agg({
        "id": "count",
        "amount": ["sum", "mean"]
    }).reset_index()

    pipeline.columns = ["stage", "deal_count", "total_value", "avg_value"]

    return pipeline


def get_billing_frequency_multiplier(frequency: str) -> float:
    """
    Get the multiplier to annualize an amount based on billing frequency.

    Args:
        frequency: The billing frequency string (e.g., 'monthly', 'quarterly', 'annually')

    Returns:
        Multiplier to convert to annual value
    """
    if pd.isna(frequency):
        return 1.0  # Default to annual if not specified

    frequency_lower = str(frequency).lower().strip()

    multipliers = {
        "monthly": 12.0,
        "quarterly": 4.0,
        "semiannually": 2.0,
        "semi-annually": 2.0,
        "annually": 1.0,
        "yearly": 1.0,
        "one-time": 0.0,  # One-time doesn't contribute to ARR
        "onetime": 0.0,
    }

    return multipliers.get(frequency_lower, 1.0)


def calculate_arr_over_time(data: dict) -> pd.DataFrame:
    """
    Calculate ARR (Annual Recurring Revenue) over time.

    ARR is the annualized value of line items on Closed - Won deals.
    Line items contribute to ARR in months where the last day of the month
    is between the deal's start_date and end_date.

    Args:
        data: Prepared data dictionary

    Returns:
        DataFrame with month and ARR columns
    """
    deals = data["deals"]
    line_items = data["line_items"]
    deal_line_items = data["deal_line_items"]

    # Check for required data
    if deals.empty or line_items.empty or deal_line_items.empty:
        return pd.DataFrame(columns=["month", "arr"])

    # Filter for Closed - Won deals only
    closed_won_deals = deals[deals["dealstage"].str.lower().str.contains("closed.*won|closedwon", na=False, regex=True)].copy()

    if closed_won_deals.empty:
        # Try exact match
        closed_won_deals = deals[deals["dealstage"] == "closedwon"].copy()

    if closed_won_deals.empty:
        return pd.DataFrame(columns=["month", "arr"])

    # Filter for deals with valid date ranges
    closed_won_deals = closed_won_deals.dropna(subset=["start_date", "end_date"])

    if closed_won_deals.empty:
        return pd.DataFrame(columns=["month", "arr"])

    # Merge line items with their deal associations
    line_items_with_deals = deal_line_items.merge(
        line_items,
        left_on="line_item_id",
        right_on="id",
        how="inner"
    )

    # Merge with closed won deals
    line_items_with_deals = line_items_with_deals.merge(
        closed_won_deals[["id", "start_date", "end_date"]],
        left_on="deal_id",
        right_on="id",
        how="inner",
        suffixes=("", "_deal")
    )

    if line_items_with_deals.empty:
        return pd.DataFrame(columns=["month", "arr"])

    # Calculate annualized amount for each line item
    line_items_with_deals["annualized_amount"] = line_items_with_deals.apply(
        lambda row: pd.to_numeric(row.get("amount", 0), errors="coerce") *
                    get_billing_frequency_multiplier(row.get("billing_frequency")),
        axis=1
    )

    # Get date range for analysis
    min_date = line_items_with_deals["start_date"].min()
    max_date = line_items_with_deals["end_date"].max()

    if pd.isna(min_date) or pd.isna(max_date):
        return pd.DataFrame(columns=["month", "arr"])

    # Generate all months in the range
    months = pd.date_range(start=min_date.replace(day=1), end=max_date, freq="ME")

    # Calculate ARR for each month
    arr_data = []
    for month_end in months:
        # Find line items where month_end is between start_date and end_date
        active_items = line_items_with_deals[
            (line_items_with_deals["start_date"] <= month_end) &
            (line_items_with_deals["end_date"] >= month_end)
        ]

        total_arr = active_items["annualized_amount"].sum()
        arr_data.append({
            "month": month_end.strftime("%Y-%m"),
            "arr": total_arr
        })

    return pd.DataFrame(arr_data)


def get_full_analysis(data: dict) -> dict:
    """
    Perform full analysis on HubSpot data.

    Args:
        data: Raw data dictionary from fetch_all_data()

    Returns:
        Dictionary with all analysis results
    """
    # Prepare data
    prepared = prepare_dataframes(data)

    return {
        "prepared_data": prepared,
        "deal_metrics": calculate_deal_metrics(prepared),
        "company_metrics": calculate_company_metrics(prepared),
        "line_item_metrics": calculate_line_item_metrics(prepared),
        "deals_with_companies": create_deals_with_companies(prepared),
        "deals_with_line_items": create_deals_with_line_items(prepared),
        "deal_trends": get_deal_trends(prepared),
        "pipeline_analysis": get_pipeline_analysis(prepared),
        "arr_over_time": calculate_arr_over_time(prepared)
    }
