import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random


def generate_sales_data() -> pd.DataFrame:
    np.random.seed(42)
    random.seed(42)

    products = [
        "Laptop Pro", "Wireless Mouse", "USB-C Hub", "Mechanical Keyboard", "27-inch Monitor",
        "Webcam HD", "Noise-Canceling Headphones", "Smart Watch", "Tablet Stand", "External SSD",
        "Phone Charger", "Bluetooth Speaker", "Ergonomic Chair", "Desk Lamp", "Cable Organizer",
        "Mouse Pad XL", "Graphics Card", "RAM 32GB", "Power Supply", "Motherboard",
        "SSD 1TB", "WiFi Router", "Smart Plug", "LED Strip", "Fitness Tracker",
        "E-Reader", "Portable Printer", "VR Headset", "Drone Mini", "Action Camera",
    ]
    categories = {
        "Electronics": ["Laptop Pro", "Graphics Card", "RAM 32GB", "Power Supply", "Motherboard", "SSD 1TB", "WiFi Router"],
        "Accessories": ["Wireless Mouse", "USB-C Hub", "Mechanical Keyboard", "Webcam HD", "Mouse Pad XL", "Cable Organizer", "Phone Charger"],
        "Audio/Video": ["Noise-Canceling Headphones", "Bluetooth Speaker", "27-inch Monitor", "Action Camera"],
        "Wearables": ["Smart Watch", "Fitness Tracker"],
        "Home/Office": ["Ergonomic Chair", "Desk Lamp", "Smart Plug", "LED Strip", "Portable Printer", "Tablet Stand", "External SSD"],
        "Drones/Cameras": ["Drone Mini", "VR Headset", "E-Reader"],
    }
    regions = ["North", "South", "East", "West", "Central"]
    channels = ["Online", "Retail", "Wholesale", "Direct"]
    customers = [f"Customer {i+1:03d}" for i in range(200)]
    statuses = ["Delivered", "Delivered", "Delivered", "Shipped", "Pending", "Cancelled", "Returned"]

    product_to_cat = {}
    for cat, prods in categories.items():
        for p in prods:
            product_to_cat[p] = cat

    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 12, 31)
    date_range = (end_date - start_date).days

    rows = []
    order_id = 1000

    for _ in range(3000):
        order_id += 1
        days_offset = random.randint(0, date_range)
        order_date = start_date + timedelta(days=days_offset)
        product = random.choice(products)
        category = product_to_cat[product]
        region = random.choice(regions)
        channel = random.choice(channels)
        customer = random.choice(customers)
        status = random.choice(statuses)
        quantity = random.randint(1, 15)
        unit_price = round(random.uniform(10, 2000), 2)
        revenue = round(quantity * unit_price, 2)
        cost = round(unit_price * quantity * random.uniform(0.4, 0.7), 2)
        profit = round(revenue - cost, 2)
        profit_margin = round((profit / revenue) * 100, 2) if revenue > 0 else 0
        customer_rating = round(random.uniform(1, 5), 1)
        shipping_days = random.randint(1, 10)
        rows.append({
            "Order_ID": f"ORD-{order_id}",
            "Order_Date": order_date.strftime("%Y-%m-%d"),
            "Product": product,
            "Category": category,
            "Region": region,
            "Channel": channel,
            "Customer": customer,
            "Status": status,
            "Quantity": quantity,
            "Unit_Price": unit_price,
            "Revenue": revenue,
            "Cost": round(cost, 2),
            "Profit": profit,
            "Profit_Margin": profit_margin,
            "Customer_Rating": customer_rating,
            "Shipping_Days": shipping_days,
        })

    df = pd.DataFrame(rows)
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    df = df.sort_values("Order_Date").reset_index(drop=True)
    return df


