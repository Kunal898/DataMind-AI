# <p align="center"><img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=0:4472C4,50:6366F1,100:ED7D31&height=220&section=header&text=InsightAI%20◆%20Intelligent%20Analytics&fontSize=42&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Autonomous%20Multi-Domain%20BI%20%7C%20Dynamic%20Animated%20Dashboards%20%7C%20AI%20Data%20Analyst&descAlignY=62&descSize=18" width="100%"/></p>

<p align="center">
  <a href="#-quick-start"><img src="https://img.shields.io/badge/Status-Live%20%26%20Active-10B981?style=for-the-badge&logo=statuspage&logoColor=white" alt="Live Status"/></a>
  <a href="#-tech-stack"><img src="https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-3B82F6?style=for-the-badge&logo=python&logoColor=white" alt="Python Version"/></a>
  <a href="#-tech-stack"><img src="https://img.shields.io/badge/Streamlit-1.40+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit"/></a>
  <a href="#-tech-stack"><img src="https://img.shields.io/badge/Plotly-Interactive%20Charts-4F46E5?style=for-the-badge&logo=plotly&logoColor=white" alt="Plotly"/></a>
  <a href="#-test-suite"><img src="https://img.shields.io/badge/Tests-39%20Passed%20(100%25)-059669?style=for-the-badge&logo=pytest&logoColor=white" alt="Pytest"/></a>
</p>

---

## ⚡ Overview

**InsightAI** is an autonomous, multi-domain Business Intelligence platform that converts raw CSV, Excel (`.xlsx`, `.xls`), and PDF tabular files into **dynamic, animated, executive-ready analytics dashboards**.

Unlike static template dashboards, InsightAI **introspects the dataset's schema in real time**, infers domain semantics (Sales, HR, Finance, Operations, Custom), dynamically compiles KPIs and interactive Plotly visualizations, creates data-adaptive slicers, and powers an AI natural language analyst based on the active `filtered_df`.

```
┌────────────────────────────────────────────────────────────────────────┐
│                        INSIGHTAI CORE PIPELINE                         │
└────────────────────────────────────────────────────────────────────────┘
  Uploaded File (CSV / XLSX / XLS / PDF)
       │
       ▼
  [Data Cleansing & Type Coercion]  ──────►  Currency, Date & Numeric Parsing
       │
       ▼
  [Semantic Schema Detection]       ──────►  100+ Multi-domain Synonyms Mapped
       │
       ▼
  [Domain Inference Engine]         ──────►  Sales | HR | Finance | Custom
       │
       ▼
  [Dynamic Excel-Style Slicers]     ──────►  Auto-derived Category & Date Slicers
       │
       ▼
  [Single Source of Truth: filtered_df]
       ├───► Dynamic KPI Engine     ──────►  Values, Deltas & Sparklines
       ├───► Dynamic Chart Engine   ──────►  Spline Lines, Bars, Donuts, Scatter
       ├───► Factual AI Analyst     ──────►  Live Natural Language Q&A
       ├───► Anomaly Detection      ──────►  IQR & Z-Score Statistical Outliers
       └───► Export Engine          ──────►  Multi-tab Excel & Formatted PDF
```

---

## 🚀 Key Features

### 1. 🎨 Dynamic Animated Dashboard
* **Domain-Adaptive Layout**: Auto-adapts between Sales, HR/Payroll, Corporate Finance, and General Analytics.
* **Animated KPI Cards**: Features hover 3D elevation (`transform: translateY(-6px)`), shimmer gradient accent bars (`@keyframes shimmerBar`), tinted icon badges, and live color-matched sparklines.
* **Fluid Chart Transitions**: Plotly transitions configured with 600ms cubic-bezier easing for smooth hover, zoom, pan, and filter animations.
* **Enterprise Light Theme**: Clean Power BI & Microsoft Excel inspired aesthetic (`--bg-primary: #F4F7FC`, `--card-bg: #FFFFFF`, `--border: #DDE3EC`, `--accent: #4472C4`).

### 2. ⚡ Autonomous KPI & Chart Engines
* **`kpi_engine.py`**:
  * **Sales**: Total Sales, Orders, Customers, Average Order Value (AOV), Units Sold, Profit Margin.
  * **HR / Payroll**: Headcount, Average Salary, Total Payroll, Departments Count, Average Age, Tenure.
  * **Finance**: Total Income, Operating Expense, Net Profit, Transaction Volume, Average Ticket.
  * **Custom / Generic**: Total Records, Column Count, Metric Sums, Averages, Unique Counts.
* **`chart_engine.py`**:
  * Dual-axis Monthly Trend (Bar + Spline Line).
  * Category Share Donut Charts with leader wedge pull.
  * Horizontal Ranking Bar Charts with domain gradient color sequences.
  * Cross-Dimensional Grouped Bars (*e.g., Department × Location*).
  * Box Plots & Spread Visualizations.
  * Multi-dimensional Correlation Scatter Plots with categorical color-mapping.

