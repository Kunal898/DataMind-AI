import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from data_utils import (
    get_numerical_columns, get_categorical_columns, get_date_columns,
    aggregate_by_period
)


def format_number(val, prefix="", suffix=""):
    if pd.isna(val) or val is None:
        return f"{prefix}N/A{suffix}"
    if isinstance(val, (int, float, np.integer, np.floating)):
        abs_v = abs(val)
        if abs_v >= 1e7:
            return f"{prefix}{val/1e7:.2f}Cr{suffix}"
        elif abs_v >= 1e5:
            return f"{prefix}{val/1e5:.2f}L{suffix}"
        elif abs_v >= 1e3:
            return f"{prefix}{val/1e3:.2f}K{suffix}"
        else:
            return f"{prefix}{val:,.0f}{suffix}"
    return f"{prefix}{str(val)}{suffix}"


def format_currency(val, symbol="₹"):
    if pd.isna(val) or val is None:
        return "N/A"
    if isinstance(val, (int, float, np.integer, np.floating)):
        abs_v = abs(val)
        if abs_v >= 1e7:
            return f"{symbol}{val/1e7:.2f} Cr"
        elif abs_v >= 1e5:
            return f"{symbol}{val/1e5:.2f} L"
        elif abs_v >= 1e3:
            return f"{symbol}{val/1e3:.2f}K"
        else:
            return f"{symbol}{val:,.2f}" if abs_v < 100 else f"{symbol}{val:,.0f}"
    return str(val)


def _compute_delta_and_sparkline(df: pd.DataFrame, date_col: str, metric_col: str, is_count=False) -> Tuple[Optional[str], Optional[List[float]]]:
    if not date_col or date_col not in df.columns or df.empty:
        return None, None
    
    try:
        clean_dates = pd.to_datetime(df[date_col], errors="coerce")
        valid = df[clean_dates.notna()].copy()
        valid["_dt"] = clean_dates[clean_dates.notna()]
        if len(valid) < 2:
            return None, None
        
        if is_count:
            monthly = valid.groupby(valid["_dt"].dt.to_period("M")).size().reset_index(name="val")
        else:
            if metric_col not in valid.columns:
                return None, None
            monthly = valid.groupby(valid["_dt"].dt.to_period("M"))[metric_col].sum().reset_index(name="val")
        
        if len(monthly) < 2:
            return None, None
            
        spark = monthly["val"].tolist()[-12:]
        last_val = spark[-1]
        prev_val = spark[-2]
        
        delta = None
        if prev_val != 0:
            pct_change = ((last_val - prev_val) / abs(prev_val)) * 100
            arrow = "↑" if pct_change > 0 else "↓"
            delta = f"{arrow} {abs(pct_change):.1f}% vs prev period"
        
        return delta, spark
    except Exception:
        return None, None


