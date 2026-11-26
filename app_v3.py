import os
import pandas as pd
import plotly.express as px
import streamlit as st
from google.cloud import bigquery

PROJECT_ID = os.getenv("GCP_PROJECT", "storepulse-dev")
DATASET_ID = "storepulse_curated_expanded"
LOCATION = os.getenv("BQ_LOCATION", "asia-south1")

TABLES = {
    "profitability": "monthly_store_profitability",
    "pca": "store_pca_results_12m",
    "clusters": "store_cluster_results_12m",
    "evaluation": "profit_model_evaluation",
    "predictions": "store_profit_predictions",
    "recommendations": "store_ai_recommendations",
    "store_actions": "store_profitability_actions",
}

st.set_page_config(page_title="StorePulse Analytics V2", page_icon="📊", layout="wide")
st.title("StorePulse Analytics")
st.caption("Store profitability · PCA segmentation · Predictive analytics · Gemini recommendations")

@st.cache_resource
def get_client():
    return bigquery.Client(project=PROJECT_ID)

@st.cache_data(ttl=300)
def load_table(key):
    sql = f"SELECT * FROM `{PROJECT_ID}.{DATASET_ID}.{TABLES[key]}`"
    return get_client().query(sql, location=LOCATION).to_dataframe()

def fmt(value):
    return "—" if pd.isna(value) else f"{value:,.0f}"

try:
    with st.spinner("Loading StorePulse data from BigQuery..."):
        profitability = load_table("profitability")
        pca = load_table("pca")
        clusters = load_table("clusters")
        evaluation = load_table("evaluation")
        predictions = load_table("predictions")
        recommendations = load_table("recommendations")
        actions = load_table("store_actions")
except Exception as exc:
    st.error("Unable to load one or more BigQuery tables.")
    st.exception(exc)
    st.info("Verify Cloud Shell authentication, table existence, and BigQuery permissions.")
    st.stop()

if profitability.empty:
    st.warning("Monthly profitability table is empty.")
    st.stop()

profitability["month_start"] = pd.to_datetime(profitability["month_start"], errors="coerce")
numeric_cols = [
    "total_orders", "total_revenue", "total_delivery_cost", "active_days",
    "monthly_rent", "monthly_staff_cost", "monthly_utilities",
    "total_monthly_fixed_cost", "total_operating_cost",
    "estimated_store_profit", "contribution_margin_pct",
]
for col in numeric_cols:
    if col in profitability:
        profitability[col] = pd.to_numeric(profitability[col], errors="coerce")

if not predictions.empty:
    predictions["forecast_month"] = pd.to_datetime(predictions["forecast_month"], errors="coerce")
    for col in ["last_actual_profit", "predicted_profit"]:
        predictions[col] = pd.to_numeric(predictions[col], errors="coerce")

st.sidebar.header("Filters")
all_cities = sorted(profitability["city"].dropna().astype(str).unique())
cities = st.sidebar.multiselect("City", all_cities, default=all_cities)
min_date = profitability["month_start"].min().date()
max_date = profitability["month_start"].max().date()
date_range = st.sidebar.date_input("Month range", value=(min_date, max_date),
                                   min_value=min_date, max_value=max_date)
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

df = profitability[
    profitability["city"].astype(str).isin(cities)
    & profitability["month_start"].dt.date.between(start_date, end_date)
].copy()
if df.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

latest_month = df["month_start"].max()
latest = df[df["month_start"] == latest_month]
latest_revenue = latest["total_revenue"].sum()
latest_profit = latest["estimated_store_profit"].sum()
latest_margin = latest_profit / latest_revenue * 100 if latest_revenue else 0

st.subheader("Executive overview")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Revenue", fmt(df["total_revenue"].sum()))
c2.metric("Estimated profit", fmt(df["estimated_store_profit"].sum()))
c3.metric("Orders", fmt(df["total_orders"].sum()))
c4.metric("Latest month profit", fmt(latest_profit))
c5.metric("Latest month margin", f"{latest_margin:.1f}%")
st.caption(f"{df['store_id'].nunique()} stores · {df['month_start'].nunique()} months · Latest actual month: {latest_month:%B %Y}")

overview, stores_tab, segmentation, forecast, ai_tab, model_tab, financial_tab, turnaround_tab, command_center_tab = st.tabs([

        "Overview",
        "Store performance",
        "PCA & clusters",
        "Profit predictions",
        "Gemini AI",
        "Model evaluation",
        "Financial Intelligence",
        "Store Turnaround",
    "Turnaround Command Center"
])

