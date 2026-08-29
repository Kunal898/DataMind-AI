import pandas as pd
import numpy as np
import re
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime
import streamlit as st

THEME = {
    "light": {
        "bg": "#F7F9FC",
        "card_bg": "#FFFFFF",
        "text": "#1F2937",
        "text_secondary": "#64748B",
        "border": "#D9E1EA",
        "accent": "#4472C4",
        "success": "#70AD47",
        "danger": "#C00000",
        "warning": "#FFC000",
        "info": "#4472C4",
        "chart_colors": [
            "#4472C4", "#ED7D31", "#70AD47", "#FFC000",
            "#5B9BD5", "#A5A5A5", "#264478", "#9E480E",
            "#632523", "#4F81BD", "#8B5CF6", "#EC4899"
        ],
    },
}

SEMANTIC_MAPPINGS = {
    # Sales / Revenue
    "revenue": [
        "revenue", "sales", "total_sales", "amount", "total_amount", "income",
        "total_revenue", "gross_revenue", "net_revenue", "turnover", "sales_amount",
        "order_value", "transaction_amount", "payment", "total_payment", "price",
        "total_price", "gmv", "net_sales", "sales_value", "order_amount",
        "invoice_amount", "billing_amount", "total", "grand_total", "subtotal",
        "amount_inr", "amount_usd", "sale_price", "selling_price", "value",
    ],
    "profit": [
        "profit", "net_profit", "gross_profit", "margin", "profit_margin",
        "earnings", "net_income", "operating_profit", "profit_amount",
        "gross_margin", "net_margin", "profit_per_unit", "margin_amount",
    ],
    "quantity": [
        "quantity", "qty", "units", "unit_sales", "volume", "count",
        "no_of_units", "number_of_units", "items_sold", "qty_sold",
        "order_qty", "item_qty", "qty_invoiced", "shipped_qty", "score",
    ],
    "order_id": [
        "order_id", "orderid", "order", "transaction_id", "txn_id",
        "invoice_id", "invoice", "sales_id", "sale_id", "receipt_id",
        "order_no", "order_number", "reference", "ref_no", "po_no",
        "order_code", "transaction_no", "id",
    ],
    "customer": [
        "customer", "customer_name", "client", "client_name", "buyer",
        "user", "user_name", "account", "account_name", "consumer",
        "patron", "cust_name", "cust_id", "customer_id", "user_id",
        "client_id", "buyer_id", "member_id", "name", "full_name",
    ],
    "product": [
        "product", "product_name", "item", "item_name", "sku", "sku_name",
        "service", "service_name", "goods", "merchandise",
        "product_id", "item_id", "sku_id", "style", "style_id",
        "item_code", "product_code", "goods_name", "title",
    ],
    "category": [
        "category", "cat", "product_category", "item_category", "group",
        "segment", "type", "class", "department", "division", "sector",
        "product_type", "item_type", "category_name", "main_category",
        "sub_category", "product_group", "item_group", "genre",
    ],
    "region": [
        "region", "location", "area", "state", "city", "country",
        "territory", "zone", "province", "district", "market",
        "branch", "store", "shop", "state_name", "city_name",
        "ship_state", "ship_city", "ship_country", "ship_region",
        "billing_state", "billing_city", "delivery_region", "office_location",
    ],
    "date": [
        "date", "order_date", "transaction_date", "purchase_date", "created_date",
        "created_at", "updated_at", "timestamp", "time", "dt", "day",
        "sales_date", "invoice_date", "payment_date", "ship_date",
        "delivery_date", "order_timestamp", "order_dt", "transaction_dt",
        "date_of_order", "order_day", "transaction_time", "joining_date", "hire_date",
    ],
    "cost": [
        "cost", "cogs", "cost_of_goods", "expense", "expenses", "spend",
        "spending", "outgo", "purchase_cost", "total_cost", "unit_cost",
        "landing_cost", "freight", "shipping_cost", "handling_cost", "total_expense",
    ],
    "status": [
        "status", "order_status", "delivery_status", "fulfilment_status",
        "order_state", "shipment_status", "ticket_status",
        "return_status", "refund_status", "cancel_status", "employment_status",
    ],
    "channel": [
        "channel", "sales_channel", "order_channel", "source", "medium",
        "platform", "marketplace", "store_type", "channel_name",
        "sales_source", "order_source", "fulfilment_channel", "mode",
    ],
    "gender": [
        "gender", "sex", "customer_gender", "buyer_gender", "user_gender",
    ],
    "age_group": [
        "age_group", "age_group_name", "age_bracket", "age_range",
        "age_segment", "age_band", "customer_age_group",
    ],
    "size": [
        "size", "product_size", "item_size", "cloth_size", "shoe_size",
        "size_name", "variant_size",
    ],
    "customer_id": [
        "customer_id", "cust_id", "client_id", "buyer_id", "user_id",
        "account_id", "member_id", "consumer_id", "patron_id",
    ],
    "age": [
        "age", "customer_age", "buyer_age", "user_age", "age_years",
        "customer_age_years", "employee_age",
    ],
    # HR specific
    "employee": [
        "employee", "employee_name", "emp_name", "staff_name", "worker", "person",
    ],
    "employee_id": [
        "employee_id", "emp_id", "staff_id", "worker_id", "badge_id",
    ],
    "salary": [
        "salary", "compensation", "annual_salary", "monthly_salary", "wage", "pay", "base_pay", "ctc",
    ],
    "department": [
        "department", "dept", "team", "business_unit", "dept_name", "unit",
    ],
    "experience": [
        "experience", "exp", "years_of_experience", "yoe", "tenure", "service_years",
    ],
    "rating": [
        "rating", "performance_rating", "score", "performance_score", "evaluation",
    ],
    # Finance specific
    "income": [
        "income", "total_income", "inflow", "credit", "credits", "revenue_received",
    ],
    "expense": [
        "expense", "expenses", "total_expense", "outflow", "debit", "debits", "spending",
    ],
    "balance": [
        "balance", "account_balance", "net_balance", "cash_flow",
    ],
}