def generate_kpis(df: pd.DataFrame, column_map: Dict[str, Optional[str]], domain: str = "Sales") -> List[Dict[str, Any]]:
    """
    Dynamically inspects the actual dataframe, detected columns, and domain to produce vibrant, stylized KPIs.
    """
    if df.empty:
        return []

    kpis = []
    date_col = column_map.get("date")
    num_cols = get_numerical_columns(df)
    cat_cols = get_categorical_columns(df)
    
    domain_lower = domain.lower()

    # Color tokens for KPI cards
    PALETTE_COLORS = [
        {"color": "#3B82F6", "tint": "#EFF6FF", "border": "#BFDBFE"},  # Blue
        {"color": "#10B981", "tint": "#ECFDF5", "border": "#A7F3D0"},  # Green
        {"color": "#8B5CF6", "tint": "#F5F3FF", "border": "#DDD6FE"},  # Purple
        {"color": "#F59E0B", "tint": "#FFFBEB", "border": "#FDE68A"},  # Amber
        {"color": "#EC4899", "tint": "#FDF2F8", "border": "#FBCFE8"},  # Pink
        {"color": "#06B6D4", "tint": "#ECFEFF", "border": "#A5F3FC"},  # Cyan
    ]

    # ==================== 1. HR / EMPLOYEES ====================
    if "hr" in domain_lower or "employee" in domain_lower:
        emp_col = column_map.get("employee") or column_map.get("employee_id") or column_map.get("customer")
        if emp_col and emp_col in df.columns:
            cnt = df[emp_col].nunique()
            delta, spark = _compute_delta_and_sparkline(df, date_col, emp_col, is_count=True)
            kpis.append({
                "title": "Total Headcount", "icon": "👥",
                "value": cnt, "display_val": f"{cnt:,}", "key": "employees",
                "delta": delta, "spark_data": spark,
                "accent": "#6366F1", "tint": "#EEF2FF", "border": "#C7D2FE"
            })
        else:
            cnt = len(df)
            kpis.append({
                "title": "Total Employees", "icon": "👥",
                "value": cnt, "display_val": f"{cnt:,}", "key": "employees",
                "delta": None, "spark_data": None,
                "accent": "#6366F1", "tint": "#EEF2FF", "border": "#C7D2FE"
            })

        sal_col = column_map.get("salary") or column_map.get("revenue") or column_map.get("cost")
        if sal_col and sal_col in df.columns:
            avg_sal = df[sal_col].mean()
            tot_sal = df[sal_col].sum()
            delta, spark = _compute_delta_and_sparkline(df, date_col, sal_col)
            kpis.append({
                "title": "Average Salary", "icon": "💵",
                "value": avg_sal, "display_val": format_currency(avg_sal), "key": "avg_salary",
                "delta": delta, "spark_data": spark,
                "accent": "#10B981", "tint": "#ECFDF5", "border": "#A7F3D0"
            })
            kpis.append({
                "title": "Total Payroll", "icon": "💼",
                "value": tot_sal, "display_val": format_currency(tot_sal), "key": "total_payroll",
                "delta": None, "spark_data": None,
                "accent": "#0D9488", "tint": "#F0FDFA", "border": "#99F6E4"
            })

        dept_col = column_map.get("department") or column_map.get("category")
        if dept_col and dept_col in df.columns:
            d_cnt = df[dept_col].nunique()
            kpis.append({
                "title": "Departments", "icon": "🏢",
                "value": d_cnt, "display_val": f"{d_cnt}", "key": "departments",
                "delta": None, "spark_data": None,
                "accent": "#8B5CF6", "tint": "#F5F3FF", "border": "#DDD6FE"
            })

        age_col = column_map.get("age")
        if age_col and age_col in df.columns and pd.api.types.is_numeric_dtype(df[age_col]):
            avg_age = df[age_col].mean()
            kpis.append({
                "title": "Average Age", "icon": "🎂",
                "value": avg_age, "display_val": f"{avg_age:.1f} yrs", "key": "avg_age",
                "delta": None, "spark_data": None,
                "accent": "#F59E0B", "tint": "#FFFBEB", "border": "#FDE68A"
            })

        exp_col = column_map.get("experience")
        if exp_col and exp_col in df.columns and pd.api.types.is_numeric_dtype(df[exp_col]):
            avg_exp = df[exp_col].mean()
            kpis.append({
                "title": "Avg Experience", "icon": "📈",
                "value": avg_exp, "display_val": f"{avg_exp:.1f} yrs", "key": "avg_experience",
                "delta": None, "spark_data": None,
                "accent": "#EC4899", "tint": "#FDF2F8", "border": "#FBCFE8"
            })

    # ==================== 2. FINANCE ====================
    elif "finance" in domain_lower or "expense" in domain_lower:
        income_col = column_map.get("income") or column_map.get("revenue")
        expense_col = column_map.get("expense") or column_map.get("cost")
        prof_col = column_map.get("profit")
        
        tot_income = df[income_col].sum() if (income_col and income_col in df.columns) else 0.0
        tot_expense = df[expense_col].sum() if (expense_col and expense_col in df.columns) else 0.0
        
        if income_col and income_col in df.columns:
            delta, spark = _compute_delta_and_sparkline(df, date_col, income_col)
            kpis.append({
                "title": "Total Revenue/Income", "icon": "💰",
                "value": tot_income, "display_val": format_currency(tot_income), "key": "total_income",
                "delta": delta, "spark_data": spark,
                "accent": "#10B981", "tint": "#ECFDF5", "border": "#A7F3D0"
            })

        if expense_col and expense_col in df.columns:
            delta, spark = _compute_delta_and_sparkline(df, date_col, expense_col)
            kpis.append({
                "title": "Total Operating Expense", "icon": "💳",
                "value": tot_expense, "display_val": format_currency(tot_expense), "key": "total_expense",
                "delta": delta, "spark_data": spark,
                "accent": "#EF4444", "tint": "#FEF2F2", "border": "#FECACA"
            })

        if prof_col and prof_col in df.columns:
            net_prof = df[prof_col].sum()
            delta, spark = _compute_delta_and_sparkline(df, date_col, prof_col)
            kpis.append({
                "title": "Net Profit", "icon": "📈",
                "value": net_prof, "display_val": format_currency(net_prof), "key": "net_profit",
                "delta": delta, "spark_data": spark,
                "accent": "#3B82F6", "tint": "#EFF6FF", "border": "#BFDBFE"
            })
        elif income_col and expense_col and income_col in df.columns and expense_col in df.columns:
            net_prof = tot_income - tot_expense
            kpis.append({
                "title": "Net Balance", "icon": "📈",
                "value": net_prof, "display_val": format_currency(net_prof), "key": "net_profit",
                "delta": None, "spark_data": None,
                "accent": "#3B82F6", "tint": "#EFF6FF", "border": "#BFDBFE"
            })

        tx_col = column_map.get("order_id") or column_map.get("customer_id")
        if tx_col and tx_col in df.columns:
            tx_cnt = df[tx_col].nunique()
            delta, spark = _compute_delta_and_sparkline(df, date_col, tx_col, is_count=True)
            kpis.append({
                "title": "Transactions", "icon": "📑",
                "value": tx_cnt, "display_val": f"{tx_cnt:,}", "key": "transactions",
                "delta": delta, "spark_data": spark,
                "accent": "#8B5CF6", "tint": "#F5F3FF", "border": "#DDD6FE"
            })
            if income_col and income_col in df.columns and tx_cnt > 0:
                avg_tx = tot_income / tx_cnt
                kpis.append({
                    "title": "Avg Ticket Value", "icon": "💵",
                    "value": avg_tx, "display_val": format_currency(avg_tx), "key": "avg_tx",
                    "delta": None, "spark_data": None,
                    "accent": "#F59E0B", "tint": "#FFFBEB", "border": "#FDE68A"
                })

    # ==================== 3. SALES / E-COMMERCE ====================
    elif "sales" in domain_lower or "e-commerce" in domain_lower or column_map.get("revenue"):
        rev_col = column_map.get("revenue")
        order_col = column_map.get("order_id")
        cust_col = column_map.get("customer")
        qty_col = column_map.get("quantity")
        prof_col = column_map.get("profit")

        if rev_col and rev_col in df.columns:
            tot_rev = df[rev_col].sum()
            delta, spark = _compute_delta_and_sparkline(df, date_col, rev_col)
            kpis.append({
                "title": "Total Sales", "icon": "💰",
                "value": tot_rev, "display_val": format_currency(tot_rev), "key": "revenue",
                "delta": delta, "spark_data": spark,
                "accent": "#3B82F6", "tint": "#EFF6FF", "border": "#BFDBFE"
            })

        if order_col and order_col in df.columns:
            tot_orders = df[order_col].nunique()
            delta, spark = _compute_delta_and_sparkline(df, date_col, order_col, is_count=True)
            kpis.append({
                "title": "Total Orders", "icon": "🛒",
                "value": tot_orders, "display_val": f"{tot_orders:,}", "key": "orders",
                "delta": delta, "spark_data": spark,
                "accent": "#F97316", "tint": "#FFF7ED", "border": "#FED7AA"
            })

        if cust_col and cust_col in df.columns:
            tot_cust = df[cust_col].nunique()
            kpis.append({
                "title": "Unique Customers", "icon": "👥",
                "value": tot_cust, "display_val": f"{tot_cust:,}", "key": "customers",
                "delta": None, "spark_data": None,
                "accent": "#8B5CF6", "tint": "#F5F3FF", "border": "#DDD6FE"
            })

        if rev_col and order_col and rev_col in df.columns and order_col in df.columns and df[order_col].nunique() > 0:
            avg_order = df[rev_col].sum() / df[order_col].nunique()
            kpis.append({
                "title": "Average Order Value", "icon": "💵",
                "value": avg_order, "display_val": format_currency(avg_order), "key": "avg_order",
                "delta": None, "spark_data": None,
                "accent": "#10B981", "tint": "#ECFDF5", "border": "#A7F3D0"
            })

        if qty_col and qty_col in df.columns:
            tot_qty = df[qty_col].sum()
            kpis.append({
                "title": "Units Sold", "icon": "📦",
                "value": tot_qty, "display_val": format_number(tot_qty), "key": "quantity",
                "delta": None, "spark_data": None,
                "accent": "#06B6D4", "tint": "#ECFEFF", "border": "#A5F3FC"
            })

        if prof_col and prof_col in df.columns:
            tot_prof = df[prof_col].sum()
            delta, spark = _compute_delta_and_sparkline(df, date_col, prof_col)
            kpis.append({
                "title": "Net Profit", "icon": "📊",
                "value": tot_prof, "display_val": format_currency(tot_prof), "key": "profit",
                "delta": delta, "spark_data": spark,
                "accent": "#10B981", "tint": "#ECFDF5", "border": "#A7F3D0"
            })
            if rev_col and rev_col in df.columns:
                tot_rev = df[rev_col].sum()
                margin = (tot_prof / tot_rev * 100) if tot_rev != 0 else 0
                kpis.append({
                    "title": "Profit Margin", "icon": "📈",
                    "value": margin, "display_val": f"{margin:.1f}%", "key": "profit_margin",
                    "delta": None, "spark_data": None,
                    "accent": "#F59E0B", "tint": "#FFFBEB", "border": "#FDE68A"
                })

    # ==================== 4. GENERIC / FALLBACK ====================
    if not kpis:
        cnt = len(df)
        kpis.append({
            "title": "Total Records", "icon": "📋",
            "value": cnt, "display_val": f"{cnt:,}", "key": "rows",
            "delta": None, "spark_data": None,
            "accent": "#3B82F6", "tint": "#EFF6FF", "border": "#BFDBFE"
        })

        kpis.append({
            "title": "Total Columns", "icon": "📊",
            "value": len(df.columns), "display_val": f"{len(df.columns)}", "key": "cols",
            "delta": None, "spark_data": None,
            "accent": "#8B5CF6", "tint": "#F5F3FF", "border": "#DDD6FE"
        })

        for i, col in enumerate(num_cols[:3]):
            col_name = col.replace("_", " ").title()
            total_val = df[col].sum()
            avg_val = df[col].mean()
            delta, spark = _compute_delta_and_sparkline(df, date_col, col)
            color_choice = PALETTE_COLORS[i % len(PALETTE_COLORS)]
            kpis.append({
                "title": f"Total {col_name}", "icon": "📈",
                "value": total_val, "display_val": format_number(total_val), "key": f"sum_{col}",
                "delta": delta, "spark_data": spark,
                "accent": color_choice["color"], "tint": color_choice["tint"], "border": color_choice["border"]
            })
            kpis.append({
                "title": f"Avg {col_name}", "icon": "📐",
                "value": avg_val, "display_val": f"{avg_val:,.2f}" if abs(avg_val) < 100 else format_number(avg_val), "key": f"avg_{col}",
                "delta": None, "spark_data": None,
                "accent": PALETTE_COLORS[(i+1) % len(PALETTE_COLORS)]["color"],
                "tint": PALETTE_COLORS[(i+1) % len(PALETTE_COLORS)]["tint"],
                "border": PALETTE_COLORS[(i+1) % len(PALETTE_COLORS)]["border"]
            })
            break

        if cat_cols:
            first_cat = cat_cols[0]
            cat_name = first_cat.replace("_", " ").title()
            u_cnt = df[first_cat].nunique()
            kpis.append({
                "title": f"Unique {cat_name}", "icon": "🏷️",
                "value": u_cnt, "display_val": f"{u_cnt:,}", "key": f"unique_{first_cat}",
                "delta": None, "spark_data": None,
                "accent": "#EC4899", "tint": "#FDF2F8", "border": "#FBCFE8"
            })

    # Ensure all KPIs have styling properties
    for idx, kpi in enumerate(kpis):
        if "accent" not in kpi:
            c = PALETTE_COLORS[idx % len(PALETTE_COLORS)]
            kpi["accent"] = c["color"]
            kpi["tint"] = c["tint"]
            kpi["border"] = c["border"]

    return kpis[:6]
