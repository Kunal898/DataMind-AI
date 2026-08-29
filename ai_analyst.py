import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from data_utils import (
    detect_column_type, get_theme_colors, clean_data, get_numerical_columns,
    get_categorical_columns, get_date_columns, aggregate_by_period,
    infer_domain, detect_anomalies_iqr, get_summary_stats
)
from animations import get_animation_css
from filters import apply_filters
from kpi_engine import format_currency, format_number


def get_ai_response(question: str, df: pd.DataFrame, col_map: Dict, filters: Optional[Dict] = None) -> str:
    """
    Evaluates questions dynamically on the FILTERED dataframe (fdf) across any domain.
    Always uses factual, calculated statistics.
    """
    fdf = apply_filters(df, filters or {}, col_map)
    if fdf.empty:
        return "No records match the current filter selection."

    q = question.lower().strip()
    num_cols = get_numerical_columns(fdf)
    cat_cols = get_categorical_columns(fdf)
    date_col = col_map.get("date")

    # Column references
    rev_col = col_map.get("revenue") or col_map.get("income")
    sal_col = col_map.get("salary")
    prof_col = col_map.get("profit")
    exp_col = col_map.get("expense") or col_map.get("cost")
    order_col = col_map.get("order_id") or col_map.get("employee_id")
    cust_col = col_map.get("customer") or col_map.get("employee")
    prod_col = col_map.get("product")
    cat_col = col_map.get("category") or col_map.get("department")
    reg_col = col_map.get("region")
    ch_col = col_map.get("channel")
    st_col = col_map.get("status")
    gen_col = col_map.get("gender")
    ag_col = col_map.get("age_group") or col_map.get("age")
    exp_yrs = col_map.get("experience")

    # 1. Total Sales / Revenue / Income
    if any(k in q for k in ["total sales", "total revenue", "total amount", "total income", "how much revenue", "how much sales", "sales amount"]):
        if rev_col and rev_col in fdf.columns:
            tot = fdf[rev_col].sum()
            return f"Total sales / revenue is **{format_currency(tot)}** ({tot:,.2f}) based on **{len(fdf):,}** filtered records."
        if num_cols:
            tot = fdf[num_cols[0]].sum()
            return f"Total {num_cols[0].replace('_', ' ').title()} is **{format_number(tot)}** across {len(fdf):,} records."
        return "No revenue or numeric column detected in the dataset."

    # 2. Total Salary / HR Payroll
    if any(k in q for k in ["total salary", "payroll", "total compensation"]):
        target = sal_col or rev_col
        if target and target in fdf.columns:
            tot = fdf[target].sum()
            return f"Total payroll / compensation is **{format_currency(tot)}** ({tot:,.2f}) for **{len(fdf):,}** employees."
        return "No salary column detected."

    # 3. Average calculations
    if any(k in q for k in ["average", "avg", "mean"]):
        if any(k in q for k in ["salary", "pay", "wage"]) and sal_col and sal_col in fdf.columns:
            avg_sal = fdf[sal_col].mean()
            return f"The average salary is **{format_currency(avg_sal)}**."
        if any(k in q for k in ["order", "aov"]) and rev_col and order_col and order_col in fdf.columns:
            nu = fdf[order_col].nunique()
            if nu > 0:
                avg_ord = fdf[rev_col].sum() / nu
                return f"Average order value is **{format_currency(avg_ord)}** based on **{nu:,}** unique orders."
        if rev_col and rev_col in fdf.columns:
            return f"Average {rev_col.replace('_', ' ').title()} is **{format_currency(fdf[rev_col].mean())}**."
        if num_cols:
            return f"Average {num_cols[0].replace('_', ' ').title()} is **{fdf[num_cols[0]].mean():,.2f}**."
        return "Cannot calculate average for the requested field."

    # 4. Orders / Transactions count
    if any(k in q for k in ["how many orders", "total orders", "order count", "transactions"]):
        if order_col and order_col in fdf.columns:
            return f"Total of **{fdf[order_col].nunique():,}** unique orders / transactions."
        return f"Total of **{len(fdf):,}** records."

    # 5. Customers / Employees count
    if any(k in q for k in ["how many customers", "total customers", "customer count", "employees", "headcount", "staff"]):
        if cust_col and cust_col in fdf.columns:
            return f"There are **{fdf[cust_col].nunique():,}** unique entities/customers."
        return f"There are **{len(fdf):,}** records in the current view."

    # 6. Product / Best Product
    if any(k in q for k in ["product", "item", "sku", "best selling", "top selling"]):
        if prod_col and prod_col in fdf.columns and rev_col and rev_col in fdf.columns:
            top_p = fdf.groupby(prod_col)[rev_col].sum().idxmax()
            top_v = fdf.groupby(prod_col)[rev_col].sum().max()
            return f"**{top_p}** generated the highest revenue at **{format_currency(top_v)}** ({top_v:,.2f})."
        if prod_col and prod_col in fdf.columns:
            top_p = fdf[prod_col].value_counts().index[0]
            return f"Most frequent product is **{top_p}** with {fdf[prod_col].value_counts().iloc[0]:,} occurrences."
        return "Product column not found."

    # 7. Category / Department
    if any(k in q for k in ["category", "department", "dept"]):
        if cat_col and cat_col in fdf.columns and rev_col and rev_col in fdf.columns:
            top_c = fdf.groupby(cat_col)[rev_col].sum().idxmax()
            top_v = fdf.groupby(cat_col)[rev_col].sum().max()
            return f"**{top_c}** is the best-performing category/department with **{format_currency(top_v)}** in sales/volume."
        if cat_col and cat_col in fdf.columns:
            top_c = fdf[cat_col].value_counts().index[0]
            return f"Largest department/category is **{top_c}** ({fdf[cat_col].value_counts().iloc[0]:,} records)."
        return "Category/Department column not found."

    # 8. Region / State / Location
    if any(k in q for k in ["state", "region", "location", "city"]):
        if reg_col and reg_col in fdf.columns and rev_col and rev_col in fdf.columns:
            top_r = fdf.groupby(reg_col)[rev_col].sum().idxmax()
            top_v = fdf.groupby(reg_col)[rev_col].sum().max()
            return f"**{top_r}** has the highest sales at **{format_currency(top_v)}**."
        if reg_col and reg_col in fdf.columns:
            top_r = fdf[reg_col].value_counts().index[0]
            return f"Top region by volume is **{top_r}** with {fdf[reg_col].value_counts().iloc[0]:,} entries."
        return "Region / State column not found."

    # 9. Channel / Mode
    if any(k in q for k in ["channel", "source", "medium", "platform"]):
        if ch_col and ch_col in fdf.columns and rev_col and rev_col in fdf.columns:
            top_ch = fdf.groupby(ch_col)[rev_col].sum().idxmax()
            top_v = fdf.groupby(ch_col)[rev_col].sum().max()
            return f"**{top_ch}** generated the highest sales at **{format_currency(top_v)}**."
        return "Channel column not found."

    # 10. Gender & Age
    if "gender" in q and gen_col and gen_col in fdf.columns:
        if rev_col and rev_col in fdf.columns:
            top_g = fdf.groupby(gen_col)[rev_col].sum().idxmax()
            return f"**{top_g}** generated the highest sales."
        return f"Gender breakdown: {fdf[gen_col].value_counts().to_dict()}"

    if ("age" in q or "experience" in q) and num_cols:
        target = ag_col or exp_yrs or num_cols[0]
        if target in fdf.columns:
            return f"Average {target.replace('_', ' ').title()} is **{fdf[target].mean():.1f}** (Range: {fdf[target].min():.0f} to {fdf[target].max():.0f})."

    # 11. Profit / Margin
    if any(k in q for k in ["profit", "margin"]):
        if prof_col and prof_col in fdf.columns:
            tot_p = fdf[prof_col].sum()
            margin_str = ""
            if rev_col and rev_col in fdf.columns and fdf[rev_col].sum() != 0:
                m = (tot_p / fdf[rev_col].sum()) * 100
                margin_str = f" with an overall profit margin of **{m:.1f}%**"
            return f"Total profit is **{format_currency(tot_p)}**{margin_str}."
        return "No profit column found in the dataset."

    # 12. Anomalies / Outliers
    if any(k in q for k in ["anomal", "outlier", "unusual", "deviat"]):
        outliers_found = []
        for col in num_cols[:4]:
            outliers = detect_anomalies_iqr(fdf, col)
            if outliers:
                outliers_found.append(f"{len(outliers)} in {col}")
        if outliers_found:
            return f"Detected statistical anomalies: **{', '.join(outliers_found)}**."
        return "No significant anomalies or statistical outliers detected in the active data."

    # 13. Trend / Growth
    if any(k in q for k in ["trend", "growth", "increase", "decrease", "monthly"]):
        if date_col and rev_col and date_col in fdf.columns and rev_col in fdf.columns:
            clean_dates = pd.to_datetime(fdf[date_col], errors="coerce")
            valid = fdf[clean_dates.notna()].copy()
            if len(valid) > 1:
                valid["_dt"] = clean_dates[clean_dates.notna()]
                monthly = aggregate_by_period(valid, "_dt", rev_col, "M")
                if len(monthly) >= 2:
                    last_v = monthly.iloc[-1][rev_col]
                    prev_v = monthly.iloc[-2][rev_col]
                    pct = ((last_v - prev_v) / prev_v * 100) if prev_v != 0 else 0
                    arrow = "increased" if pct > 0 else "decreased"
                    return f"Revenue {arrow} by **{abs(pct):.1f}%** in the most recent period ({format_currency(last_v)} vs {format_currency(prev_v)})."
        return "Insufficient chronological data to calculate trend."

    # 14. Overview / Summary
    if any(k in q for k in ["describe", "summary", "overview", "what is this", "tell me about"]):
        parts = [f"Dataset contains **{len(fdf):,}** active rows and **{len(fdf.columns)}** columns."]
        if rev_col and rev_col in fdf.columns:
            parts.append(f"• Total {rev_col.replace('_', ' ').title()}: **{format_currency(fdf[rev_col].sum())}**")
        if prof_col and prof_col in fdf.columns:
            parts.append(f"• Total Profit: **{format_currency(fdf[prof_col].sum())}**")
        if order_col and order_col in fdf.columns:
            parts.append(f"• Unique Orders/IDs: **{fdf[order_col].nunique():,}**")
        if cust_col and cust_col in fdf.columns:
            parts.append(f"• Unique Entities: **{fdf[cust_col].nunique():,}**")
        return "\n".join(parts)

    # General fallback with dataset specific suggestions
    col_names = ", ".join([f"`{c}`" for c in fdf.columns[:6]])
    return f"I can answer factual questions about totals, averages, top entities, trends, anomalies, and distributions across your columns: {col_names}. Try asking a question like *'What is the total sales?'* or *'Show average salary'*."


