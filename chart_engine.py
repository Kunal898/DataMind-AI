import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Optional, Tuple, Any
from data_utils import (
    get_numerical_columns, get_categorical_columns, get_date_columns,
    aggregate_by_period
)
from kpi_engine import format_currency, format_number

DOMAIN_PALETTES = {
    "sales": ["#4F46E5", "#06B6D4", "#F59E0B", "#10B981", "#EC4899", "#8B5CF6", "#F97316", "#14B8A6"],
    "hr": ["#0D9488", "#7C3AED", "#0284C7", "#EA580C", "#E11D48", "#10B981", "#6366F1", "#F59E0B"],
    "finance": ["#059669", "#E11D48", "#2563EB", "#D97706", "#7E22CE", "#0D9488", "#4338CA", "#0284C7"],
    "generic": ["#3B82F6", "#EC4899", "#10B981", "#F59E0B", "#8B5CF6", "#06B6D4", "#F97316", "#6366F1"],
}


def get_domain_palette(domain: str) -> List[str]:
    d = domain.lower()
    if "hr" in d or "employee" in d:
        return DOMAIN_PALETTES["hr"]
    elif "finance" in d or "expense" in d:
        return DOMAIN_PALETTES["finance"]
    elif "sales" in d or "e-commerce" in d:
        return DOMAIN_PALETTES["sales"]
    return DOMAIN_PALETTES["generic"]


def apply_chart_theme(fig: go.Figure, title: str = "", height: int = 340) -> go.Figure:
    """Applies a colorful, modern Power BI / Excel white analytics aesthetic to a Plotly figure."""
    fig.update_layout(
        title=dict(
            text=f"<b>{title}</b>",
            font=dict(family="Inter, sans-serif", size=14, color="#1E293B"),
            x=0.02,
            y=0.96,
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#1E293B", size=12),
        margin=dict(l=20, r=20, t=50, b=20),
        height=height,
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            font_size=12,
            font_family="Inter, sans-serif",
            bordercolor="#DDE3EC",
        ),
        transition=dict(duration=600, easing="cubic-in-out"),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            linecolor="#DDE3EC",
            tickfont=dict(size=11, color="#64748B"),
            title_font=dict(size=12, color="#64748B"),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#EEF2F8",
            zeroline=False,
            linecolor="#DDE3EC",
            tickfont=dict(size=11, color="#64748B"),
            title_font=dict(size=12, color="#64748B"),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=11, color="#64748B"),
        ),
    )
    return fig


