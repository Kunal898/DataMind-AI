import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Optional, Any

from data_utils import (
    detect_column_type, get_theme_colors, clean_data,
    get_numerical_columns, get_categorical_columns, get_date_columns,
    get_summary_stats, aggregate_by_period, infer_domain,
    detect_anomalies_iqr, detect_anomalies_zscore, calculate_data_quality
)
from animations import get_animation_css
from filters import apply_filters, render_all_slicers, clear_all_filters, get_active_filter_summary
from kpi_engine import generate_kpis, format_currency, format_number
from chart_engine import generate_main_chart, generate_dynamic_charts, apply_chart_theme


def render_kpi_sparkline(data: List[float], color: str = "#4472C4") -> Optional[go.Figure]:
    if not data or len(data) < 2:
        return None
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        y=data, mode='lines',
        line=dict(width=2.5, color=color, shape="spline", smoothing=1.3),
        fill='tozeroy', fillcolor=f"{color}18",
        hoverinfo='skip'
    ))
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        yaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        height=34, width=120,
    )
    return fig


def render_kpi_cards(fdf: pd.DataFrame, col_map: Dict[str, Optional[str]], domain: str = "Sales"):
    kpis = generate_kpis(fdf, col_map, domain)
    if not kpis:
        return

    num_kpis = len(kpis)
    cols = st.columns(num_kpis)
    for idx, kpi in enumerate(kpis):
        with cols[idx]:
            delta_html = ""
            if kpi.get("delta"):
                is_pos = "↑" in kpi["delta"]
                delta_class = "positive" if is_pos else "negative"
                delta_html = f'<div class="kpi-delta {delta_class}">{kpi["delta"]}</div>'

            accent = kpi.get("accent", "#4472C4")
            tint = kpi.get("tint", "#EEF2FF")
            border = kpi.get("border", "#C7D2FE")

            st.markdown(f"""
            <div class="kpi-card" style="animation-delay: {0.05 * (idx + 1)}s; border-top: 3px solid {accent};">
                <div class="kpi-header">
                    <div class="kpi-icon" style="background: {tint}; color: {accent}; padding: 0.35rem 0.5rem; border-radius: 8px; border: 1px solid {border};">{kpi.get('icon', '◆')}</div>
                    <div class="kpi-title">{kpi['title']}</div>
                </div>
                <div class="kpi-value" style="color: #0F172A;">{kpi['display_val']}</div>
                {delta_html}
            </div>
            """, unsafe_allow_html=True)
            
            spark_data = kpi.get("spark_data")
            if spark_data:
                spark_fig = render_kpi_sparkline(spark_data, color=accent)
                if spark_fig:
                    st.plotly_chart(spark_fig, use_container_width=True, config={"displayModeBar": False})


def render_filter_summary(fdf: pd.DataFrame, df: pd.DataFrame, filters: Dict[str, List[str]], col_map: Dict[str, Optional[str]]):
    active, filtered_rows, total_rows = get_active_filter_summary(df, filters, col_map)
    if active:
        chips_html = " ".join([f'<span class="filter-chip">{label}: {val}</span>' for label, val in active])
        st.markdown(f"""
        <div class="filter-bar">
            <span class="filter-count">{filtered_rows:,} / {total_rows:,} records</span>
            {chips_html}
        </div>
        """, unsafe_allow_html=True)
        if st.button("Clear Active Filters", key="clear_all_filters_main"):
            clear_all_filters()
            st.rerun()


