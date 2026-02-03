"""
HubSpot Analytics Dashboard

A Streamlit dashboard for analyzing HubSpot companies, deals, and line items.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

from data_fetcher import fetch_all_data
from data_analysis import get_full_analysis


# Page configuration
st.set_page_config(
    page_title="HubSpot Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)


@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_data():
    """Load and analyze HubSpot data with caching."""
    raw_data = fetch_all_data()
    return get_full_analysis(raw_data)


def format_currency(value):
    """Format value as currency."""
    if pd.isna(value) or value == 0:
        return "$0"
    return f"${value:,.0f}"


def format_number(value):
    """Format value as number with commas."""
    if pd.isna(value):
        return "0"
    return f"{value:,.0f}"


def render_kpi_metrics(deal_metrics, company_metrics, line_item_metrics):
    """Render KPI metrics at the top of the dashboard."""
    st.header("Key Metrics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Deals",
            value=format_number(deal_metrics["total_deals"])
        )
        st.metric(
            label="Total Deal Value",
            value=format_currency(deal_metrics["total_value"])
        )

    with col2:
        st.metric(
            label="Average Deal Value",
            value=format_currency(deal_metrics["average_deal_value"])
        )
        st.metric(
            label="Total Companies",
            value=format_number(company_metrics["total_companies"])
        )

    with col3:
        st.metric(
            label="Companies with Deals",
            value=format_number(company_metrics["companies_with_deals"])
        )
        st.metric(
            label="Total Line Items",
            value=format_number(line_item_metrics["total_line_items"])
        )

    with col4:
        st.metric(
            label="Line Item Revenue",
            value=format_currency(line_item_metrics["total_revenue"])
        )
        st.metric(
            label="Avg Line Item Price",
            value=format_currency(line_item_metrics["average_price"])
        )


def render_arr_over_time(arr_data):
    """Render ARR over time chart."""
    st.header("Annual Recurring Revenue (ARR)")

    if arr_data.empty:
        st.info("No ARR data available. Ensure you have Closed - Won deals with start_date, end_date, and line items with billing_frequency.")
        return

    # Current ARR (latest month)
    current_arr = arr_data["arr"].iloc[-1] if not arr_data.empty else 0

    col1, col2 = st.columns([1, 3])

    with col1:
        st.metric(
            label="Current ARR",
            value=format_currency(current_arr)
        )

        # ARR growth if we have enough data
        if len(arr_data) >= 2:
            previous_arr = arr_data["arr"].iloc[-2]
            if previous_arr > 0:
                growth = ((current_arr - previous_arr) / previous_arr) * 100
                st.metric(
                    label="MoM Growth",
                    value=f"{growth:+.1f}%"
                )

    with col2:
        fig = px.area(
            arr_data,
            x="month",
            y="arr",
            title="ARR Over Time",
            labels={"month": "Month", "arr": "ARR ($)"}
        )
        fig.update_layout(
            height=400,
            xaxis_tickangle=-45,
            hovermode="x unified"
        )
        fig.update_traces(
            fill="tozeroy",
            line=dict(width=2),
            hovertemplate="ARR: $%{y:,.0f}<extra></extra>"
        )
        st.plotly_chart(fig, use_container_width=True)


def render_deal_pipeline(pipeline_analysis, deal_metrics):
    """Render deal pipeline visualization."""
    st.header("Deal Pipeline")

    col1, col2 = st.columns(2)

    with col1:
        if not pipeline_analysis.empty:
            fig = px.funnel(
                pipeline_analysis,
                x="deal_count",
                y="stage",
                title="Deals by Stage"
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No pipeline data available")

    with col2:
        if deal_metrics["value_by_stage"]:
            stages = list(deal_metrics["value_by_stage"].keys())
            values = list(deal_metrics["value_by_stage"].values())

            fig = px.bar(
                x=stages,
                y=values,
                title="Deal Value by Stage",
                labels={"x": "Stage", "y": "Value ($)"}
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No deal value data available")


def render_deal_trends(deal_trends):
    """Render deal trends over time."""
    st.header("Deal Trends Over Time")

    if deal_trends.empty:
        st.info("No trend data available")
        return

    col1, col2 = st.columns(2)

    with col1:
        fig = px.line(
            deal_trends,
            x="month",
            y="deal_count",
            title="Monthly Deal Count",
            markers=True
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            deal_trends,
            x="month",
            y="total_value",
            title="Monthly Deal Value"
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)


def render_company_analysis(company_metrics, companies_df):
    """Render company analysis section."""
    st.header("Company Analysis")

    col1, col2 = st.columns(2)

    with col1:
        if company_metrics["companies_by_industry"]:
            industries = list(company_metrics["companies_by_industry"].keys())[:10]
            counts = [company_metrics["companies_by_industry"][i] for i in industries]

            fig = px.pie(
                values=counts,
                names=industries,
                title="Companies by Industry (Top 10)"
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No industry data available")

    with col2:
        if company_metrics["revenue_by_industry"]:
            # Filter out None/NaN values and sort
            revenue_data = {k: v for k, v in company_metrics["revenue_by_industry"].items()
                          if pd.notna(v) and v > 0}
            if revenue_data:
                sorted_data = dict(sorted(revenue_data.items(), key=lambda x: x[1], reverse=True)[:10])

                fig = px.bar(
                    x=list(sorted_data.keys()),
                    y=list(sorted_data.values()),
                    title="Revenue by Industry (Top 10)",
                    labels={"x": "Industry", "y": "Revenue ($)"}
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No revenue data available")
        else:
            st.info("No revenue data available")


def render_line_items_analysis(line_item_metrics, deals_with_line_items):
    """Render line items analysis section."""
    st.header("Product/Line Item Analysis")

    col1, col2 = st.columns(2)

    with col1:
        if line_item_metrics["top_products"]:
            products = list(line_item_metrics["top_products"].keys())
            values = list(line_item_metrics["top_products"].values())

            fig = px.bar(
                x=values,
                y=products,
                orientation="h",
                title="Top Products by Revenue",
                labels={"x": "Revenue ($)", "y": "Product"}
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No product data available")

    with col2:
        if not deals_with_line_items.empty and "quantity" in deals_with_line_items.columns:
            # Products by quantity sold
            if "name" in deals_with_line_items.columns:
                qty_by_product = deals_with_line_items.groupby("name")["quantity"].sum().nlargest(10)

                fig = px.pie(
                    values=qty_by_product.values,
                    names=qty_by_product.index,
                    title="Products by Quantity Sold (Top 10)"
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No product quantity data available")
        else:
            st.info("No line item data available")


def render_deals_table(deals_with_companies):
    """Render deals data table."""
    st.header("Deals Overview")

    if deals_with_companies.empty:
        st.info("No deals data available")
        return

    # Select columns to display
    display_cols = ["dealname", "amount", "dealstage", "pipeline", "closedate"]
    if "company_name" in deals_with_companies.columns:
        display_cols.insert(1, "company_name")

    display_cols = [c for c in display_cols if c in deals_with_companies.columns]

    if display_cols:
        display_df = deals_with_companies[display_cols].copy()

        # Format columns
        if "amount" in display_df.columns:
            display_df["amount"] = display_df["amount"].apply(
                lambda x: format_currency(x) if pd.notna(x) else ""
            )
        if "closedate" in display_df.columns:
            display_df["closedate"] = pd.to_datetime(display_df["closedate"]).dt.strftime("%Y-%m-%d")

        # Rename columns for display
        column_names = {
            "dealname": "Deal Name",
            "company_name": "Company",
            "amount": "Amount",
            "dealstage": "Stage",
            "pipeline": "Pipeline",
            "closedate": "Close Date"
        }
        display_df = display_df.rename(columns=column_names)

        st.dataframe(display_df, use_container_width=True, height=400)


def render_data_export(analysis):
    """Render data export section."""
    st.header("Export Data")

    col1, col2, col3 = st.columns(3)

    with col1:
        if not analysis["prepared_data"]["companies"].empty:
            csv = analysis["prepared_data"]["companies"].to_csv(index=False)
            st.download_button(
                label="Download Companies CSV",
                data=csv,
                file_name="hubspot_companies.csv",
                mime="text/csv"
            )

    with col2:
        if not analysis["prepared_data"]["deals"].empty:
            csv = analysis["prepared_data"]["deals"].to_csv(index=False)
            st.download_button(
                label="Download Deals CSV",
                data=csv,
                file_name="hubspot_deals.csv",
                mime="text/csv"
            )

    with col3:
        if not analysis["prepared_data"]["line_items"].empty:
            csv = analysis["prepared_data"]["line_items"].to_csv(index=False)
            st.download_button(
                label="Download Line Items CSV",
                data=csv,
                file_name="hubspot_line_items.csv",
                mime="text/csv"
            )


def main():
    st.title("HubSpot Analytics Dashboard")
    st.markdown("Analyze your companies, deals, and line items data")

    # Sidebar
    with st.sidebar:
        st.header("Controls")

        if st.button("Refresh Data"):
            st.cache_data.clear()
            st.rerun()

        st.markdown("---")
        st.markdown("**Last Updated**")
        st.markdown(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    # Load data
    with st.spinner("Loading HubSpot data..."):
        try:
            analysis = load_data()
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            st.info("Please check your HubSpot API credentials in the .env file.")
            return

    # Render dashboard sections
    render_kpi_metrics(
        analysis["deal_metrics"],
        analysis["company_metrics"],
        analysis["line_item_metrics"]
    )

    st.markdown("---")
    render_arr_over_time(analysis["arr_over_time"])

    st.markdown("---")
    render_deal_pipeline(
        analysis["pipeline_analysis"],
        analysis["deal_metrics"]
    )

    st.markdown("---")
    render_deal_trends(analysis["deal_trends"])

    st.markdown("---")
    render_company_analysis(
        analysis["company_metrics"],
        analysis["prepared_data"]["companies"]
    )

    st.markdown("---")
    render_line_items_analysis(
        analysis["line_item_metrics"],
        analysis["deals_with_line_items"]
    )

    st.markdown("---")
    render_deals_table(analysis["deals_with_companies"])

    st.markdown("---")
    render_data_export(analysis)


if __name__ == "__main__":
    main()