### 3. 🎯 Excel-Style Dynamic Slicers (`filtered_df`)
* Inspects uploaded columns to automatically generate multi-select slicers for detected dimensions (Month, Category, Department, Region, Channel, Status, Location, Gender, etc.).
* Enforces `filtered_df` as the **strict single source of truth** across all charts, KPIs, insights, anomalies, AI answers, and exports.

### 4. 🤖 Factual Multi-Domain AI Analyst
* Ask plain-English questions (*"What is the average salary in Engineering?"*, *"What are total sales for Online channel?"*, *"Are there any anomalies?"*).
* Live answers computed factually from `filtered_df`.

### 5. 📑 Executive Reports & Exports
* **Excel (.xlsx)**: Multi-tab workbook with Summary, KPIs, Filtered Data, and Categorical Breakdowns.
* **PDF (.pdf)**: Formatted executive summary ready for client presentation.
* **CSV**: Immediate filtered dataset download.

---

## 🛠️ Tech Stack

| Layer | Technologies | Purpose |
|---|---|---|
| **Frontend Framework** | **Streamlit** | State management, routing, multi-page UI |
| **Interactive Visuals** | **Plotly Express & Graph Objects** | Dynamic animated charts with spline curves & donuts |
| **Data Engine** | **Pandas + NumPy** | Cleaning, semantic type mapping, grouping, IQR anomalies |
| **Excel Export** | **OpenPyXL** | Multi-sheet styled spreadsheet generation |
| **PDF Engine** | **ReportLab** | Vector PDF report compilation |
| **Design System** | **Vanilla CSS Keyframes** | Glassmorphic cards, staggered fadeUp, shimmer effects |
| **Testing Suite** | **pytest + unittest** | Automated CI unit & integration tests |

---

## 📂 Project Architecture

```bash
DataMind AI/
├── app.py                 # Streamlit entrypoint, navigation, dynamic sidebar slicers
├── dashboard.py           # Unified animated dashboard renderer
├── kpi_engine.py          # Dynamic domain-aware KPI engine with sparklines & deltas
├── chart_engine.py        # Dynamic Plotly visualization engine with spline lines & donuts
├── filters.py             # Excel-style dynamic slicer engine (filtered_df propagation)
├── ai_analyst.py          # Multi-domain natural language analytics assistant
├── data_explorer.py       # Data quality score ring, schema inspector & distributions
├── reports.py             # Multi-tab Excel (.xlsx) & vector PDF (.pdf) export generator
├── data_utils.py          # Semantic mapping, type coercion, domain inference & IQR anomalies
├── animations.py          # Enterprise white styling & CSS keyframe animations
├── sample_data.py         # Multi-domain sample datasets (Sales, HR, Finance, Generic)
├── requirements.txt       # Production dependencies
├── tests/
│   ├── test_app.py        # Streamlit integration & filter propagation tests
│   └── test_insightai.py  # Multi-domain pipeline & engine unit tests
└── README.md              # Project documentation
```

---

## 🧪 Verified Multi-Domain Data Support

| Dataset Domain | Detected Semantic Columns | Generated KPIs | Primary Visualizations |
|---|---|---|---|
| **🛒 Sales & Commerce** | `Revenue`, `Order_Date`, `Product`, `Category`, `Region`, `Channel`, `Status` | Total Sales, Orders, Customers, AOV, Units, Margin | Monthly Spline Combo, Channel Donut, Top Products, Regional Bar |
| **👥 HR & Employees** | `Employee_ID`, `Employee`, `Department`, `Role`, `Salary`, `Age`, `Experience` | Headcount, Avg Salary, Total Payroll, Depts, Avg Age | Salary by Dept, Role Rankings, Gender Donut, Exp vs Salary Scatter |
| **💰 Corporate Finance** | `Transaction_ID`, `Date`, `Income`, `Expense`, `Category`, `Department` | Total Income, Operating Expense, Net Profit, Tx Count | Inflow vs Outflow Area Spline, Category Donut, Dept Expense Bar |
| **📊 Custom / Generic** | `Name`, `Group`, `Location`, `Score`, `Value`, `Metric_X` | Total Records, Columns, Primary Metric Sum, Avg, Range | Category Distribution, Entity Ranking, Spread Box Plot |

---

## 🚦 Quick Start

### 1. Clone & Setup Environment
```bash
# Clone the repository
git clone https://github.com/your-username/InsightAI.git
cd "DataMind AI"

# Create a virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run the Application
```bash
streamlit run app.py
```
Open **`http://localhost:8501`** in your browser.

---

## 🧪 Test Suite Execution

Run the complete test suite:
```bash
python -m pytest tests/ -v
```

**Results:**
```text
============================= test session starts =============================
platform win32 -- Python 3.13.7, pytest-9.1.1
collected 39 items

tests/test_app.py .....................                                  [ 53%]
tests/test_insightai.py ..................                               [100%]

============================= 39 passed in 10.99s =============================
```

---

<p align="center"><img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=0:ED7D31,50:6366F1,100:4472C4&height=120&section=footer" width="100%"/></p>