def generate_main_chart(df: pd.DataFrame, column_map: Dict[str, Optional[str]], domain: str = "Sales") -> Optional[go.Figure]:
    """Generates the animated primary hero analytics chart with vibrant domain coloring."""
    if df.empty:
        return None

    date_col = column_map.get("date")
    num_cols = get_numerical_columns(df)
    palette = get_domain_palette(domain)
    primary_color = palette[0]
    secondary_color = palette[1]

    # 1. Date + Numeric columns => Smooth Spline Animated Time Series
    if date_col and date_col in df.columns and num_cols:
        clean_dates = pd.to_datetime(df[date_col], errors="coerce")
        valid_df = df[clean_dates.notna()].copy()
        if len(valid_df) > 1:
            valid_df["_dt"] = clean_dates[clean_dates.notna()]
            primary_num = column_map.get("revenue") or column_map.get("income") or column_map.get("salary") or num_cols[0]
            
            monthly = aggregate_by_period(valid_df, "_dt", primary_num, "M")
            if len(monthly) >= 2:
                fig = go.Figure()
                
                # Check for secondary metric
                secondary_num = column_map.get("profit") or column_map.get("expense") or column_map.get("quantity")
                if secondary_num and secondary_num in valid_df.columns and secondary_num != primary_num:
                    monthly_sec = aggregate_by_period(valid_df, "_dt", secondary_num, "M")
                    
                    fig.add_trace(go.Bar(
                        x=monthly["period"], y=monthly[primary_num],
                        name=primary_num.replace("_", " ").title(),
                        marker=dict(color=primary_color, cornerradius=6),
                        hovertemplate=f"<b>%{{x|%b %Y}}</b><br>{primary_num.replace('_', ' ').title()}: %{{y:,.2f}}<extra></extra>",
                    ))
                    fig.add_trace(go.Scatter(
                        x=monthly_sec["period"], y=monthly_sec[secondary_num],
                        name=secondary_num.replace("_", " ").title(),
                        mode="lines+markers",
                        line=dict(width=3.5, color=secondary_color, shape="spline", smoothing=1.3),
                        marker=dict(size=8, color=secondary_color, line=dict(width=2, color="#FFFFFF")),
                        hovertemplate=f"<b>%{{x|%b %Y}}</b><br>{secondary_num.replace('_', ' ').title()}: %{{y:,.2f}}<extra></extra>",
                    ))
                    title = f"Monthly Performance: {primary_num.replace('_', ' ').title()} & {secondary_num.replace('_', ' ').title()}"
                else:
                    # Spline area chart with vibrant gradient fill
                    fig.add_trace(go.Scatter(
                        x=monthly["period"], y=monthly[primary_num],
                        mode="lines+markers",
                        name=primary_num.replace("_", " ").title(),
                        line=dict(width=3.5, color=primary_color, shape="spline", smoothing=1.3),
                        fill="tozeroy",
                        fillcolor="rgba(79, 70, 229, 0.14)",
                        marker=dict(size=8, color=primary_color, line=dict(width=2, color="#FFFFFF")),
                        hovertemplate=f"<b>%{{x|%b %Y}}</b><br>{primary_num.replace('_', ' ').title()}: %{{y:,.2f}}<extra></extra>",
                    ))
                    title = f"Trend Over Time: {primary_num.replace('_', ' ').title()}"
                
                return apply_chart_theme(fig, title=title, height=360)

    # 2. Categorical + Numeric (Multi-color bar chart)
    cat_col = column_map.get("department") or column_map.get("category") or column_map.get("region")
    if not cat_col:
        cat_cols = get_categorical_columns(df)
        if cat_cols:
            cat_col = cat_cols[0]

    if cat_col and cat_col in df.columns and num_cols:
        primary_num = column_map.get("salary") or column_map.get("revenue") or column_map.get("income") or num_cols[0]
        agg = df.groupby(cat_col)[primary_num].sum().reset_index().sort_values(primary_num, ascending=False).head(12)
        
        colors = [palette[i % len(palette)] for i in range(len(agg))]
        fig = go.Figure(go.Bar(
            x=agg[cat_col], y=agg[primary_num],
            marker=dict(color=colors, cornerradius=6),
            text=agg[primary_num].apply(lambda x: format_number(x) if abs(x) >= 1000 else f"{x:,.1f}"),
            textposition="outside",
            hovertemplate=f"<b>%{{x}}</b><br>{primary_num.replace('_', ' ').title()}: %{{y:,.2f}}<extra></extra>",
        ))
        title = f"{primary_num.replace('_', ' ').title()} by {cat_col.replace('_', ' ').title()}"
        return apply_chart_theme(fig, title=title, height=360)

    # 3. Fallback: Multi-color Histogram of first numeric column
    if num_cols:
        primary_num = num_cols[0]
        fig = px.histogram(
            df, x=primary_num, nbins=30,
            color_discrete_sequence=[primary_color]
        )
        title = f"Distribution: {primary_num.replace('_', ' ').title()}"
        return apply_chart_theme(fig, title=title, height=360)

    return None


