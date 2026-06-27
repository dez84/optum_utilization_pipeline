import streamlit as st
import duckdb
import pandas as pd

# Connect to our freshly populated database instance
conn = duckdb.connect('optum_analytics.db')

st.set_page_config(page_title="Optum Operational Analytics Engine", layout="wide")
st.title("🏥 Provider Utilization & Data Quality Dashboard")
st.markdown("### Executive Performance Tracker — Eden Prairie Regional Infrastructure")

st.markdown("---")

# 1. Executive Metrics Section
st.subheader("Key Performance Telemetry")
col1, col2, col3, col4 = st.columns(4)

total_claims = conn.execute("SELECT SUM(claim_volume) FROM utilization_fact").fetchone()[0]
total_spend = conn.execute("SELECT SUM(total_reimbursement) FROM utilization_fact").fetchone()[0]
avg_sla = conn.execute("SELECT AVG(avg_processing_days) FROM utilization_fact").fetchone()[0]

# Compute true data quality rate by pulling file size profiles
total_clean = conn.execute("SELECT COUNT(*) FROM utilization_fact").fetchone()[0]
total_dirty = len(pd.read_csv('data/quarantined_claims_log.csv'))
dq_rate = (total_clean / (total_clean + total_dirty)) * 100

col1.metric("Total Claims Processed", f"{total_claims:,}")
col2.metric("Total Reimbursements", f"${total_spend:,.2f}")
col3.metric("Avg Inbound Processing Speed", f"{avg_sla:.1f} Days")
col4.metric("Data Quality Accuracy Rate", f"{dq_rate:.1f}%")

st.markdown("---")

# 2. Descriptive & Aggregated Analysis Layout
st.subheader("Utilization Profiling By Provider Specialty")

specialty_trends = conn.execute("""
    SELECT p.specialty, SUM(u.claim_volume) as volume, ROUND(SUM(u.total_reimbursement), 2) as spend
    FROM utilization_fact u
    JOIN provider_dim p ON u.provider_id = p.provider_id
    GROUP BY p.specialty
    ORDER BY volume DESC
""").df()

left_chart, right_chart = st.columns(2)
with left_chart:
    st.markdown("**Claim Volume Distribution Matrix**")
    st.bar_chart(specialty_trends.set_index('specialty')['volume'])
with right_chart:
    st.markdown("**Financial Reimbursement Allocation**")
    st.bar_chart(specialty_trends.set_index('specialty')['spend'])

st.markdown("---")

# 3. Consolidated Operational Table Audit Grid
st.subheader("Auditable Master Core Registry")
master_registry = conn.execute("""
    SELECT 
        u.claim_id,
        p.provider_name,
        p.specialty,
        p.network_status,
        f.facility_name,
        u.claim_volume,
        u.total_reimbursement,
        u.avg_processing_days
    FROM utilization_fact u
    JOIN provider_dim p ON u.provider_id = p.provider_id
    JOIN facility_dim f ON u.facility_id = f.facility_id
""").df()

st.dataframe(master_registry, use_container_width=True)