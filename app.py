from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "marketing_data_clean.csv"

st.set_page_config(
    page_title="MarketScope BI | Marketing Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Consistent visual language
NAVY = "#14213D"
TEAL = "#2A9D8F"
GOLD = "#E9C46A"
CORAL = "#E76F51"
PALETTE = [TEAL, GOLD, CORAL, "#577590", "#9B5DE5", "#F15BB5"]

st.markdown("""
<style>
    .stApp { background: linear-gradient(180deg, #f6f8fc 0%, #eef2f8 100%); }
    [data-testid="stSidebar"] { background: #14213d; }
    [data-testid="stSidebar"] * { color: #f8fafc !important; }
    .main-title { font-size: 2.25rem; font-weight: 800; color: #14213d; margin-bottom: 0; }
    .sub-title { color: #64748b; margin-top: .15rem; margin-bottom: 1.2rem; }
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e2e8f0; padding: 16px 18px;
        border-radius: 14px; box-shadow: 0 3px 12px rgba(20,33,61,.05);
    }
    div[data-testid="stMetricLabel"] { color: #64748b; }
    div[data-testid="stMetricValue"] { color: #14213d; }
    .insight {
        background: white; border-left: 5px solid #2a9d8f; padding: 14px 18px;
        border-radius: 10px; margin: 8px 0; color: #263449;
        box-shadow: 0 2px 8px rgba(20,33,61,.04);
    }
    .section-head { color: #14213d; font-weight: 750; font-size: 1.25rem; margin: 1rem 0 .35rem; }
    .small-note { color: #64748b; font-size: .82rem; }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    data = pd.read_csv(path, parse_dates=["Dt_Customer"])
    return data

@st.cache_data
def load_dictionary(path: str) -> pd.DataFrame:
    return pd.read_csv(path)

def pct(numerator, denominator):
    return (numerator / denominator * 100) if denominator else 0.0

if not DATA_FILE.exists():
    st.error("Clean dataset not found. Run `python scripts/prepare_data.py` from the project folder.")
    st.stop()

df = load_data(str(DATA_FILE))
dictionary_path = ROOT / "data" / "marketing_data_dictionary.csv"
dictionary = load_dictionary(str(dictionary_path)) if dictionary_path.exists() else pd.DataFrame()

# Sidebar filters
st.sidebar.markdown("## MarketScope BI")
st.sidebar.caption("Marketing Campaign & Customer Insights")
st.sidebar.markdown("---")
st.sidebar.markdown("### Filter the audience")

countries = sorted(df["Country"].dropna().unique().tolist())
education_values = sorted(df["Education"].dropna().unique().tolist())
marital_values = sorted(df["Marital_Status"].dropna().unique().tolist())
age_values = ["18–29", "30–39", "40–49", "50–59", "60–69", "70+", "Unknown"]

# Session-state keys make the reset control actually restore every filter.
filter_defaults = {
    "filter_countries": countries,
    "filter_education": education_values,
    "filter_marital": marital_values,
    "filter_age": age_values,
}
for key, default_values in filter_defaults.items():
    if key not in st.session_state:
        st.session_state[key] = default_values

if st.sidebar.button("↺ Reset all filters", use_container_width=True):
    for key, default_values in filter_defaults.items():
        st.session_state[key] = default_values
    st.rerun()

selected_countries = st.sidebar.multiselect("Country", countries, key="filter_countries")
selected_education = st.sidebar.multiselect("Education", education_values, key="filter_education")
selected_marital = st.sidebar.multiselect("Marital status", marital_values, key="filter_marital")
selected_age = st.sidebar.multiselect("Age group", age_values, key="filter_age")

st.sidebar.markdown("---")
st.sidebar.caption("All metrics and charts respond to the selected filters.")

filtered = df[
    df["Country"].isin(selected_countries)
    & df["Education"].isin(selected_education)
    & df["Marital_Status"].isin(selected_marital)
    & df["Age_Group"].isin(selected_age)
].copy()

# Header
st.markdown('<div class="main-title">MarketScope BI</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Marketing campaign performance • Customer behavior • Audience intelligence</div>', unsafe_allow_html=True)

if filtered.empty:
    st.warning("No customers match the selected filters. Try selecting more values in the sidebar.")
    st.stop()

# KPI calculations
n_customers = len(filtered)
responders = int(filtered["Response"].fillna(0).sum())
response_rate = pct(responders, n_customers)
campaign5_rate = pct(int(filtered["AcceptedCmp5"].fillna(0).sum()), n_customers)
response_delta_pp = response_rate - campaign5_rate
total_spending = float(filtered["Total_Spending"].sum())
avg_spending = float(filtered["Total_Spending"].mean())
campaign_acceptances = int(filtered["Total_Campaign_Accepted"].sum())
avg_purchases = float(filtered["Total_Purchases"].mean())

st.markdown('<div class="section-head">Executive overview</div>', unsafe_allow_html=True)
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Customers", f"{n_customers:,}")
k2.metric("Last campaign response", f"{response_rate:.1f}%", f"{response_delta_pp:+.1f} pp vs Campaign 5")
k3.metric("Customer spending", f"{total_spending:,.0f}", help="Sum of the six product spending fields in the source dataset.")
k4.metric("Avg. spend / customer", f"{avg_spending:,.1f}")
k5.metric("Past campaign acceptances", f"{campaign_acceptances:,}")

st.caption("Spending represents recorded customer spend across product categories over the dataset's stated two-year window. It is not advertising revenue or campaign ROI.")

# Campaign performance
st.markdown('<div class="section-head">Campaign performance</div>', unsafe_allow_html=True)
campaign_map = {
    "Campaign 1": "AcceptedCmp1",
    "Campaign 2": "AcceptedCmp2",
    "Campaign 3": "AcceptedCmp3",
    "Campaign 4": "AcceptedCmp4",
    "Campaign 5": "AcceptedCmp5",
    "Last campaign": "Response",
}
campaign_rows = []
for label, col in campaign_map.items():
    accepted = int(filtered[col].fillna(0).sum())
    campaign_rows.append({"Campaign": label, "Accepted": accepted, "Response rate (%)": pct(accepted, n_customers)})
campaign_df = pd.DataFrame(campaign_rows)

left, right = st.columns([1.15, 1])
with left:
    fig_campaign = px.bar(
        campaign_df, x="Campaign", y="Response rate (%)", text="Response rate (%)",
        color="Campaign", color_discrete_sequence=PALETTE,
        title="Acceptance rate by campaign"
    )
    fig_campaign.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
    fig_campaign.update_layout(showlegend=False, yaxis_title="Customers accepting (%)", xaxis_title="", margin=dict(t=55,b=10))
    st.plotly_chart(fig_campaign, use_container_width=True)
with right:
    fig_accept = px.pie(
        campaign_df, names="Campaign", values="Accepted",
        hole=.58, color_discrete_sequence=PALETTE, title="Accepted offers across campaigns"
    )
    fig_accept.update_layout(margin=dict(t=55,b=10), legend_title="")
    st.plotly_chart(fig_accept, use_container_width=True)

# Channel and product analysis
st.markdown('<div class="section-head">Customer purchasing behavior</div>', unsafe_allow_html=True)
channel_cols = {
    "Website": "NumWebPurchases",
    "Store": "NumStorePurchases",
    "Catalog": "NumCatalogPurchases",
    "Discount deals": "NumDealsPurchases",
}
channel_df = pd.DataFrame([
    {"Channel": name, "Purchases": int(filtered[col].fillna(0).sum())}
    for name, col in channel_cols.items()
])
spend_cols = {
    "Wines": "MntWines", "Meat": "MntMeatProducts", "Fish": "MntFishProducts",
    "Fruits": "MntFruits", "Sweets": "MntSweetProducts", "Gold products": "MntGoldProds",
}
product_df = pd.DataFrame([
    {"Product category": name, "Spending": float(filtered[col].fillna(0).sum())}
    for name, col in spend_cols.items()
]).sort_values("Spending", ascending=False)

c1, c2 = st.columns(2)
with c1:
    fig_channel = px.bar(channel_df, x="Channel", y="Purchases", color="Channel",
                         color_discrete_sequence=PALETTE, title="Purchases by channel")
    fig_channel.update_layout(showlegend=False, xaxis_title="", yaxis_title="Purchase count", margin=dict(t=55,b=10))
    st.plotly_chart(fig_channel, use_container_width=True)
with c2:
    fig_product = px.bar(product_df, x="Product category", y="Spending", color="Product category",
                         color_discrete_sequence=PALETTE, title="Spending by product category")
    fig_product.update_layout(showlegend=False, xaxis_title="", yaxis_title="Recorded spend", margin=dict(t=55,b=10))
    st.plotly_chart(fig_product, use_container_width=True)

# Relationship / segmentation
st.markdown('<div class="section-head">Audience segmentation</div>', unsafe_allow_html=True)
s1, s2 = st.columns(2)
with s1:
    segment = filtered.groupby("Age_Group", observed=False).agg(
        Customers=("ID", "count"),
        Responders=("Response", "sum")
    ).reset_index()
    segment["Response rate (%)"] = segment.apply(lambda r: pct(r["Responders"], r["Customers"]), axis=1)
    fig_age = px.bar(segment, x="Age_Group", y="Response rate (%)", color="Age_Group",
                     color_discrete_sequence=PALETTE, title="Campaign response by age group")
    fig_age.update_layout(showlegend=False, xaxis_title="Age group", yaxis_title="Response rate (%)", margin=dict(t=55,b=10))
    st.plotly_chart(fig_age, use_container_width=True)
with s2:
    fig_income = px.scatter(
        filtered, x="Income", y="Total_Spending", color="Response",
        size="Total_Purchases", hover_data=["ID", "Country", "Education", "Age_Group"],
        color_discrete_map={0: "#577590", 1: CORAL},
        title="Income vs. customer spending",
        labels={"Income": "Household income", "Total_Spending": "Total product spending", "Response": "Responded"}
    )
    fig_income.update_layout(margin=dict(t=55,b=10), legend_title="Last campaign")
    st.plotly_chart(fig_income, use_container_width=True)

# Automated insights
st.markdown('<div class="section-head">Automated business insights</div>', unsafe_allow_html=True)
best_campaign = campaign_df.sort_values("Response rate (%)", ascending=False).iloc[0]
best_channel = channel_df.sort_values("Purchases", ascending=False).iloc[0]
best_product = product_df.iloc[0]
best_age = segment.sort_values("Response rate (%)", ascending=False).iloc[0]
insights = [
    f"<b>Campaign leader:</b> {best_campaign['Campaign']} has the highest acceptance rate in the selected audience ({best_campaign['Response rate (%)']:.1f}%).",
    f"<b>Most-used purchase channel:</b> {best_channel['Channel']} accounts for the largest recorded purchase count ({best_channel['Purchases']:,}).",
    f"<b>Top spending category:</b> {best_product['Product category']} leads recorded product spending ({best_product['Spending']:,.0f}).",
    f"<b>Age segment:</b> {best_age['Age_Group']} has the highest observed response rate ({best_age['Response rate (%)']:.1f}%); interpret small segments cautiously.",
]
for item in insights:
    st.markdown(f'<div class="insight">{item}</div>', unsafe_allow_html=True)

# Download filtered data
st.markdown('<div class="section-head">Export filtered audience</div>', unsafe_allow_html=True)
csv_bytes = filtered.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    "⬇ Download filtered data (CSV)",
    data=csv_bytes,
    file_name="marketscope_filtered_marketing_data.csv",
    mime="text/csv",
    use_container_width=False,
)

with st.expander("Data notes & definitions"):
    st.write(
        "- `Response` indicates acceptance of the last campaign.\n"
        "- `AcceptedCmp1` to `AcceptedCmp5` indicate acceptance of the five previous campaigns.\n"
        "- Product spending fields are source-reported amounts over the last two years.\n"
        "- `Age` is calculated using 2014 as the reference year to align with this historical dataset.\n"
        "- Income missing values and the single implausible high income value are handled in the preparation script.\n"
        "- No advertising cost, impressions, clicks, or campaign revenue fields are supplied; therefore advertising ROI is not calculated."
    )
    if not dictionary.empty:
        st.dataframe(dictionary, use_container_width=True, hide_index=True)

st.markdown("---")
st.markdown('<div class="small-note">MarketScope BI • Built with Streamlit, Pandas and Plotly • Marketing analytics, not causal attribution.</div>', unsafe_allow_html=True)