def run_ai_analyst():
    animation_css = get_animation_css()
    st.markdown(animation_css, unsafe_allow_html=True)

    if st.session_state.df is None:
        st.info("Please upload a dataset first to start asking AI questions.")
        return

    df = st.session_state.df
    col_map = st.session_state.col_map or {}
    domain = st.session_state.get("domain", "General Analytics")
    filters = st.session_state.get("current_filters", {})
    fdf = apply_filters(df, filters, col_map)

    st.markdown(f"""
    <div style="padding: 0.5rem 0 1rem 0;">
        <div style="font-size: 1.25rem; font-weight: 800; color: var(--text-primary);">🤖 AI Analyst ({domain})</div>
        <div style="font-size: 0.85rem; color: var(--text-secondary);">Ask natural language questions about your dataset. Calculations are powered live by <code>filtered_df</code> ({len(fdf):,} active records).</div>
    </div>
    """, unsafe_allow_html=True)

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Display suggestions based on domain
    st.markdown("<div style='font-size: 0.8rem; font-weight: 600; color: var(--text-secondary); margin-bottom: 0.4rem;'>💡 Suggested Questions:</div>", unsafe_allow_html=True)
    if "hr" in domain.lower():
        sample_qs = ["What is the total salary?", "What is the average salary?", "How many total employees?", "Are there any anomalies?"]
    elif "finance" in domain.lower():
        sample_qs = ["What is the total income?", "What is the net profit?", "How many transactions?", "Are there any anomalies?"]
    else:
        sample_qs = ["What is the total sales?", "Which product sold the most?", "What is the average order value?", "Are there any anomalies?"]

    q_cols = st.columns(len(sample_qs))
    for i, q_text in enumerate(sample_qs):
        with q_cols[i]:
            if st.button(q_text, key=f"quick_q_{i}", use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": q_text})
                ans = get_ai_response(q_text, df, col_map, filters)
                st.session_state.chat_history.append({"role": "assistant", "content": ans})
                st.rerun()

    st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)

    # Chat history rendering
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f"""
            <div style="display: flex; justify-content: flex-end; margin-bottom: 0.75rem;">
                <div style="background: var(--accent); color: white; padding: 0.75rem 1.1rem; border-radius: 12px 12px 2px 12px; max-width: 80%; font-size: 0.9rem; box-shadow: var(--shadow-sm);">
                    {msg['content']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="display: flex; justify-content: flex-start; margin-bottom: 0.75rem;">
                <div style="background: var(--card-bg); color: var(--text-primary); border: 1px solid var(--border); border-left: 4px solid var(--accent); padding: 0.85rem 1.2rem; border-radius: 2px 12px 12px 12px; max-width: 85%; font-size: 0.9rem; box-shadow: var(--shadow-sm);">
                    🤖 <strong>InsightAI:</strong><br>{msg['content']}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # User input form
    user_query = st.chat_input("Ask a question about your dataset...")
    if user_query:
        st.session_state.chat_history.append({"role": "user", "content": user_query})
        ans = get_ai_response(user_query, df, col_map, filters)
        st.session_state.chat_history.append({"role": "assistant", "content": ans})
        st.rerun()