with overview:
    monthly = df.groupby("month_start", as_index=False).agg(
        revenue=("total_revenue", "sum"),
        profit=("estimated_store_profit", "sum"),
        operating_cost=("total_operating_cost", "sum"),
    ).sort_values("month_start")
    a, b = st.columns(2)
    a.plotly_chart(px.line(monthly, x="month_start", y="revenue", markers=True,
                           title="Monthly revenue trend"), use_container_width=True)
    fig = px.bar(monthly, x="month_start", y="profit", title="Monthly estimated profit")
    fig.add_hline(y=0, line_dash="dash")
    b.plotly_chart(fig, use_container_width=True)
    city_data = df.groupby("city", as_index=False).agg(
        revenue=("total_revenue", "sum"), profit=("estimated_store_profit", "sum")
    ).sort_values("profit")
    fig = px.bar(city_data, x="city", y="profit", color="profit", title="Estimated profit by city")
    fig.add_hline(y=0, line_dash="dash")
    st.plotly_chart(fig, use_container_width=True)

with stores_tab:
    summary = df.groupby(["store_id", "city"], as_index=False).agg(
        revenue=("total_revenue", "sum"),
        estimated_profit=("estimated_store_profit", "sum"),
        orders=("total_orders", "sum"),
        operating_cost=("total_operating_cost", "sum"),
    )
    summary["profit_margin_pct"] = summary["estimated_profit"] / summary["revenue"].replace(0, pd.NA) * 100
    summary = summary.sort_values("estimated_profit")
    st.dataframe(summary, use_container_width=True, hide_index=True)
    fig = px.bar(summary, x="store_id", y="estimated_profit", color="estimated_profit",
                 hover_data=["city", "revenue", "orders", "profit_margin_pct"],
                 title="Store profitability ranking")
    fig.add_hline(y=0, line_dash="dash")
    st.plotly_chart(fig, use_container_width=True)
    store_id = st.selectbox("Store drill-down", sorted(summary["store_id"].unique()))
    detail = df[df["store_id"] == store_id].sort_values("month_start")
    st.dataframe(detail, use_container_width=True, hide_index=True)

with segmentation:
    if not pca.empty and {"store_id", "PC1", "PC2"}.issubset(pca.columns):
        plot_df = pca.copy()
        if not clusters.empty and {"store_id", "cluster_id"}.issubset(clusters.columns):
            plot_df = plot_df.merge(clusters[["store_id", "cluster_id"]].drop_duplicates("store_id"),
                                    on="store_id", how="left")
            plot_df["cluster_id"] = plot_df["cluster_id"].astype(str)
            color = "cluster_id"
        else:
            color = None
        st.plotly_chart(px.scatter(plot_df, x="PC1", y="PC2", color=color,
                                   hover_name="store_id", hover_data=["city"],
                                   title="PCA store segmentation"), use_container_width=True)
        if not clusters.empty:
            st.subheader("K-means cluster assignments")
            st.dataframe(clusters, use_container_width=True, hide_index=True)
    else:
        st.warning("PCA table is missing expected columns: store_id, PC1, PC2.")

with forecast:
    if predictions.empty:
        st.warning("No prediction records found.")
    else:
        pred = predictions.copy()
        st.caption(f"Forecast month: {pred['forecast_month'].dropna().max():%B %Y}")
        x, y, z = st.columns(3)
        x.metric("Stores forecast", str(pred["store_id"].nunique()))
        y.metric("Total predicted profit", fmt(pred["predicted_profit"].sum()))
        z.metric("Predicted loss stores", str((pred["predicted_profit"] < 0).sum()))
        fig = px.bar(pred.sort_values("predicted_profit"), x="store_id", y="predicted_profit",
                     color="predicted_status", hover_data=["city", "last_actual_profit", "model_status"],
                     title="Next-month predicted profit by store")
        fig.add_hline(y=0, line_dash="dash")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(pred, use_container_width=True, hide_index=True)

with ai_tab:
    if recommendations.empty:
        st.warning("No Gemini recommendations found.")
    else:
        recs = recommendations.sort_values("created_at", ascending=False) if "created_at" in recommendations else recommendations
        latest_rec = recs.iloc[0]
        st.caption(f"Model: {latest_rec.get('model_name', 'N/A')} · Forecast: {latest_rec.get('forecast_month', 'N/A')}")
        text = latest_rec.get("recommendation_text", "")
        if pd.notna(text) and str(text).strip():
            st.markdown(str(text))
        else:
            st.info("Recommendation text is empty.")
        with st.expander("Recommendation history"):
            st.dataframe(recs, use_container_width=True, hide_index=True)

