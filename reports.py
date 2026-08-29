import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from data_utils import (
    detect_column_type, get_theme_colors, load_data, clean_data,
    get_numerical_columns, get_categorical_columns, get_date_columns,
    get_summary_stats, aggregate_by_period, infer_domain, calculate_data_quality
)
from animations import get_animation_css
from filters import apply_filters
from kpi_engine import generate_kpis, format_currency, format_number


def generate_excel_report(fdf: pd.DataFrame, col_map: Dict, filename: str, theme_mode: Any = False) -> bytes:
    output = pd.ExcelWriter("InsightAI_Report.xlsx", engine="openpyxl")
    quality = calculate_data_quality(fdf)
    domain = infer_domain(fdf, col_map)

    sheets = {}

    # 1. Summary Sheet
    sheets["Executive Summary"] = pd.DataFrame({
        "Metric": ["Dataset Name", "Domain", "Generated Timestamp", "Total Rows", "Total Columns", "Data Quality Score", "Missing Rate", "Duplicate Rate"],
        "Value": [filename, domain, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), len(fdf), len(fdf.columns), f"{quality['score']}/100", f"{quality['missing_pct']}%", f"{quality['duplicate_pct']}%"],
    })

    # 2. Dynamic KPIs Sheet
    kpis = generate_kpis(fdf, col_map, domain)
    kpi_rows = []
    for k in kpis:
        kpi_rows.append([k["title"], k["display_val"]])
    if not kpi_rows:
        kpi_rows.append(["Total Records", len(fdf)])
    sheets["Key Performance Indicators"] = pd.DataFrame(kpi_rows, columns=["KPI Metric", "Calculated Value"])

    # 3. Filtered Data
    sheets["Filtered Records"] = fdf.head(1000)

    # 4. Top entities / categories if applicable
    cat_cols = get_categorical_columns(fdf)
    num_cols = get_numerical_columns(fdf)
    if cat_cols and num_cols:
        c_col = cat_cols[0]
        n_col = num_cols[0]
        top_breakdown = fdf.groupby(c_col)[n_col].sum().reset_index().sort_values(n_col, ascending=False).head(20)
        top_breakdown.columns = [c_col.replace("_", " ").title(), f"Total {n_col.replace('_', ' ').title()}"]
        sheets["Category Breakdown"] = top_breakdown

    for sheet_name, data in sheets.items():
        data.to_excel(output, sheet_name=sheet_name, index=False)
    output.close()
    
    with open("InsightAI_Report.xlsx", "rb") as f:
        return f.read()


def generate_pdf_report(fdf: pd.DataFrame, col_map: Dict, filename: str, theme_mode: Any = False) -> Optional[bytes]:
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch
    except ImportError:
        st.error("reportlab is required for PDF export. Please install it.")
        return None

    pdf_filename = "InsightAI_Report.pdf"
    doc = SimpleDocTemplate(pdf_filename, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    domain = infer_domain(fdf, col_map)
    story.append(Paragraph("<b>InsightAI Executive Intelligence Report</b>", styles["Title"]))
    story.append(Paragraph(f"Dataset: <b>{filename}</b> | Domain: <b>{domain}</b>", styles["Normal"]))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Rows: {len(fdf):,}", styles["Normal"]))
    story.append(Spacer(1, 0.2 * inch))

    # Dynamic KPI table
    kpis = generate_kpis(fdf, col_map, domain)
    kpi_data = [["Key Metric", "Value"]]
    for k in kpis:
        kpi_data.append([k["title"], str(k["display_val"])])
    if len(kpi_data) == 1:
        kpi_data.append(["Total Records", f"{len(fdf):,}"])

    kpi_table = Table(kpi_data)
    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4472C4")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F9FC")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D9E1EA")),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 0.25 * inch))

    # Data Preview Table
    preview_df = fdf.head(25)
    cols_to_show = preview_df.columns[:6].tolist()
    table_data = [cols_to_show] + preview_df[cols_to_show].astype(str).values.tolist()
    
    data_table = Table(table_data)
    data_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4472C4")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#FFFFFF")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D9E1EA")),
        ("FONTSIZE", (0, 1), (-1, -1), 7),
    ]))
    story.append(Paragraph("<b>Data Sample Preview (First 25 Rows)</b>", styles["Heading2"]))
    story.append(data_table)

    doc.build(story)
    with open(pdf_filename, "rb") as f:
        return f.read()


def run_reports():
    animation_css = get_animation_css()
    st.markdown(animation_css, unsafe_allow_html=True)

    if st.session_state.df is None:
        st.info("Upload a dataset first to generate reports.")
        return

    df = st.session_state.df
    col_map = st.session_state.col_map or {}
    filename = st.session_state.get("filename", "Dataset")
    filters = st.session_state.get("current_filters", {})
    fdf = apply_filters(df, filters, col_map)

    st.markdown(f"""
    <div style="padding: 0.5rem 0 1rem 0;">
        <div style="font-size: 1.25rem; font-weight: 800; color: var(--text-primary);">📑 Report Generation</div>
        <div style="font-size: 0.85rem; color: var(--text-secondary);">Download multi-tab Excel and formatted PDF executive summaries generated from <code>filtered_df</code> ({len(fdf):,} records).</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="chart-card">
            <div class="chart-title">📊 Excel Report (.xlsx)</div>
            <div style="font-size: 0.85rem; color: var(--text-secondary); margin-bottom: 1rem;">
                Includes Executive Summary, dynamic KPI metrics, active filtered dataset records, and categorical breakdown worksheets.
            </div>
        """, unsafe_allow_html=True)
        excel_data = generate_excel_report(fdf, col_map, filename)
        st.download_button(
            "📥 Download Excel Report",
            data=excel_data,
            file_name="InsightAI_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="chart-card">
            <div class="chart-title">📄 PDF Executive Report (.pdf)</div>
            <div style="font-size: 0.85rem; color: var(--text-secondary); margin-bottom: 1rem;">
                Includes clean printable overview, calculated performance indicators, and structured data tables ready for presentation.
            </div>
        """, unsafe_allow_html=True)
        pdf_data = generate_pdf_report(fdf, col_map, filename)
        if pdf_data:
            st.download_button(
                "📥 Download PDF Report",
                data=pdf_data,
                file_name="InsightAI_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        st.markdown("</div>", unsafe_allow_html=True)
