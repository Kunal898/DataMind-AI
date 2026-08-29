import streamlit as st
from dashboard import run_dashboard
from ai_analyst import run_ai_analyst
from data_explorer import run_data_explorer
from reports import run_reports
from animations import get_animation_css
from data_utils import (
    load_data, detect_column_type, clean_data,
    infer_domain, calculate_data_quality
)
from filters import render_all_slicers, clear_all_filters

st.set_page_config(
    page_title="InsightAI — Intelligent Data Analytics",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State
if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"
if "df" not in st.session_state:
    st.session_state.df = None
    st.session_state["data"] = None
    st.session_state.filename = None
    st.session_state.col_map = {}
    st.session_state.domain = "General Analytics"
    st.session_state.data_quality = None
if "current_filters" not in st.session_state:
    st.session_state["current_filters"] = {}

# Apply UI CSS Animations and Light Styling
animation_css = get_animation_css()
st.markdown(animation_css, unsafe_allow_html=True)

# Sidebar Navigation and Slicers
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-logo">◆</div>
        <div>
            <div class="sidebar-title">InsightAI</div>
            <div class="sidebar-subtitle">Intelligent BI Platform</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    nav_items = [
        ("📊", "Dashboard"),
        ("📤", "Upload Dataset"),
        ("🔎", "Data Explorer"),
        ("🤖", "AI Analyst"),
        ("📑", "Reports"),
        ("⚙️", "Settings"),
    ]

    for icon, name in nav_items:
        is_active = (st.session_state.current_page == name or 
                     (name == "Upload Dataset" and st.session_state.current_page == "Upload"))
        active_indicator = "● " if is_active else ""
        if st.button(f"{icon} {active_indicator}{name}", key=f"nav_{name}", use_container_width=True):
            st.session_state.current_page = "Upload" if name == "Upload Dataset" else name
            st.rerun()

    st.markdown("<div style='height: 1px; background: var(--border); margin: 0.75rem 0;'></div>", unsafe_allow_html=True)

    # Dynamic Slicers Section
    if st.session_state.df is not None:
        st.markdown("""
        <div style="padding: 0.25rem 0 0.5rem 0;">
            <div style="font-size: 0.72rem; font-weight: 700; color: var(--text-primary); text-transform: uppercase; letter-spacing: 0.06em;">⚡ Dynamic Slicers</div>
        </div>
        """, unsafe_allow_html=True)
        
        filters = render_all_slicers(st.session_state.df, st.session_state.col_map or {})
        st.session_state["current_filters"] = filters
        
        if st.button("🔄 Reset All Filters", use_container_width=True, key="sidebar_clear_filters"):
            clear_all_filters()
            st.rerun()
    else:
        st.markdown("""
        <div style="padding: 1rem 0.5rem; text-align: center; color: var(--text-muted); font-size: 0.8rem; background: var(--bg-primary); border-radius: var(--radius); border: 1px dashed var(--border);">
            Upload any dataset to enable automatic Excel-style slicers
        </div>
        """, unsafe_allow_html=True)
        st.session_state["current_filters"] = {}

# Page Routing
page = st.session_state.current_page

if page == "Dashboard":
    run_dashboard()

elif page in ("Upload", "Upload Dataset"):
    st.markdown("""
    <div style="background: var(--bg-secondary); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 1.75rem; margin-bottom: 1.5rem; box-shadow: var(--shadow-sm);">
        <div style="font-size: 1.4rem; font-weight: 800; color: var(--text-primary); margin-bottom: 0.25rem;">📤 Upload Dataset</div>
        <div style="font-size: 0.85rem; color: var(--text-secondary);">Upload any CSV, Excel (.xlsx, .xls), or PDF tabular data. The engine will automatically detect schemas, infer domains, build KPIs, and generate an animated dashboard.</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        st.markdown("""
        <div class="chart-card">
            <div class="chart-title">📁 Choose File to Analyze</div>
        """, unsafe_allow_html=True)
        
        uploaded = st.file_uploader(
            "Upload Dataset (CSV / Excel / PDF)",
            type=["csv", "xlsx", "xls", "pdf"],
            help="Select a CSV, Excel (.xlsx, .xls), or tabular PDF file."
        )
        
        if uploaded is not None:
            with st.spinner("Processing schema, cleaning data, and generating dynamic dashboard..."):
                try:
                    df, filename = load_data(uploaded)
                    col_map = detect_column_type(df)
                    df = clean_data(df, col_map)
                    domain = infer_domain(df, col_map)
                    quality = calculate_data_quality(df)
                    
                    st.session_state.df = df
                    st.session_state["data"] = df
                    st.session_state.filename = filename
                    st.session_state.col_map = col_map
                    st.session_state.domain = domain
                    st.session_state.data_quality = quality
                    st.session_state["current_filters"] = {}
                    
                    st.success(f"✔ Successfully loaded {len(df):,} rows from {filename} ({domain})")
                    st.session_state.current_page = "Dashboard"
                    st.rerun()
                except Exception as e:
                    st.error(f"Error loading file: {str(e)}")
        
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="chart-card">
            <div class="chart-title">🧪 Quick Load Sample Datasets</div>
            <div style="font-size: 0.82rem; color: var(--text-secondary); margin-bottom: 0.85rem;">Test how InsightAI dynamically adapts to different industry schemas:</div>
        """, unsafe_allow_html=True)

        from sample_data import generate_sales_data, generate_hr_data, generate_finance_data, generate_generic_data

        if st.button("🛒 1. Sales & E-Commerce Dataset", use_container_width=True):
            df = generate_sales_data()
            col_map = detect_column_type(df)
            df = clean_data(df, col_map)
            st.session_state.df = df
            st.session_state["data"] = df
            st.session_state.filename = "ecommerce_sales.xlsx"
            st.session_state.col_map = col_map
            st.session_state.domain = infer_domain(df, col_map)
            st.session_state.data_quality = calculate_data_quality(df)
            st.session_state["current_filters"] = {}
            st.session_state.current_page = "Dashboard"
            st.rerun()

        if st.button("👥 2. HR & Employee Analytics Dataset", use_container_width=True):
            df = generate_hr_data()
            col_map = detect_column_type(df)
            df = clean_data(df, col_map)
            st.session_state.df = df
            st.session_state["data"] = df
            st.session_state.filename = "employee_payroll.xlsx"
            st.session_state.col_map = col_map
            st.session_state.domain = infer_domain(df, col_map)
            st.session_state.data_quality = calculate_data_quality(df)
            st.session_state["current_filters"] = {}
            st.session_state.current_page = "Dashboard"
            st.rerun()

        if st.button("💰 3. Corporate Finance & Expense Dataset", use_container_width=True):
            df = generate_finance_data()
            col_map = detect_column_type(df)
            df = clean_data(df, col_map)
            st.session_state.df = df
            st.session_state["data"] = df
            st.session_state.filename = "finance_transactions.xlsx"
            st.session_state.col_map = col_map
            st.session_state.domain = infer_domain(df, col_map)
            st.session_state.data_quality = calculate_data_quality(df)
            st.session_state["current_filters"] = {}
            st.session_state.current_page = "Dashboard"
            st.rerun()

        if st.button("📊 4. Generic Custom Dataset", use_container_width=True):
            df = generate_generic_data()
            col_map = detect_column_type(df)
            df = clean_data(df, col_map)
            st.session_state.df = df
            st.session_state["data"] = df
            st.session_state.filename = "custom_metrics.csv"
            st.session_state.col_map = col_map
            st.session_state.domain = infer_domain(df, col_map)
            st.session_state.data_quality = calculate_data_quality(df)
            st.session_state["current_filters"] = {}
            st.session_state.current_page = "Dashboard"
            st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

elif page == "Data Explorer":
    run_data_explorer()

elif page == "AI Analyst":
    run_ai_analyst()

elif page == "Reports":
    run_reports()

elif page == "Settings":
    st.markdown("""
    <div style="padding: 0.5rem 0 1rem 0;">
        <div style="font-size: 1.25rem; font-weight: 800; color: var(--text-primary);">⚙️ System Information & Schema</div>
        <div style="font-size: 0.85rem; color: var(--text-secondary);">Configuration and dataset schema introspection.</div>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.df is not None:
        quality = calculate_data_quality(st.session_state.df)
        st.markdown(f"""
        <div class="chart-card">
            <div class="chart-title">Active Dataset Metadata</div>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 0.75rem; margin-top: 1rem;">
                <div style="padding: 0.85rem; background: var(--bg-primary); border-radius: var(--radius); border: 1px solid var(--border);">
                    <div style="font-size: 0.7rem; color: var(--text-muted); font-weight: 700; text-transform: uppercase;">Total Rows</div>
                    <div style="font-size: 1.25rem; font-weight: 800; color: var(--text-primary);">{quality['rows']:,}</div>
                </div>
                <div style="padding: 0.85rem; background: var(--bg-primary); border-radius: var(--radius); border: 1px solid var(--border);">
                    <div style="font-size: 0.7rem; color: var(--text-muted); font-weight: 700; text-transform: uppercase;">Total Columns</div>
                    <div style="font-size: 1.25rem; font-weight: 800; color: var(--text-primary);">{quality['columns']}</div>
                </div>
                <div style="padding: 0.85rem; background: var(--bg-primary); border-radius: var(--radius); border: 1px solid var(--border);">
                    <div style="font-size: 0.7rem; color: var(--text-muted); font-weight: 700; text-transform: uppercase;">Quality Score</div>
                    <div style="font-size: 1.25rem; font-weight: 800; color: var(--accent);">{quality['score']}/100</div>
                </div>
                <div style="padding: 0.85rem; background: var(--bg-primary); border-radius: var(--radius); border: 1px solid var(--border);">
                    <div style="font-size: 0.7rem; color: var(--text-muted); font-weight: 700; text-transform: uppercase;">Detected Domain</div>
                    <div style="font-size: 1.25rem; font-weight: 800; color: var(--orange);">{st.session_state.domain}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="chart-card" style="margin-top: 1rem;">
            <div class="chart-title">Semantic Column Bindings</div>
            <div style="margin-top: 0.75rem; font-size: 0.85rem; color: var(--text-secondary); line-height: 1.8;">
        """, unsafe_allow_html=True)
        for semantic, col in (st.session_state.col_map or {}).items():
            if col:
                st.markdown(f"• <strong>{semantic}</strong> → <code>{col}</code>", unsafe_allow_html=True)
        st.markdown("</div></div>", unsafe_allow_html=True)
    else:
        st.info("Upload a dataset to view configuration and column bindings.")