def generate_hr_data() -> pd.DataFrame:
    np.random.seed(42)
    random.seed(42)

    departments = ["Engineering", "Sales", "Marketing", "HR", "Finance", "Product", "Operations"]
    locations = ["New York", "San Francisco", "London", "Bangalore", "Singapore", "Berlin", "Toronto"]
    genders = ["Male", "Female", "Non-Binary"]
    roles = {
        "Engineering": ["Software Engineer", "Senior Architect", "DevOps Engineer", "QA Lead", "Engineering Manager"],
        "Sales": ["Account Executive", "Sales Lead", "BDR", "VP of Sales"],
        "Marketing": ["Content Strategist", "SEO Specialist", "Marketing Director", "Growth Manager"],
        "HR": ["Talent Acquisition", "HR Generalist", "HR Director", "People Partner"],
        "Finance": ["Financial Analyst", "Accountant", "Controller", "CFO"],
        "Product": ["Product Manager", "UI/UX Designer", "Product Lead"],
        "Operations": ["Operations Manager", "Scrum Master", "COO"],
    }

    start_date = datetime(2019, 1, 1)
    end_date = datetime(2025, 6, 30)
    date_range = (end_date - start_date).days

    rows = []
    for i in range(1, 501):
        dept = random.choice(departments)
        role = random.choice(roles[dept])
        gender = random.choice(genders)
        loc = random.choice(locations)
        hire_date = start_date + timedelta(days=random.randint(0, date_range))
        experience = round(random.uniform(1.0, 18.0), 1)
        age = int(22 + experience + random.randint(0, 8))
        base_salary = int(45000 + experience * 7000 + random.randint(-5000, 15000))
        rating = round(random.uniform(2.5, 5.0), 1)
        
        rows.append({
            "Employee_ID": f"EMP-{i:04d}",
            "Employee": f"Employee {i}",
            "Department": dept,
            "Role": role,
            "Location": loc,
            "Gender": gender,
            "Hire_Date": hire_date.strftime("%Y-%m-%d"),
            "Age": age,
            "Experience": experience,
            "Salary": base_salary,
            "Rating": rating,
        })

    df = pd.DataFrame(rows)
    df["Hire_Date"] = pd.to_datetime(df["Hire_Date"])
    return df.sort_values("Hire_Date").reset_index(drop=True)


def generate_finance_data() -> pd.DataFrame:
    np.random.seed(42)
    random.seed(42)

    categories = ["Payroll", "Cloud Infrastructure", "Marketing & Ads", "Office Rent", "Consulting", "Software Licenses", "Travel"]
    departments = ["Engineering", "Sales", "Operations", "Executive", "Customer Success", "IT"]
    tx_types = ["Income", "Expense", "Expense", "Expense"]

    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 12, 31)
    date_range = (end_date - start_date).days

    rows = []
    for i in range(1, 1001):
        tx_date = start_date + timedelta(days=random.randint(0, date_range))
        dept = random.choice(departments)
        cat = random.choice(categories)
        is_income = random.random() < 0.35
        
        if is_income:
            income = round(random.uniform(5000, 75000), 2)
            expense = 0.0
            net_profit = income
        else:
            income = 0.0
            expense = round(random.uniform(800, 35000), 2)
            net_profit = -expense

        rows.append({
            "Transaction_ID": f"TXN-{i:05d}",
            "Date": tx_date.strftime("%Y-%m-%d"),
            "Category": cat,
            "Department": dept,
            "Income": income,
            "Expense": expense,
            "Profit": net_profit,
        })

    df = pd.DataFrame(rows)
    df["Date"] = pd.to_datetime(df["Date"])
    return df.sort_values("Date").reset_index(drop=True)


def generate_generic_data() -> pd.DataFrame:
    np.random.seed(42)
    random.seed(42)

    names = [f"Item {i+1:03d}" for i in range(250)]
    locations = ["Alpha", "Beta", "Gamma", "Delta", "Epsilon"]
    groups = ["Type A", "Type B", "Type C", "Type D"]

    rows = []
    for i, name in enumerate(names):
        rows.append({
            "Name": name,
            "Group": random.choice(groups),
            "Location": random.choice(locations),
            "Score": round(random.uniform(40.0, 99.0), 1),
            "Value": round(random.uniform(100.0, 5000.0), 2),
            "Age": random.randint(18, 65),
        })

    return pd.DataFrame(rows)