def generate_dynamic_charts(df: pd.DataFrame, column_map: Dict[str, Optional[str]], domain: str = "Sales", theme_mode: str = "light") -> List[Dict[str, Any]]:
    """
    Intelligently generates colorful, diverse secondary charts tailored to dataset structure.
    """
    if df.empty:
        return []

    charts = []
    num_cols = get_numerical_columns(df)
    cat_cols = get_categorical_columns(df)
    palette = get_domain_palette(domain)

    primary_num = column_map.get("revenue") or column_map.get("salary") or column_map.get("income") or (num_cols[0] if num_cols else None)
    used_combos = set()

    # ==================== 1. Top Entities / Categories (Multi-color Horizontal Bar) ====================
    entity_col = column_map.get("product") or column_map.get("employee") or column_map.get("customer") or column_map.get("region") or column_map.get("department")
    if not entity_col and cat_cols:
        for c in cat_cols:
            if df[c].nunique() >= 3:
                entity_col = c
                break

    if entity_col and entity_col in df.columns and primary_num and primary_num in df.columns:
        agg = df.groupby(entity_col)[primary_num].sum().reset_index().sort_values(primary_num, ascending=True).tail(8)
        if len(agg) >= 2:
            colors = [palette[i % len(palette)] for i in range(len(agg))]
            fig = go.Figure(go.Bar(
                x=agg[primary_num], y=agg[entity_col],
                orientation="h",
                marker=dict(color=colors, cornerradius=6),
                text=agg[primary_num].apply(lambda x: format_currency(x) if "sales" in domain.lower() or "revenue" in primary_num.lower() or "salary" in primary_num.lower() else format_number(x)),
                textposition="outside",
                hovertemplate=f"<b>%{{y}}</b><br>{primary_num.replace('_', ' ').title()}: %{{x:,.2f}}<extra></extra>",
            ))
            apply_chart_theme(fig, title=f"Top {entity_col.replace('_', ' ').title()} by {primary_num.replace('_', ' ').title()}", height=330)
            charts.append({"title": f"Top {entity_col.replace('_', ' ').title()}", "fig": fig})
            used_combos.add((entity_col, primary_num))

    # ==================== 2. Low-Cardinality / Donut with pulled leader wedge ====================
    donut_col = column_map.get("status") or column_map.get("channel") or column_map.get("gender")
    if not donut_col:
        for c in cat_cols:
            if c != entity_col and 2 <= df[c].nunique() <= 8:
                donut_col = c
                break

    if donut_col and donut_col in df.columns:
        if primary_num and primary_num in df.columns:
            agg = df.groupby(donut_col)[primary_num].sum().reset_index().sort_values(primary_num, ascending=False).head(8)
            val_col = primary_num
        else:
            agg = df[donut_col].value_counts().reset_index()
            agg.columns = [donut_col, "count"]
            val_col = "count"

        if len(agg) >= 2:
            pull_list = [0.05 if i == 0 else 0 for i in range(len(agg))]
            fig = go.Figure(go.Pie(
                labels=agg[donut_col], values=agg[val_col],
                hole=0.55,
                pull=pull_list,
                marker=dict(colors=palette[:len(agg)], line=dict(color="#FFFFFF", width=2.5)),
                hovertemplate=f"<b>%{{label}}</b><br>Value: %{{value:,.2f}}<br>%{{percent}}<extra></extra>",
                textinfo="percent+label",
                textfont=dict(size=11, family="Inter, sans-serif"),
            ))
            apply_chart_theme(fig, title=f"Breakdown by {donut_col.replace('_', ' ').title()}", height=330)
            fig.update_layout(showlegend=True, legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5))
            charts.append({"title": f"{donut_col.replace('_', ' ').title()} Distribution", "fig": fig})
            used_combos.add((donut_col, val_col))

    # ==================== 3. Cross-Dimensional Grouped Bar (e.g. Dept x Location or Cat x Channel) ====================
    if len(cat_cols) >= 2 and primary_num:
        cat1 = cat_cols[0]
        cat2 = cat_cols[1]
        # Choose 2 suitable columns with low/medium cardinality
        candidates = [c for c in cat_cols if 2 <= df[c].nunique() <= 8]
        if len(candidates) >= 2:
            cat1, cat2 = candidates[0], candidates[1]
            cross_agg = df.groupby([cat1, cat2])[primary_num].sum().reset_index()
            fig = px.bar(
                cross_agg, x=cat1, y=primary_num, color=cat2,
                barmode="group",
                color_discrete_sequence=palette,
            )
            fig.update_traces(marker=dict(cornerradius=4))
            apply_chart_theme(fig, title=f"{primary_num.replace('_', ' ').title()}: {cat1.replace('_', ' ').title()} by {cat2.replace('_', ' ').title()}", height=330)
            charts.append({"title": f"{cat1.replace('_', ' ').title()} x {cat2.replace('_', ' ').title()}", "fig": fig})
            used_combos.add((cat1, cat2))

    # ==================== 4. Secondary Categorical / Department / Region ====================
    sec_cat = None
    for c in [column_map.get("category"), column_map.get("region"), column_map.get("department"), column_map.get("channel")]:
        if c and c in df.columns and c not in (entity_col, donut_col) and (c, primary_num) not in used_combos:
            sec_cat = c
            break
    if not sec_cat:
        for c in cat_cols:
            if c not in (entity_col, donut_col) and 2 <= df[c].nunique() <= 20 and (c, primary_num) not in used_combos:
                sec_cat = c
                break

    if sec_cat and sec_cat in df.columns and primary_num and primary_num in df.columns:
        agg = df.groupby(sec_cat)[primary_num].sum().reset_index().sort_values(primary_num, ascending=False).head(8)
        if len(agg) >= 2:
            colors = [palette[(i+2) % len(palette)] for i in range(len(agg))]
            fig = go.Figure(go.Bar(
                x=agg[sec_cat], y=agg[primary_num],
                marker=dict(color=colors, cornerradius=6),
                text=agg[primary_num].apply(lambda x: format_number(x)),
                textposition="outside",
                hovertemplate=f"<b>%{{x}}</b><br>{primary_num.replace('_', ' ').title()}: %{{y:,.2f}}<extra></extra>",
            ))
            apply_chart_theme(fig, title=f"{primary_num.replace('_', ' ').title()} by {sec_cat.replace('_', ' ').title()}", height=330)
            charts.append({"title": f"{sec_cat.replace('_', ' ').title()} Analysis", "fig": fig})
            used_combos.add((sec_cat, primary_num))

    # ==================== 5. Distribution Box Plot / Histogram ====================
    hist_num = None
    for n in num_cols:
        if n in [column_map.get("age"), column_map.get("experience"), column_map.get("quantity"), column_map.get("profit"), column_map.get("salary")]:
            hist_num = n
            break
    if not hist_num and num_cols:
        hist_num = num_cols[-1] if len(num_cols) > 1 else num_cols[0]

    if hist_num and hist_num in df.columns:
        # Box plot by category if categorical exists, else histogram
        if cat_cols and df[cat_cols[0]].nunique() <= 6:
            fig = px.box(
                df, x=cat_cols[0], y=hist_num, color=cat_cols[0],
                color_discrete_sequence=palette,
            )
            apply_chart_theme(fig, title=f"{hist_num.replace('_', ' ').title()} Spread by {cat_cols[0].replace('_', ' ').title()}", height=330)
            fig.update_layout(showlegend=False)
            charts.append({"title": f"{hist_num.replace('_', ' ').title()} Spread", "fig": fig})
        else:
            fig = px.histogram(
                df, x=hist_num, nbins=25,
                color_discrete_sequence=[palette[2]]
            )
            apply_chart_theme(fig, title=f"Distribution: {hist_num.replace('_', ' ').title()}", height=330)
            charts.append({"title": f"{hist_num.replace('_', ' ').title()} Distribution", "fig": fig})

    # ==================== 6. Multi-color Correlation / Scatter ====================
    if len(num_cols) >= 2:
        x_num, y_num = num_cols[0], num_cols[1]
        if column_map.get("quantity") and column_map.get("revenue"):
            x_num, y_num = column_map["quantity"], column_map["revenue"]
        elif column_map.get("experience") and column_map.get("salary"):
            x_num, y_num = column_map["experience"], column_map["salary"]
        elif column_map.get("income") and column_map.get("expense"):
            x_num, y_num = column_map["expense"], column_map["income"]

        if x_num in df.columns and y_num in df.columns and (x_num, y_num) not in used_combos:
            sample_df = df.dropna(subset=[x_num, y_num]).head(300)
            color_var = cat_cols[0] if (cat_cols and df[cat_cols[0]].nunique() <= 7) else None
            
            if color_var:
                fig = px.scatter(
                    sample_df, x=x_num, y=y_num, color=color_var,
                    color_discrete_sequence=palette,
                )
            else:
                fig = px.scatter(
                    sample_df, x=x_num, y=y_num,
                    color_discrete_sequence=[palette[3]],
                )
            fig.update_traces(marker=dict(size=9, opacity=0.82, line=dict(width=1.5, color="#FFFFFF")))
            apply_chart_theme(fig, title=f"Correlation: {y_num.replace('_', ' ').title()} vs {x_num.replace('_', ' ').title()}", height=330)
            charts.append({"title": f"Correlation Analysis", "fig": fig})

    return charts