def normalize_name(name: str) -> str:
    return re.sub(r"[_\-/\s]+", " ", str(name).strip().lower()).strip()


def detect_column_type(df: pd.DataFrame) -> Dict[str, Optional[str]]:
    columns = {normalize_name(col): col for col in df.columns}
    detected = {}
    for semantic, candidates in SEMANTIC_MAPPINGS.items():
        for cand in candidates:
            norm_cand = normalize_name(cand)
            if norm_cand in columns:
                detected[semantic] = columns[norm_cand]
                break
    return detected


def get_theme_colors(theme_mode: str = "light") -> Dict:
    return THEME.get("light", THEME["light"])


def clean_numeric_value(val):
    if pd.isna(val):
        return np.nan
    if isinstance(val, (int, float, np.integer, np.floating)):
        return float(val)
    s = str(val).strip()
    s = re.sub(r"[₹$,€£¥\s]", "", s)
    s = s.replace(",", "")
    if "%" in s:
        s = s.replace("%", "")
        try:
            return float(s) / 100.0
        except ValueError:
            return np.nan
    try:
        return float(s)
    except ValueError:
        return np.nan


def load_data(file) -> Tuple[pd.DataFrame, str]:
    filename = file.name if hasattr(file, "name") else "uploaded_data"
    ext = filename.split(".")[-1].lower()
    if ext in ("xlsx", "xls"):
        df = pd.read_excel(file, engine="openpyxl" if ext == "xlsx" else None)
    elif ext == "csv":
        try:
            df = pd.read_csv(file)
        except UnicodeDecodeError:
            file.seek(0)
            df = pd.read_csv(file, encoding="latin1")
    elif ext == "pdf":
        df = _load_pdf(file)
    else:
        raise ValueError(f"Unsupported file format: {ext}")
    df.columns = [str(c).strip() for c in df.columns]
    df = df.dropna(how="all").reset_index(drop=True)
    return df, filename


def _load_pdf(file) -> pd.DataFrame:
    import pdfplumber
    import io
    tables = []
    with pdfplumber.open(io.BytesIO(file.read())) as pdf:
        for page in pdf.pages:
            extracted = page.extract_table()
            if extracted and len(extracted) > 1:
                header = extracted[0]
                data = extracted[1:]
                df = pd.DataFrame(data, columns=header)
                tables.append(df)
    if not tables:
        raise ValueError("No tables found in PDF.")
    combined = pd.concat(tables, ignore_index=True)
    return combined