with model_tab:
    if evaluation.empty:
        st.warning("No model evaluation records found.")
    else:
        eval_df = evaluation.sort_values("evaluated_at", ascending=False) if "evaluated_at" in evaluation else evaluation
        st.dataframe(eval_df, use_container_width=True, hide_index=True)
        result = eval_df.iloc[0]
        st.metric("Model status", str(result.get("model_status", "N/A")))
        if result.get("model_status") == "BEATS_BASELINE":
            st.success("The model outperformed the configured baseline on the recorded holdout evaluation.")
        else:
            st.warning("The model did not report that it beats the baseline. Treat predictions cautiously.")
        st.caption("Evaluation metrics describe a historical holdout test and do not guarantee future accuracy.")


with financial_tab:
    st.subheader("Store Financial Intelligence")
    st.caption("Break-even analysis and order-growth scenario simulation")

    required = [
        "store_id", "city", "month_start", "total_orders",
        "total_revenue", "total_delivery_cost",
        "total_monthly_fixed_cost", "estimated_store_profit"
    ]

    missing = [c for c in required if c not in df.columns]

    if missing:
        st.error(f"Missing required columns: {missing}")
    else:
        latest_month = df["month_start"].max()
        fin = df[df["month_start"] == latest_month].copy()

        # Derive fixed costs if the pre-calculated field is unavailable.
        if "total_monthly_fixed_cost" not in fin.columns:
            fin["total_monthly_fixed_cost"] = (
                fin["monthly_rent"]
                + fin["monthly_staff_cost"]
                + fin["monthly_utilities"]
            )

        fin["variable_cost_rate"] = (
            fin["total_delivery_cost"]
            / fin["total_revenue"].replace(0, float("nan"))
        )

        fin["break_even_revenue"] = (
            fin["total_monthly_fixed_cost"]
            / (1 - fin["variable_cost_rate"])
        ).where(fin["variable_cost_rate"] < 1)

        fin["fixed_cost_per_order"] = (
            fin["total_monthly_fixed_cost"]
            / fin["total_orders"].replace(0, float("nan"))
        )

        revenue = fin["total_revenue"].sum()
        delivery = fin["total_delivery_cost"].sum()
        fixed = fin["total_monthly_fixed_cost"].sum()
        profit = fin["estimated_store_profit"].sum()

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Revenue", f"₹{revenue:,.0f}")
        c2.metric("Fixed costs", f"₹{fixed:,.0f}")
        c3.metric("Delivery costs", f"₹{delivery:,.0f}")
        c4.metric("Estimated profit", f"₹{profit:,.0f}")

        st.caption(f"Latest selected month: {latest_month:%B %Y}")

        st.markdown("### Store break-even analysis")

        fin["break_even_gap"] = (
            fin["break_even_revenue"] - fin["total_revenue"]
        )

        st.dataframe(
            fin[[
                "store_id", "city", "total_orders",
                "total_revenue", "total_monthly_fixed_cost",
                "total_delivery_cost", "estimated_store_profit",
                "break_even_revenue", "break_even_gap"
            ]].sort_values("estimated_store_profit"),
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Order-growth scenario simulator")

        growth = st.select_slider(
            "Assumed order growth",
            options=[0, 5, 10, 15, 20, 25, 30],
            value=10,
            format_func=lambda x: f"{x}%"
        )

        factor = 1 + growth / 100

        fin["scenario_revenue"] = fin["total_revenue"] * factor
        fin["scenario_delivery_cost"] = fin["total_delivery_cost"] * factor
        fin["scenario_profit"] = (
            fin["scenario_revenue"]
            - fin["scenario_delivery_cost"]
            - fin["total_monthly_fixed_cost"]
        )
        fin["profit_change"] = (
            fin["scenario_profit"] - fin["estimated_store_profit"]
        )

        scenario_profit = fin["scenario_profit"].sum()

        a, b, c = st.columns(3)
        a.metric("Scenario profit", f"₹{scenario_profit:,.0f}")
        b.metric("Profit improvement", f"₹{scenario_profit-profit:,.0f}")
        c.metric("Order growth", f"{growth}%")

        st.plotly_chart(
            px.bar(
                fin.sort_values("scenario_profit"),
                x="store_id",
                y="scenario_profit",
                color="scenario_profit",
                title=f"Store profit under {growth}% order-growth scenario"
            ).add_hline(y=0, line_dash="dash"),
            use_container_width=True
        )

        st.markdown("### Fixed-cost absorption")

        fin["fixed_cost_absorption_pct"] = (
            fin["total_monthly_fixed_cost"]
            / fin["total_revenue"].replace(0, float("nan"))
        ) * 100

        st.dataframe(
            fin[[
                "store_id", "city", "total_orders",
                "fixed_cost_per_order",
                "fixed_cost_absorption_pct",
                "estimated_store_profit", "scenario_profit"
            ]].sort_values("fixed_cost_absorption_pct", ascending=False),
            use_container_width=True,
            hide_index=True
        )

        st.info(
            "Scenario assumptions: revenue and delivery costs increase "
            "proportionally with orders; monthly fixed costs remain constant. "
            "Other costs and capacity constraints are not modeled. "
            "This is an illustrative sensitivity analysis using synthetic data."
        )


with turnaround_tab:
    st.subheader("Store Turnaround & Profitability Actions")
    st.caption(
        "Phase 9 recommendations based on store profitability, "
        "break-even gaps and illustrative improvement scenarios."
    )

    if actions.empty:
        st.warning("No store turnaround records were found.")
    else:
        action_df = actions.copy()

        # Convert numeric fields safely
        for col in [
            "estimated_store_profit",
            "break_even_revenue_gap",
            "additional_orders_to_break_even",
            "best_scenario_profit",
            "actual_profit_margin_pct",
            "total_revenue"
        ]:
            if col in action_df.columns:
                action_df[col] = pd.to_numeric(
                    action_df[col], errors="coerce"
                )

        if "turnaround_category" in action_df.columns:
            category_counts = (
                action_df["turnaround_category"]
                .fillna("Unclassified")
                .value_counts()
            )
        else:
            category_counts = pd.Series(dtype="int64")

        total_stores = len(action_df)
        structural = int(category_counts.get("STRUCTURAL COST REVIEW", 0))
        high_potential = int(category_counts.get("HIGH TURNAROUND POTENTIAL", 0))
        margin_improvement = int(category_counts.get("MARGIN IMPROVEMENT", 0))

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Stores analysed", total_stores)
        k2.metric("Structural cost review", structural)
        k3.metric("High turnaround potential", high_potential)
        k4.metric("Margin improvement", margin_improvement)

        st.markdown("### Turnaround category distribution")
        if not category_counts.empty:
            category_df = category_counts.rename_axis(
                "Turnaround category"
            ).reset_index(name="Number of stores")
            st.bar_chart(
                category_df.set_index("Turnaround category")
            )

        st.markdown("### Store-level action plan")

        preferred = [
            "store_id",
            "city",
            "estimated_store_profit",
            "break_even_revenue_gap",
            "additional_orders_to_break_even",
            "actual_profit_margin_pct",
            "best_scenario_profit",
            "turnaround_category",
            "recommended_action"
        ]
        display_cols = [
            col for col in preferred if col in action_df.columns
        ]

        if "estimated_store_profit" in action_df.columns:
            action_df = action_df.sort_values(
                "estimated_store_profit", ascending=True
            )

        st.dataframe(
            action_df[display_cols],
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Recommended actions by store")

        if {"store_id", "recommended_action"}.issubset(action_df.columns):
            for _, row in action_df.iterrows():
                store = row.get("store_id", "Unknown store")
                city = row.get("city", "")
                category = row.get("turnaround_category", "Unclassified")
                recommendation = row.get(
                    "recommended_action", "Review store performance"
                )
                with st.expander(f"{store} | {city} | {category}"):
                    st.write(recommendation)

        csv_data = action_df.to_csv(index=False).encode("utf-8")
        # STOREPULSE_PHASE12_EXECUTION_TRACKER
        st.divider()
        st.subheader("Store Turnaround Execution Tracker")
        st.caption("Track owners, intervention progress and actual impact.")

        tracker_table = (
            "storepulse-dev.storepulse_curated_expanded."
            "store_turnaround_updates"
        )

        tracker_client = get_client()

        tracker_client.query(f"""
            CREATE TABLE IF NOT EXISTS `{tracker_table}` (
                store_id STRING NOT NULL,
                owner STRING,
                status STRING,
                target_date DATE,
                progress_pct FLOAT64,
                actual_profit_improvement FLOAT64,
                notes STRING,
                updated_at TIMESTAMP
            )
        """, location=LOCATION).result()

        tracker_stores = sorted(
            action_df["store_id"].dropna().astype(str).unique()
        )

        if tracker_stores:
            with st.form("phase12_execution_form"):
                selected_store = st.selectbox("Select store", tracker_stores)
                owner = st.text_input("Action owner")
                status = st.selectbox(
                    "Intervention status",
                    ["Not Started", "In Progress", "Completed", "Blocked"]
                )
                target_date = st.date_input("Target completion date")
                progress = st.slider("Progress (%)", 0, 100, 0, 5)
                actual_impact = st.number_input(
                    "Actual profit improvement (₹)", min_value=0.0, value=0.0,
                    step=1000.0
                )
                notes = st.text_area("Management notes")
                save_update = st.form_submit_button("Save execution update")

            if save_update:
                sql = f"""
                MERGE `{tracker_table}` T
                USING (
                    SELECT
                        @store_id AS store_id,
                        @owner AS owner,
                        @status AS status,
                        @target_date AS target_date,
                        @progress AS progress_pct,
                        @impact AS actual_profit_improvement,
                        @notes AS notes
                ) S
                ON T.store_id = S.store_id
                WHEN MATCHED THEN UPDATE SET
                    owner = S.owner,
                    status = S.status,
                    target_date = S.target_date,
                    progress_pct = S.progress_pct,
                    actual_profit_improvement = S.actual_profit_improvement,
                    notes = S.notes,
                    updated_at = CURRENT_TIMESTAMP()
                WHEN NOT MATCHED THEN INSERT (
                    store_id, owner, status, target_date, progress_pct,
                    actual_profit_improvement, notes, updated_at
                )
                VALUES (
                    S.store_id, S.owner, S.status, S.target_date, S.progress_pct,
                    S.actual_profit_improvement, S.notes, CURRENT_TIMESTAMP()
                )
                """

                params = [
                    bigquery.ScalarQueryParameter("store_id", "STRING", selected_store),
                    bigquery.ScalarQueryParameter("owner", "STRING", owner),
                    bigquery.ScalarQueryParameter("status", "STRING", status),
                    bigquery.ScalarQueryParameter("target_date", "DATE", target_date),
                    bigquery.ScalarQueryParameter("progress", "FLOAT64", float(progress)),
                    bigquery.ScalarQueryParameter("impact", "FLOAT64", float(actual_impact)),
                    bigquery.ScalarQueryParameter("notes", "STRING", notes)
                ]

                try:
                    config = bigquery.QueryJobConfig(query_parameters=params)
                    tracker_client.query(
                        sql, job_config=config, location=LOCATION
                    ).result()
                    st.success(f"Saved execution update for {selected_store}.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Unable to save update: {exc}")

        st.markdown("### Saved execution records")

        saved_updates = tracker_client.query(f"""
            SELECT *
            FROM `{tracker_table}`
            ORDER BY updated_at DESC
        """, location=LOCATION).to_dataframe()

        if saved_updates.empty:
            st.info("No execution updates saved yet.")
        else:
            st.dataframe(saved_updates, width="stretch", hide_index=True)
            st.download_button(
                "Download execution tracker",
                data=saved_updates.to_csv(index=False).encode("utf-8"),
                file_name="storepulse_execution_tracker.csv",
                mime="text/csv",
                key="phase12_tracker_download"
            )

        st.download_button(
            "Download Store Turnaround Action Plan",
            data=csv_data,
            file_name="store_profitability_action_plan.csv",
            mime="text/csv"
        )

        st.info(
            "These recommendations are generated from the available "
            "profitability data. They are decision-support suggestions, "
            "not proof of operational causes."
        )

st.divider()
st.caption("StorePulse Analytics V2 · BigQuery-backed · Synthetic-data demonstration. Estimated profit excludes expenses not represented in source data.")


# ============================================================
# PHASE 11 - TURNAROUND COMMAND CENTER
# ============================================================

with command_center_tab:
    st.subheader("Store Turnaround Command Center")
    st.caption(
        "Management view of recovery priorities, financial scenarios "
        "and recommended store interventions."
    )

    try:
        sql = """
            SELECT *
            FROM `storepulse-dev.storepulse_curated_expanded.store_turnaround_execution`
            ORDER BY estimated_store_profit ASC
        """

        cc = get_client().query(sql, location=LOCATION).to_dataframe()

        if cc.empty:
            st.warning("No turnaround execution records found.")
        else:
            numeric_columns = [
                "estimated_store_profit",
                "profit_with_10pct_order_growth",
                "profit_with_20pct_order_growth",
                "profit_with_30pct_order_growth",
                "profit_with_5pct_fixed_cost_reduction",
                "profit_with_combined_improvement"
            ]

            for col in numeric_columns:
                if col in cc.columns:
                    cc[col] = pd.to_numeric(cc[col], errors="coerce")

            priority_options = ["All"] + sorted(
                cc["priority"].dropna().astype(str).unique().tolist()
            )

            selected = st.selectbox(
                "Priority filter",
                priority_options,
                key="phase11_priority"
            )

            view = cc.copy()

            if selected != "All":
                view = view[view["priority"].astype(str) == selected]

            critical = int(view["priority"].astype(str).str.startswith("P1").sum())
            improvement = int(view["priority"].astype(str).str.startswith("P2").sum())
            monitor = int(view["priority"].astype(str).str.startswith("P3").sum())

            current_profit = view["estimated_store_profit"].sum()

            a, b, c, d = st.columns(4)
            a.metric("Stores analysed", len(view))
            b.metric("Critical stores", critical)
            c.metric("Improvement stores", improvement)
            d.metric("Monitor stores", monitor)

            st.metric("Current estimated profit", f"₹{current_profit:,.0f}")

            if "profit_with_combined_improvement" in view.columns:
                combined = view["profit_with_combined_improvement"].sum()
                st.metric(
                    "Combined scenario profit",
                    f"₹{combined:,.0f}",
                    delta=f"₹{combined-current_profit:,.0f}"
                )

            st.markdown("### Store recovery ranking")

            display_cols = [
                col for col in [
                    "store_id", "city", "estimated_store_profit",
                    "priority", "recommended_action", "owner",
                    "target_days", "status"
                ] if col in view.columns
            ]

            st.dataframe(
                view[display_cols],
                use_container_width=True,
                hide_index=True
            )

            st.markdown("### Scenario comparison")

            scenario_map = {
                "Current profit": "estimated_store_profit",
                "10% order growth": "profit_with_10pct_order_growth",
                "20% order growth": "profit_with_20pct_order_growth",
                "30% order growth": "profit_with_30pct_order_growth",
                "5% fixed-cost reduction": "profit_with_5pct_fixed_cost_reduction",
                "Combined improvement": "profit_with_combined_improvement"
            }

            available = {
                label: col for label, col in scenario_map.items()
                if col in view.columns
            }

            if available:
                choice = st.selectbox(
                    "Choose scenario",
                    list(available.keys()),
                    key="phase11_scenario"
                )

                chart_col = available[choice]
                chart_data = view[["store_id", chart_col]].dropna()

                if not chart_data.empty:
                    fig = px.bar(
                        chart_data,
                        x="store_id",
                        y=chart_col,
                        title=choice,
                        color=chart_col,
                        color_continuous_midpoint=0
                    )
                    fig.add_hline(y=0, line_dash="dash")
                    st.plotly_chart(fig, use_container_width=True)

            st.markdown("### Recommended interventions")

            if "recommended_action" in view.columns:
                for _, row in view.head(20).iterrows():
                    with st.expander(
                        f"{row.get('store_id', 'Store')} | "
                        f"{row.get('city', '')} | {row.get('priority', '')}"
                    ):
                        st.write(row["recommended_action"])
                        st.write(
                            "Current estimated profit: "
                            f"₹{row['estimated_store_profit']:,.2f}"
                        )

            st.download_button(
                "Download execution plan",
                data=view.to_csv(index=False).encode("utf-8"),
                file_name="storepulse_turnaround_execution.csv",
                mime="text/csv"
            )

            st.info(
                "Illustrative scenarios based on synthetic data. "
                "These estimates are not actual business forecasts."
            )

cd ~/storepulse-dashboard/terraform/environments/dev    except Exception as exc:
        st.error(f"Unable to load turnaround data: {exc}")

# ================= PHASE 15: TURNAROUND MANAGEMENT =================
st.divider()
st.header("Turnaround Management")
st.caption("Management reporting | Store execution | Profit improvement")

try:
    client = get_client()

    summary = client.query("""
        SELECT *
        FROM `storepulse-dev.storepulse_curated_expanded.v_turnaround_management_summary`
    """).to_dataframe()

    report = client.query("""
        SELECT *
        FROM `storepulse-dev.storepulse_curated_expanded.v_turnaround_store_management_report`
    """).to_dataframe()

    tab1, tab2 = st.tabs(["Management Summary", "Store Execution Report"])

    with tab1:
        st.subheader("Execution Summary")
        if not summary.empty:
            st.dataframe(summary, use_container_width=True)
        else:
            st.info("No management summary records available yet.")

    with tab2:
        st.subheader("Store-level Execution")
        if not report.empty:
            st.dataframe(report, use_container_width=True)
            st.download_button(
                "Download Management Report",
                report.to_csv(index=False).encode("utf-8"),
                "storepulse_management_report.csv",
                "text/csv"
            )
        else:
            st.info("No store execution records available yet.")

except Exception as e:
    st.error(f"Unable to load turnaround management data: {e}")

# ==================================================================

# ================= PHASE 16: STORE EXECUTION TRACKER =================
from datetime import date

st.divider()
st.header("Phase 16 | Store Execution Tracker")
st.caption("Assign owners, track interventions and measure actual profitability improvement.")

TRACKER_TABLE = (
    "storepulse-dev.storepulse_curated_expanded.store_turnaround_updates"
)

try:
    tracker_client = get_client()

    # Create persistent execution table
    tracker_client.query(f"""
        CREATE TABLE IF NOT EXISTS `{TRACKER_TABLE}` (
            store_id STRING NOT NULL,
            owner STRING,
            status STRING,
            target_date DATE,
            progress_pct FLOAT64,
            actual_profit_improvement FLOAT64,
            notes STRING,
            updated_at TIMESTAMP
        )
    """).result()

    # Load available stores from the management report
    store_data = tracker_client.query("""
        SELECT DISTINCT store_id
        FROM `storepulse-dev.storepulse_curated_expanded.v_turnaround_store_management_report`
        WHERE store_id IS NOT NULL
        ORDER BY store_id
    """).to_dataframe()

    store_options = store_data["store_id"].astype(str).tolist()

    # Load current execution records
    tracker_df = tracker_client.query(f"""
        SELECT *
        FROM `{TRACKER_TABLE}`
        ORDER BY updated_at DESC
    """).to_dataframe()

    if not tracker_df.empty:
        total = len(tracker_df)
        completed = int((tracker_df["status"] == "Completed").sum())
        in_progress = int((tracker_df["status"] == "In Progress").sum())
        blocked = int((tracker_df["status"] == "Blocked").sum())
        avg_progress = float(tracker_df["progress_pct"].fillna(0).mean())
        actual_improvement = float(
            tracker_df["actual_profit_improvement"].fillna(0).sum()
        )
    else:
        total = completed = in_progress = blocked = 0
        avg_progress = actual_improvement = 0.0

    st.subheader("Execution KPIs")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Stores tracked", total)
    c2.metric("Completed", completed)
    c3.metric("In progress", in_progress)
    c4.metric("Blocked", blocked)

    c5, c6 = st.columns(2)
    c5.metric("Average progress", f"{avg_progress:.1f}%")
    c6.metric("Reported profit improvement", f"₹{actual_improvement:,.2f}")

    st.divider()
    st.subheader("Update Store Intervention")

    if store_options:
        with st.form("phase16_execution_form"):
            selected_store = st.selectbox("Select store", store_options)
            owner = st.text_input("Action owner")
            status = st.selectbox(
                "Execution status",
                ["Not Started", "In Progress", "Completed", "Blocked"]
            )
            target_date = st.date_input("Target completion date", value=date.today())
            progress = st.slider("Progress (%)", 0, 100, 0, 5)
            profit_improvement = st.number_input(
                "Actual profit improvement (₹)",
                min_value=0.0,
                value=0.0,
                step=1000.0
            )
            notes = st.text_area("Management notes")
            save = st.form_submit_button("Save execution update")

        if save:
            from google.cloud import bigquery

            update_sql = f"""
                MERGE `{TRACKER_TABLE}` T
                USING (
                    SELECT
                        @store_id AS store_id,
                        @owner AS owner,
                        @status AS status,
                        @target_date AS target_date,
                        @progress AS progress_pct,
                        @improvement AS actual_profit_improvement,
                        @notes AS notes
                ) S
                ON T.store_id = S.store_id
                WHEN MATCHED THEN UPDATE SET
                    owner = S.owner,
                    status = S.status,
                    target_date = S.target_date,
                    progress_pct = S.progress_pct,
                    actual_profit_improvement = S.actual_profit_improvement,
                    notes = S.notes,
                    updated_at = CURRENT_TIMESTAMP()
                WHEN NOT MATCHED THEN INSERT (
                    store_id, owner, status, target_date,
                    progress_pct, actual_profit_improvement,
                    notes, updated_at
                ) VALUES (
                    S.store_id, S.owner, S.status, S.target_date,
                    S.progress_pct, S.actual_profit_improvement,
                    S.notes, CURRENT_TIMESTAMP()
                )
            """

            parameters = [
                bigquery.ScalarQueryParameter("store_id", "STRING", selected_store),
                bigquery.ScalarQueryParameter("owner", "STRING", owner),
                bigquery.ScalarQueryParameter("status", "STRING", status),
                bigquery.ScalarQueryParameter("target_date", "DATE", target_date),
                bigquery.ScalarQueryParameter("progress", "FLOAT64", float(progress)),
                bigquery.ScalarQueryParameter("improvement", "FLOAT64", float(profit_improvement)),
                bigquery.ScalarQueryParameter("notes", "STRING", notes),
            ]

            tracker_client.query(
                update_sql,
                job_config=bigquery.QueryJobConfig(query_parameters=parameters)
            ).result()

            st.success(f"Execution update saved for {selected_store}.")
            st.rerun()
    else:
        st.warning("No stores were returned by the management report.")

    st.divider()
    st.subheader("Live Store Execution Report")

    tracker_df = tracker_client.query(f"""
        SELECT *
        FROM `{TRACKER_TABLE}`
        ORDER BY
            CASE status
                WHEN 'Blocked' THEN 1
                WHEN 'In Progress' THEN 2
                WHEN 'Not Started' THEN 3
                WHEN 'Completed' THEN 4
                ELSE 5
            END,
            target_date
    """).to_dataframe()

    if not tracker_df.empty:
        st.dataframe(tracker_df, use_container_width=True, hide_index=True)
        st.download_button(
            "Download Execution Tracker",
            tracker_df.to_csv(index=False).encode("utf-8"),
            "storepulse_execution_tracker.csv",
            "text/csv"
        )
    else:
        st.info("No execution updates recorded yet. Add the first update above.")

    st.info(
        "Management note: Profit improvement values are manually reported "
        "by store owners. They are not automatically verified financial results."
    )

except Exception as e:
    st.error(f"Phase 16 tracker error: {e}")

# =====================================================================

# ================= PHASE 17: AUTOMATED MONITORING =================
st.divider()
st.header("Phase 17 | Turnaround Monitoring & Alerts")
st.caption("Live intervention monitoring | Operational risk | Management alerts")

try:
    from google.cloud import bigquery

    monitor_client = get_client()

    tracker_table = (
        "storepulse-dev.storepulse_curated_expanded.store_turnaround_updates"
    )
    alert_view = (
        "storepulse-dev.storepulse_curated_expanded.v_turnaround_alerts"
    )

    # Create or replace the live alert view
    create_alert_view = f"""
    CREATE OR REPLACE VIEW `{alert_view}` AS
    SELECT
        store_id,
        owner,
        status,
        target_date,
        progress_pct,
        actual_profit_improvement,
        notes,
        updated_at,
        CASE
            WHEN status = 'Blocked' THEN 'BLOCKED'
            WHEN status != 'Completed'
                 AND target_date < CURRENT_DATE() THEN 'OVERDUE'
            WHEN status = 'In Progress'
                 AND progress_pct < 50
                 AND target_date <= DATE_ADD(CURRENT_DATE(), INTERVAL 7 DAY)
                THEN 'LOW PROGRESS'
            WHEN owner IS NULL OR TRIM(owner) = '' THEN 'OWNER MISSING'
            ELSE 'ON TRACK'
        END AS alert_type
    FROM `{tracker_table}`
    """

    monitor_client.query(create_alert_view).result()

    alerts = monitor_client.query(f"""
        SELECT *
        FROM `{alert_view}`
        ORDER BY
            CASE alert_type
                WHEN 'BLOCKED' THEN 1
                WHEN 'OVERDUE' THEN 2
                WHEN 'LOW PROGRESS' THEN 3
                WHEN 'OWNER MISSING' THEN 4
                ELSE 5
            END,
            target_date
    """).to_dataframe()

    # Alert KPI calculations
    blocked_count = int((alerts["alert_type"] == "BLOCKED").sum()) if not alerts.empty else 0
    overdue_count = int((alerts["alert_type"] == "OVERDUE").sum()) if not alerts.empty else 0
    low_progress_count = int((alerts["alert_type"] == "LOW PROGRESS").sum()) if not alerts.empty else 0
    missing_owner_count = int((alerts["alert_type"] == "OWNER MISSING").sum()) if not alerts.empty else 0
    on_track_count = int((alerts["alert_type"] == "ON TRACK").sum()) if not alerts.empty else 0

    st.subheader("Operational Risk Overview")

    a, b, c, d, e = st.columns(5)
    a.metric("Blocked", blocked_count)
    b.metric("Overdue", overdue_count)
    c.metric("Low progress", low_progress_count)
    d.metric("Missing owner", missing_owner_count)
    e.metric("On track", on_track_count)

    st.divider()
    st.subheader("Management Alert Register")

    if alerts.empty:
        st.success("No execution records yet. Add store updates in Phase 16 to activate monitoring.")
    else:
        risk_alerts = alerts[alerts["alert_type"] != "ON TRACK"]

        if risk_alerts.empty:
            st.success("No operational risks detected in the current execution records.")
        else:
            st.warning(f"{len(risk_alerts)} operational alert(s) require management attention.")
            st.dataframe(
                risk_alerts,
                use_container_width=True,
                hide_index=True
            )

        with st.expander("View all monitored stores"):
            st.dataframe(alerts, use_container_width=True, hide_index=True)

        st.download_button(
            "Download Management Alerts",
            alerts.to_csv(index=False).encode("utf-8"),
            "storepulse_turnaround_alerts.csv",
            "text/csv"
        )

    st.caption(
        "Alert rules: Blocked status; overdue target date; "
        "in-progress actions below 50% with target date within 7 days; "
        "or missing owner. Completed actions are excluded from overdue alerts."
    )
    st.info(
        "Monitoring refreshes when this dashboard section is loaded or rerun. "
        "Scheduled email or notification delivery is not configured yet."
    )

except Exception as e:
    st.error(f"Phase 17 monitoring error: {e}")

# ================================================================