def render_dynamic_ai_insights(fdf: pd.DataFrame, col_map: Dict[str, Optional[str]], domain: str = "Sales"):
    insights = []
    num_cols = get_numerical_columns(fdf)
    cat_cols = get_categorical_columns(fdf)
    date_col = col_map.get("date")

    # 1. Primary volume / revenue insight
    primary_num = col_map.get("revenue") or col_map.get("income") or col_map.get("salary") or (num_cols[0] if num_cols else None)
    if primary_num and primary_num in fdf.columns:
        tot = fdf[primary_num].sum()
        avg = fdf[primary_num].mean()
        num_name = primary_num.replace("_", " ").title()
        insights.append(f"Total {num_name} across the current selection is **{format_number(tot)}** with an average of **{format_number(avg)}** per record.")

    # 2. Date growth / trend insight
    if date_col and primary_num and date_col in fdf.columns and primary_num in fdf.columns:
        clean_dates = pd.to_datetime(fdf[date_col], errors="coerce")
        valid = fdf[clean_dates.notna()].copy()
        if len(valid) > 1:
            valid["_dt"] = clean_dates[clean_dates.notna()]
            monthly = aggregate_by_period(valid, "_dt", primary_num, "M")
            if len(monthly) >= 2:
                last_m = monthly.iloc[-1][primary_num]
                prev_m = monthly.iloc[-2][primary_num]
                if prev_m > 0:
                    pct = ((last_m - prev_m) / prev_m) * 100
                    arrow = "increased by" if pct > 0 else "decreased by"
                    insights.append(f"Monthly trend: {primary_num.replace('_', ' ').title()} {arrow} **{abs(pct):.1f}%** compared to the preceding period.")

    # 3. Categorical breakdown insights
    priority_cats = [col_map.get("category"), col_map.get("department"), col_map.get("region"), col_map.get("channel"), col_map.get("product")]
    for c in priority_cats:
        if c and c in fdf.columns and primary_num and primary_num in fdf.columns:
            top_entity = fdf.groupby(c)[primary_num].sum().idxmax()
            top_val = fdf.groupby(c)[primary_num].sum().max()
            tot_val = fdf[primary_num].sum()
            share = (top_val / tot_val * 100) if tot_val != 0 else 0
            insights.append(f"Leading {c.replace('_', ' ').title()}: **{top_entity}** accounts for **{share:.1f}%** ({format_number(top_val)}) of total {primary_num.replace('_', ' ').title()}.")

    # 4. Status distribution insight
    status_col = col_map.get("status")
    if status_col and status_col in fdf.columns:
        counts = fdf[status_col].value_counts()
        if len(counts) > 0:
            top_st = counts.index[0]
            pct = (counts.iloc[0] / len(fdf)) * 100
            insights.append(f"Status distribution: **{top_st}** represents **{pct:.1f}%** ({counts.iloc[0]:,} records) of the filtered dataset.")

    # 5. Generic count insight if needed
    if not insights:
        insights.append(f"The dataset contains **{len(fdf):,}** active records across **{len(fdf.columns)}** columns.")

    st.markdown('<div class="insight-list">', unsafe_allow_html=True)
    for idx, text in enumerate(insights[:6]):
        st.markdown(f"""
        <div class="insight-card" style="animation-delay: {idx * 0.06}s">
            <div class="insight-text">{text}</div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


def render_dynamic_anomalies(fdf: pd.DataFrame, col_map: Dict[str, Optional[str]]):
    num_cols = get_numerical_columns(fdf)
    if not num_cols or len(fdf) < 5:
        st.markdown('<div class="alert-box success">✔ No anomalous values detected in the selected data.</div>', unsafe_allow_html=True)
        return

    alerts = []
    for col in num_cols[:4]:
        outliers = detect_anomalies_iqr(fdf, col)
        if outliers:
            alerts.append((col.replace("_", " ").title(), len(outliers)))

    if not alerts:
        st.markdown('<div class="alert-box success">✔ Statistical integrity verified: 0 significant outliers detected across numerical columns.</div>', unsafe_allow_html=True)
        return

    for col_name, count in alerts:
        st.markdown(f'<div class="alert-box warning">⚠ <strong>{col_name} Anomaly:</strong> {count} statistical outlier(s) detected via IQR analysis.</div>', unsafe_allow_html=True)


# Backwards compatibility helper for existing test suites
def render_channel_chart(fdf, col_map, theme_mode="light"):
    ch_col = col_map.get("channel")
    rev_col = col_map.get("revenue")
    if ch_col and rev_col and ch_col in fdf.columns and rev_col in fdf.columns:
        agg = fdf.groupby(ch_col)[rev_col].sum().reset_index().sort_values(rev_col, ascending=True)
        fig = go.Figure(go.Bar(x=agg[rev_col], y=agg[ch_col], orientation="h", marker_color="#4472C4"))
        apply_chart_theme(fig, title="Sales by Channel", height=300)
        st.plotly_chart(fig, use_container_width=True)


def run_dashboard():
    animation_css = get_animation_css()
    st.markdown(animation_css, unsafe_allow_html=True)

    if st.session_state.df is None:
        st.markdown("""
        <div style="background: var(--bg-secondary); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 3.5rem 2rem; text-align: center; margin-top: 1rem; box-shadow: var(--shadow-sm);">
            <div style="font-size: 2.5rem; margin-bottom: 0.75rem;">📊</div>
            <div style="font-size: 1.4rem; font-weight: 800; color: var(--text-primary); margin-bottom: 0.5rem;">Welcome to InsightAI</div>
            <div style="font-size: 0.9rem; color: var(--text-secondary); max-width: 500px; margin: 0 auto 1.5rem auto;">Upload any CSV or Excel dataset from the sidebar to automatically generate an intelligent, animated analytics dashboard.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    df = st.session_state.df
    col_map = st.session_state.col_map or {}
    domain = st.session_state.get("domain", "General Analytics")
    filename = st.session_state.get("filename", "Dataset")

    # Apply filters - fdf is the SINGLE SOURCE OF TRUTH
    filters = st.session_state.get("current_filters", {})
    fdf = apply_filters(df, filters, col_map)

    # 1. Header Banner
    st.markdown(f"""
    <div class="dashboard-header">
        <div>
            <h1 class="dashboard-title"><span class="live-dot"></span> {domain} Intelligence Dashboard</h1>
            <div style="font-size: 0.82rem; color: var(--text-secondary); margin-top: 0.2rem;">Real-time automated analytics & interactive insights</div>
        </div>
        <div class="dashboard-meta">
            <span class="badge-tag">📁 {filename}</span>
            <span class="badge-tag domain">🏷️ {domain}</span>
            <span class="badge-tag rows">📊 {len(fdf):,} / {len(df):,} Rows</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 2. Filter summary chips
    render_filter_summary(fdf, df, filters, col_map)

    if fdf.empty:
        st.warning("⚠️ No records match the currently selected filters. Please clear or adjust your slicers.")
        return

    # 3. Dynamic Animated KPI Cards
    render_kpi_cards(fdf, col_map, domain)

    # 4. Hero Main Analytics Chart
    main_fig = generate_main_chart(fdf, col_map, domain)
    if main_fig:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.plotly_chart(
            main_fig,
            use_container_width=True,
            config={"displayModeBar": True, "displaylogo": False, "toImageButtonOptions": {"format": "png"}}
        )
        st.markdown('</div>', unsafe_allow_html=True)

    # 5. Secondary Dynamic Charts Grid
    secondary_charts = generate_dynamic_charts(fdf, col_map, domain)
    if secondary_charts:
        for i in range(0, len(secondary_charts), 2):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown('<div class="chart-card">', unsafe_allow_html=True)
                st.plotly_chart(
                    secondary_charts[i]["fig"],
                    use_container_width=True,
                    config={"displayModeBar": True, "displaylogo": False}
                )
                st.markdown('</div>', unsafe_allow_html=True)
            if i + 1 < len(secondary_charts):
                with col2:
                    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
                    st.plotly_chart(
                        secondary_charts[i+1]["fig"],
                        use_container_width=True,
                        config={"displayModeBar": True, "displaylogo": False}
                    )
                    st.markdown('</div>', unsafe_allow_html=True)

    # 6. AI Insights Section
    st.markdown('<div class="section-header"><div class="section-title">🤖 AI Automated Insights</div></div>', unsafe_allow_html=True)
    render_dynamic_ai_insights(fdf, col_map, domain)

    # 7. Anomaly Detection Section
    st.markdown('<div class="section-header"><div class="section-title">⚠️ Statistical Anomalies & Outliers</div></div>', unsafe_allow_html=True)
    render_dynamic_anomalies(fdf, col_map)

    # 8. Export Options
    st.markdown('<div style="display: flex; gap: 0.75rem; margin-top: 1.5rem; flex-wrap: wrap;">', unsafe_allow_html=True)
    csv_bytes = fdf.to_csv(index=False).encode("utf-8")
    st.download_button("📥 Export Filtered CSV", csv_bytes, f"filtered_{filename.split('.')[0]}.csv", "text/csv", use_container_width=True)
    
    summary_text = f"Dataset: {filename}\nDomain: {domain}\nTotal Records: {len(df)}\nFiltered Records: {len(fdf)}\nColumns: {', '.join(fdf.columns.tolist())}\n"
    st.download_button("📋 Export Executive Summary", summary_text, "executive_summary.txt", "text/plain", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