def clean_data(df: pd.DataFrame, col_map: Dict[str, Optional[str]]) -> pd.DataFrame:
    df = df.copy()
    
    # 1. Clean dates
    date_col = col_map.get("date")
    if date_col and date_col in df.columns:
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    else:
        # Try finding any column with 'date' or 'time' in name
        for col in df.columns:
            if any(k in col.lower() for k in ["date", "time", "day", "month", "year", "created", "hire"]):
                converted = pd.to_datetime(df[col], errors="coerce")
                if converted.notna().sum() > len(df) * 0.6:
                    df[col] = converted
                    if not col_map.get("date"):
                        col_map["date"] = col

    # 2. Clean numeric strings (currency, commas, percentage)
    for col in df.columns:
        if df[col].dtype == "object":
            sample = df[col].dropna().head(20).astype(str)
            if sample.str.contains(r"[₹$,€£¥%]").any():
                converted = df[col].apply(clean_numeric_value)
                if converted.notna().sum() > len(df) * 0.5:
                    df[col] = converted
                    continue
            try:
                converted = pd.to_numeric(df[col].astype(str).str.replace(",", ""), errors="coerce")
                if converted.notna().sum() > len(df) * 0.6:
                    df[col] = converted
            except Exception:
                pass

    # 3. Specific mapped numeric columns fillna
    for key in ["revenue", "profit", "quantity", "cost", "salary", "income", "expense", "balance", "age", "experience"]:
        col = col_map.get(key)
        if col and col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    return df


def get_numerical_columns(df: pd.DataFrame) -> List[str]:
    return df.select_dtypes(include=[np.number]).columns.tolist()


def get_categorical_columns(df: pd.DataFrame) -> List[str]:
    return df.select_dtypes(include=["object", "category", "string"]).columns.tolist()


def get_date_columns(df: pd.DataFrame) -> List[str]:
    return [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])]


def get_summary_stats(df: pd.DataFrame, col: str) -> Dict:
    s = df[col].dropna()
    if s.empty:
        return {}
    return {
        "count": int(s.count()),
        "mean": float(s.mean()),
        "median": float(s.median()),
        "std": float(s.std()) if len(s) > 1 else 0.0,
        "min": float(s.min()),
        "max": float(s.max()),
        "q1": float(s.quantile(0.25)),
        "q3": float(s.quantile(0.75)),
    }


def detect_anomalies_iqr(df: pd.DataFrame, col: str) -> List[Dict]:
    if col not in df.columns:
        return []
    s = df[col].dropna()
    if len(s) < 4:
        return []
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    if iqr == 0:
        return []
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    outliers = df[(df[col] < lower) | (df[col] > upper)]
    return outliers.to_dict("records")


def detect_anomalies_zscore(df: pd.DataFrame, col: str, threshold: float = 3.0) -> List[Dict]:
    if col not in df.columns:
        return []
    s = df[col].dropna()
    if len(s) < 3:
        return []
    mean, std = s.mean(), s.std()
    if std == 0:
        return []
    z = (df[col] - mean) / std
    outliers = df[abs(z) > threshold]
    return outliers.to_dict("records")


def aggregate_by_period(
    df: pd.DataFrame, date_col: str, value_col: str, period: str = "M"
) -> pd.DataFrame:
    if date_col not in df.columns or value_col not in df.columns or df.empty:
        return pd.DataFrame(columns=["period", value_col])
    
    clean_dates = pd.to_datetime(df[date_col], errors="coerce")
    valid_mask = clean_dates.notna()
    if valid_mask.sum() == 0:
        return pd.DataFrame(columns=["period", value_col])
        
    temp_df = df[valid_mask].copy()
    temp_df["_dt"] = clean_dates[valid_mask]
    
    if period == "D":
        g = temp_df.groupby(temp_df["_dt"].dt.date)[value_col].sum().reset_index()
        g.columns = ["period", value_col]
    elif period == "W":
        g = temp_df.groupby(temp_df["_dt"].dt.to_period("W"))[value_col].sum()
        g.index.name = "period"
        g = g.reset_index()
        g["period"] = g["period"].dt.start_time
        g = g[["period", value_col]]
    elif period == "M":
        g = temp_df.groupby(temp_df["_dt"].dt.to_period("M"))[value_col].sum()
        g.index.name = "period"
        g = g.reset_index()
        g["period"] = g["period"].dt.to_timestamp()
        g = g[["period", value_col]]
    elif period == "Q":
        g = temp_df.groupby(temp_df["_dt"].dt.to_period("Q"))[value_col].sum()
        g.index.name = "period"
        g = g.reset_index()
        g["period"] = g["period"].dt.to_timestamp()
        g = g[["period", value_col]]
    elif period == "Y":
        g = temp_df.groupby(temp_df["_dt"].dt.to_period("Y"))[value_col].sum()
        g.index.name = "period"
        g = g.reset_index()
        g["period"] = g["period"].dt.to_timestamp()
        g = g[["period", value_col]]
    else:
        g = temp_df.groupby(temp_df["_dt"].dt.to_period("M"))[value_col].sum()
        g.index.name = "period"
        g = g.reset_index()
        g["period"] = g["period"].dt.to_timestamp()
        g = g[["period", value_col]]
    return g


