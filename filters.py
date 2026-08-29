import streamlit as st
import pandas as pd
from typing import Dict, List, Optional, Any, Tuple
from data_utils import get_unique_sorted, derive_month_from_date, derive_age_groups, get_categorical_columns


def get_dynamic_slicer_configs(df: pd.DataFrame, col_map: Dict[str, Optional[str]]) -> List[Dict[str, Any]]:
    """
    Inspects the dataframe and returns a list of candidate slicer configurations.
    Automatically includes:
    1. Date column -> Month slicer
    2. Categorical & low-cardinality columns (2 <= nunique <= 40)
    """
    configs = []
    seen_cols = set()

    # 1. Month slicer if date column exists
    date_col = col_map.get("date")
    if not date_col:
        for c in df.columns:
            if pd.api.types.is_datetime64_any_dtype(df[c]) or "date" in str(c).lower():
                date_col = c
                break

    if date_col and date_col in df.columns:
        clean_dates = pd.to_datetime(df[date_col], errors="coerce")
        if clean_dates.notna().sum() > 0:
            configs.append({
                "key": "month",
                "label": "Month",
                "column": date_col,
                "is_date": True,
            })
            seen_cols.add(date_col)

    # 2. Priority semantic columns if they exist in df
    priority_keys = ["category", "department", "region", "channel", "status", "gender", "age_group"]
    for pkey in priority_keys:
        col = col_map.get(pkey)
        if col and col in df.columns and col not in seen_cols:
            nu = df[col].nunique()
            if 2 <= nu <= 50:
                configs.append({
                    "key": pkey,
                    "label": col.replace("_", " ").title(),
                    "column": col,
                    "is_date": False,
                })
                seen_cols.add(col)

    # 3. Any other categorical or object columns with 2 to 40 unique values
    for col in df.columns:
        if col not in seen_cols:
            if df[col].dtype == "object" or df[col].dtype == "category" or df[col].dtype == "string":
                nu = df[col].nunique()
                if 2 <= nu <= 35:
                    key = f"col_{col.lower().replace(' ', '_')}"
                    configs.append({
                        "key": key,
                        "label": col.replace("_", " ").title(),
                        "column": col,
                        "is_date": False,
                    })
                    seen_cols.add(col)

    # Limit to top 8 slicers for optimal UI display
    return configs[:8]


def _get_slicer_options(df: pd.DataFrame, config: Dict) -> List[str]:
    col = config.get("column")
    if not col or col not in df.columns:
        return []

    if config.get("is_date"):
        clean_dates = pd.to_datetime(df[col], errors="coerce")
        valid = clean_dates.dropna()
        if valid.empty:
            return []
        months = valid.dt.strftime("%B").unique().tolist()
        # Sort months chronologically if possible
        month_order = [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]
        return [m for m in month_order if m in months]

    return get_unique_sorted(df, col)


def render_slicer(df: pd.DataFrame, config: Dict) -> List[str]:
    slicer_key = config["key"]
    label = config["label"]
    options = _get_slicer_options(df, config)
    if not options:
        return []

    session_key = f"slicer_{slicer_key}"
    if session_key not in st.session_state:
        st.session_state[session_key] = []

    selected = st.session_state[session_key]
    all_label = "All"

    st.markdown(f"""
    <div class="slicer-panel animate-slide">
        <div class="slicer-header">
            <div class="slicer-title">{label}</div>
        </div>
        <div class="slicer-body">
    """, unsafe_allow_html=True)

    display_options = [all_label] + options
    for opt in display_options:
        is_selected = (opt == all_label and not selected) or (opt in selected)
        selected_class = "selected" if is_selected else ""
        check_mark = "✓" if is_selected else ""
        btn_label = f"{check_mark} {opt}" if is_selected else f"  {opt}"
        if st.button(
            btn_label,
            key=f"slicer_btn_{slicer_key}_{opt}",
            help=f"Filter by {label}: {opt}",
            use_container_width=True,
        ):
            if opt == all_label:
                st.session_state[session_key] = []
            else:
                current = st.session_state.get(session_key, [])
                if opt in current:
                    new = [v for v in current if v != opt]
                else:
                    new = current + [opt]
                st.session_state[session_key] = new
            st.rerun()

    st.markdown("</div></div>", unsafe_allow_html=True)
    return st.session_state.get(session_key, [])


def render_all_slicers(df: pd.DataFrame, col_map: Dict[str, Optional[str]]) -> Dict[str, List[str]]:
    """
    Renders dynamic Excel-style slicers tailored to the uploaded dataset.
    """
    filters = {}
    configs = get_dynamic_slicer_configs(df, col_map)
    st.session_state["_active_slicer_configs"] = configs
    
    for config in configs:
        selected = render_slicer(df, config)
        if selected:
            filters[config["key"]] = selected
    return filters


def apply_filters(df: pd.DataFrame, filters: Dict[str, List[str]], col_map: Dict[str, Optional[str]]) -> pd.DataFrame:
    """
    Applies active filters to the dataframe. Ensures filtered_df is the single source of truth.
    """
    fdf = df.copy()
    if fdf.empty or not filters:
        return fdf

    configs = st.session_state.get("_active_slicer_configs", [])
    config_dict = {c["key"]: c for c in configs}

    for slicer_key, selected_values in filters.items():
        if not selected_values:
            continue
        if isinstance(selected_values, str):
            selected_values = [selected_values]
        if not selected_values:
            continue

        cfg = config_dict.get(slicer_key)
        
        # 1. Month filter
        if slicer_key == "month" or (cfg and cfg.get("is_date")):
            col = cfg["column"] if cfg else col_map.get("date")
            if col and col in fdf.columns:
                clean_dates = pd.to_datetime(fdf[col], errors="coerce")
                mask = clean_dates.dt.strftime("%B").isin(selected_values)
                fdf = fdf[mask]
            continue

        # 2. Check config column
        if cfg and cfg.get("column") in fdf.columns:
            target_col = cfg["column"]
            fdf = fdf[fdf[target_col].isin(selected_values)]
            continue

        # 3. Check semantic mapping
        semantic_col = col_map.get(slicer_key)
        if semantic_col and semantic_col in fdf.columns:
            fdf = fdf[fdf[semantic_col].isin(selected_values)]
            continue

        # 4. Direct column match in df
        for col in fdf.columns:
            if col.lower() == slicer_key.lower() or f"col_{col.lower().replace(' ', '_')}" == slicer_key:
                fdf = fdf[fdf[col].isin(selected_values)]
                break

    return fdf


def clear_all_filters():
    for key in list(st.session_state.keys()):
        if key.startswith("slicer_"):
            del st.session_state[key]
    st.session_state["current_filters"] = {}


def get_active_filter_summary(df: pd.DataFrame, filters: Dict[str, List[str]], col_map: Dict[str, Optional[str]]) -> Tuple[List[Tuple[str, str]], int, int]:
    active = []
    configs = st.session_state.get("_active_slicer_configs", [])
    config_dict = {c["key"]: c for c in configs}

    for slicer_key, values in filters.items():
        if values:
            cfg = config_dict.get(slicer_key)
            label = cfg["label"] if cfg else slicer_key.replace("_", " ").title()
            for v in values:
                active.append((label, str(v)))

    total_rows = len(df)
    filtered_rows = len(apply_filters(df, filters, col_map))
    return active, filtered_rows, total_rows
