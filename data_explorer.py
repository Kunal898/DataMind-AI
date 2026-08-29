import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from data_utils import (
    detect_column_type, get_theme_colors, clean_data, get_numerical_columns,
    get_categorical_columns, get_date_columns, get_summary_stats,
    infer_domain, detect_anomalies_iqr, calculate_data_quality
)
from animations import get_animation_css
from chart_engine import apply_chart_theme


def render_quality_score(df: pd.DataFrame):
    quality = calculate_data_quality(df)
    score = quality["score"]
    circumference = 2 * np.pi * 42
    offset = circumference - (score / 100) * circumference

    c_score, c_stats = st.columns([1, 3])
    with c_score:
        st.markdown(f"""
        <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; background: var(--card-bg); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 1.25rem; box-shadow: var(--shadow-sm);">
            <div style="font-size: 0.75rem; font-weight: 700; color: var(--text-secondary); text-transform: uppercase; margin-bottom: 0.5rem;">Quality Score</div>
            <div style="position: relative; width: 90px; height: 90px; display: flex; align-items: center; justify-content: center;">
                <svg viewBox="0 0 100 100" width="90" height="90">
                    <circle cx="50" cy="50" r="42" fill="transparent" stroke="#E2E8F0" stroke-width="8"/>
                    <circle cx="50" cy="50" r="42" fill="transparent" stroke="#4472C4" stroke-width="8"
                        stroke-dasharray="{circumference}"
                        stroke-dashoffset="{offset}"
                        stroke-linecap="round"
                        style="transform: rotate(-90deg); transform-origin: 50% 50%; transition: stroke-dashoffset 0.8s ease;"/>
                </svg>
                <div style="position: absolute; text-align: center;">
                    <div style="font-size: 1.4rem; font-weight: 800; color: var(--text-primary);">{score}</div>
                    <div style="font-size: 0.65rem; color: var(--text-muted); font-weight: 600;">/ 100</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c_stats:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.metric("Total Rows", f"{quality['rows']:,}")
        with c2:
            st.metric("Total Columns", quality["columns"])
        with c3:
            st.metric("Missing Rate", f"{quality['missing_pct']}%")
        with c4:
            st.metric("Duplicate Rate", f"{quality['duplicate_pct']}%")


def run_data_explorer():
    animation_css = get_animation_css()
    st.markdown(animation_css, unsafe_allow_html=True)

    if st.session_state.df is None:
        st.info("Upload a dataset first to explore data.")
        return

    df = st.session_state.df
    filename = st.session_state.get("filename", "Dataset")

    st.markdown(f"""
    <div style="padding: 0.5rem 0 1rem 0;">
        <div style="font-size: 1.25rem; font-weight: 800; color: var(--text-primary);">🔎 Data Explorer</div>
        <div style="font-size: 0.85rem; color: var(--text-secondary);">Dataset: <strong>{filename}</strong> | {len(df):,} rows | {len(df.columns)} columns</div>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📊 Data Quality & Overview", "📋 Data Table & Search", "📈 Deep Column Analysis"])

    with tab1:
        render_quality_score(df)

        st.markdown('<div class="section-header"><div class="section-title">Column Schema & Profiling</div></div>', unsafe_allow_html=True)
        overview = []
        for col in df.columns:
            missing = int(df[col].isna().sum())
            missing_pct = round(missing / len(df) * 100, 2) if len(df) > 0 else 0
            overview.append({
                "Column": col,
                "Data Type": str(df[col].dtype),
                "Missing Values": f"{missing} ({missing_pct}%)",
                "Unique Values": int(df[col].nunique()),
                "Sample Value": str(df[col].dropna().iloc[0]) if not df[col].dropna().empty else "N/A",
            })
        st.dataframe(pd.DataFrame(overview), use_container_width=True, height=360)

    with tab2:
        st.markdown('<div class="section-header"><div class="section-title">Filtered Record Viewer</div></div>', unsafe_allow_html=True)
        search = st.text_input("🔍 Search within records", placeholder="Search by any keyword...")
        display_df = df.copy()
        if search:
            mask = display_df.astype(str).apply(lambda x: x.str.contains(search, case=False, na=False)).any(axis=1)
            display_df = display_df[mask]
            st.caption(f"Showing {len(display_df):,} matching rows out of {len(df):,} total")
        st.dataframe(display_df, use_container_width=True, height=480)

    with tab3:
        st.markdown('<div class="section-header"><div class="section-title">Statistical Column Inspector</div></div>', unsafe_allow_html=True)
        all_cols = df.columns.tolist()
        if all_cols:
            selected_col = st.selectbox("Select column to inspect", all_cols)
            if selected_col:
                is_numeric = pd.api.types.is_numeric_dtype(df[selected_col])
                if is_numeric:
                    stats = get_summary_stats(df, selected_col)
                    if stats:
                        c1, c2, c3, c4 = st.columns(4)
                        c1.metric("Mean", f"{stats['mean']:.2f}")
                        c2.metric("Median", f"{stats['median']:.2f}")
                        c3.metric("Std Dev", f"{stats['std']:.2f}")
                        c4.metric("Range", f"{stats['min']:.2f} - {stats['max']:.2f}")

                        fig = px.histogram(
                            df, x=selected_col, nbins=40,
                            color_discrete_sequence=["#4472C4"]
                        )
                        apply_chart_theme(fig, title=f"Distribution Histogram: {selected_col}", height=340)
                        st.plotly_chart(fig, use_container_width=True)
                else:
                    top_vals = df[selected_col].value_counts().head(15).reset_index()
                    top_vals.columns = [selected_col, "Count"]
                    st.metric("Distinct Categories", f"{df[selected_col].nunique():,}")
                    fig = go.Figure(go.Bar(
                        x=top_vals["Count"], y=top_vals[selected_col],
                        orientation="h",
                        marker_color="#4472C4",
                        text=top_vals["Count"],
                        textposition="outside"
                    ))
                    apply_chart_theme(fig, title=f"Frequency Breakdown: {selected_col}", height=340)
                    fig.update_layout(yaxis=dict(autorange="reversed"))
                    st.plotly_chart(fig, use_container_width=True)