def infer_domain(df: pd.DataFrame, col_map: Dict[str, Optional[str]]) -> str:
    keywords = {
        "Sales": ["revenue", "sales", "order", "product", "customer", "region", "channel", "amount", "qty", "quantity", "price", "unit_price", "discount"],
        "HR / Employees": ["employee", "salary", "department", "hire", "position", "experience", "emp", "staff", "wage", "worker", "tenure", "job_role", "gender", "age"],
        "Finance": ["profit", "income", "expense", "expenses", "debit", "credit", "transaction", "balance", "cost", "tax", "budget", "cash_flow", "cogs"],
        "E-Commerce": ["product", "order", "customer", "category", "cart", "sku", "channel", "shipment", "delivery", "payment"],
        "Healthcare": ["patient", "diagnosis", "treatment", "doctor", "hospital", "medical", "disease", "dosage", "admission"],
        "Education": ["student", "course", "grade", "teacher", "exam", "score", "marks", "school", "university", "faculty"],
        "Inventory / Logistics": ["stock", "inventory", "warehouse", "supplier", "sku", "shipment", "freight", "logistics"],
        "Marketing": ["campaign", "impression", "click", "conversion", "lead", "cpc", "roas", "ctr", "ad_spend"],
    }
    scores = {k: 0 for k in keywords}
    
    # Check mapped columns and all df columns
    all_col_names = [str(c).lower() for c in df.columns]
    
    for semantic, col in col_map.items():
        if col:
            col_lower = col.lower()
            for domain, kws in keywords.items():
                for kw in kws:
                    if kw in col_lower or kw in semantic.lower():
                        scores[domain] += 2

    for col_lower in all_col_names:
        for domain, kws in keywords.items():
            for kw in kws:
                if kw in col_lower:
                    scores[domain] += 1

    best = max(scores, key=scores.get)
    if scores[best] <= 1:
        return "General Analytics"
    return best


def calculate_data_quality(df: pd.DataFrame) -> Dict:
    total_cells = df.shape[0] * df.shape[1]
    missing = int(df.isna().sum().sum())
    duplicates = int(df.duplicated().sum())
    empty_rows = int(df.isna().all(axis=1).sum())
    empty_cols = int(df.isna().all(axis=0).sum())
    constant_cols = 0
    for col in df.columns:
        if df[col].nunique() <= 1:
            constant_cols += 1

    missing_pct = (missing / total_cells * 100) if total_cells > 0 else 0
    dup_pct = (duplicates / len(df) * 100) if len(df) > 0 else 0

    score = 100
    score -= int(missing_pct * 0.5)
    score -= int(dup_pct * 0.5)
    score -= int(empty_rows * 0.1)
    score -= empty_cols * 2
    score -= constant_cols * 2
    score = max(0, min(100, score))

    return {
        "score": score,
        "total_cells": total_cells,
        "missing": missing,
        "missing_pct": round(missing_pct, 2),
        "duplicates": duplicates,
        "duplicate_pct": round(dup_pct, 2),
        "empty_rows": empty_rows,
        "empty_cols": empty_cols,
        "constant_cols": constant_cols,
        "rows": len(df),
        "columns": len(df.columns),
    }


def derive_month_from_date(df: pd.DataFrame, date_col: str) -> pd.Series:
    clean = pd.to_datetime(df[date_col], errors="coerce")
    return clean.dt.strftime("%B")


def derive_age_groups(age_series: pd.Series) -> pd.Series:
    def group(age):
        if pd.isna(age):
            return "Unknown"
        try:
            age = float(age)
            if age < 18:
                return "0-17"
            elif age < 26:
                return "18-25"
            elif age < 36:
                return "26-35"
            elif age < 51:
                return "36-50"
            else:
                return "51+"
        except Exception:
            return "Unknown"
    return age_series.apply(group)


def get_unique_sorted(df: pd.DataFrame, col: str) -> List[str]:
    if col not in df.columns:
        return []
    vals = df[col].dropna().unique().tolist()
    try:
        vals.sort()
    except TypeError:
        vals = [str(v) for v in vals]
        vals.sort()
    return vals
