import unittest
import pandas as pd
import numpy as np
from data_utils import (
    detect_column_type, clean_data, get_numerical_columns,
    get_categorical_columns, get_date_columns, get_summary_stats,
    aggregate_by_period, infer_domain, detect_anomalies_iqr
)
from sample_data import (
    generate_sales_data, generate_hr_data, generate_finance_data, generate_generic_data
)
from dashboard import format_number, format_currency
from filters import apply_filters, render_all_slicers, get_dynamic_slicer_configs
from ai_analyst import get_ai_response
from reports import generate_excel_report, generate_pdf_report
from kpi_engine import generate_kpis
from chart_engine import generate_main_chart, generate_dynamic_charts


class TestDataUtils(unittest.TestCase):
    def setUp(self):
        self.df = generate_sales_data()
        self.col_map = detect_column_type(self.df)
        self.df = clean_data(self.df, self.col_map)

    def test_column_detection(self):
        self.assertIn("revenue", self.col_map)
        self.assertIn("profit", self.col_map)
        self.assertIn("date", self.col_map)
        self.assertIn("product", self.col_map)
        self.assertEqual(self.col_map["revenue"], "Revenue")
        self.assertEqual(self.col_map["date"], "Order_Date")

    def test_clean_data(self):
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(self.df["Order_Date"]))

    def test_numerical_columns(self):
        num_cols = get_numerical_columns(self.df)
        self.assertIn("Revenue", num_cols)
        self.assertIn("Profit", num_cols)

    def test_aggregate_by_period(self):
        for period in ["D", "W", "M", "Q", "Y"]:
            result = aggregate_by_period(self.df, "Order_Date", "Revenue", period)
            self.assertIn("period", result.columns)
            self.assertIn("Revenue", result.columns)
            self.assertGreater(len(result), 0)

    def test_anomaly_detection(self):
        outliers = detect_anomalies_iqr(self.df, "Revenue")
        self.assertIsInstance(outliers, list)

    def test_format_number(self):
        self.assertIn("Cr", format_number(15000000))
        self.assertIn("L", format_number(500000))
        self.assertIn("K", format_number(5000))

    def test_apply_filters(self):
        filters = {"month": ["January"]}
        fdf = apply_filters(self.df, filters, self.col_map)
        self.assertGreater(len(fdf), 0)

    def test_different_dataset(self):
        df2 = pd.DataFrame({
            "Transaction_Date": pd.date_range("2024-01-01", periods=50, freq="D"),
            "Client": [f"Client {i}" for i in range(50)],
            "Item": [f"Item {i%5}" for i in range(50)],
            "Amount": np.random.uniform(100, 5000, 50),
            "Earnings": np.random.uniform(10, 2000, 50),
        })
        col_map2 = detect_column_type(df2)
        self.assertIn("revenue", col_map2)
        self.assertIn("date", col_map2)
        self.assertIn("customer", col_map2)
        self.assertIn("product", col_map2)


class TestMultiDatasetEngines(unittest.TestCase):
    """Verifies that KPIs, Charts, Slicers, and AI Analyst adapt dynamically to Sales, HR, Finance, and Generic datasets."""
    
    def test_sales_dataset_pipeline(self):
        df = generate_sales_data()
        col_map = detect_column_type(df)
        df = clean_data(df, col_map)
        domain = infer_domain(df, col_map)
        self.assertIn("Sales", domain)
        
        kpis = generate_kpis(df, col_map, domain)
        self.assertGreaterEqual(len(kpis), 3)
        
        main_fig = generate_main_chart(df, col_map, domain)
        self.assertIsNotNone(main_fig)
        
        charts = generate_dynamic_charts(df, col_map, domain)
        self.assertGreaterEqual(len(charts), 2)
        
        slicers = get_dynamic_slicer_configs(df, col_map)
        self.assertGreaterEqual(len(slicers), 1)

    def test_hr_dataset_pipeline(self):
        df = generate_hr_data()
        col_map = detect_column_type(df)
        df = clean_data(df, col_map)
        domain = infer_domain(df, col_map)
        self.assertIn("HR", domain)
        
        kpis = generate_kpis(df, col_map, domain)
        self.assertGreaterEqual(len(kpis), 2)
        kpi_titles = [k["title"].lower() for k in kpis]
        self.assertTrue(any("employee" in t or "salary" in t for t in kpi_titles))
        
        main_fig = generate_main_chart(df, col_map, domain)
        self.assertIsNotNone(main_fig)
        
        charts = generate_dynamic_charts(df, col_map, domain)
        self.assertGreaterEqual(len(charts), 2)
        
        # Test HR AI query
        resp = get_ai_response("What is the average salary?", df, col_map)
        self.assertIn("salary", resp.lower())

    def test_finance_dataset_pipeline(self):
        df = generate_finance_data()
        col_map = detect_column_type(df)
        df = clean_data(df, col_map)
        domain = infer_domain(df, col_map)
        self.assertIn("Finance", domain)
        
        kpis = generate_kpis(df, col_map, domain)
        self.assertGreaterEqual(len(kpis), 2)
        
        main_fig = generate_main_chart(df, col_map, domain)
        self.assertIsNotNone(main_fig)
        
        charts = generate_dynamic_charts(df, col_map, domain)
        self.assertGreaterEqual(len(charts), 1)
        
        # Test Finance AI query
        resp = get_ai_response("What is the total income?", df, col_map)
        self.assertTrue("income" in resp.lower() or "sales" in resp.lower())

    def test_generic_dataset_pipeline(self):
        df = generate_generic_data()
        col_map = detect_column_type(df)
        df = clean_data(df, col_map)
        domain = infer_domain(df, col_map)
        
        kpis = generate_kpis(df, col_map, domain)
        self.assertGreaterEqual(len(kpis), 1)
        
        charts = generate_dynamic_charts(df, col_map, domain)
        self.assertGreaterEqual(len(charts), 1)


class TestAIResponder(unittest.TestCase):
    def setUp(self):
        self.df = generate_sales_data()
        self.col_map = detect_column_type(self.df)

    def test_total_revenue_query(self):
        response = get_ai_response("What is the total sales?", self.df, self.col_map)
        self.assertIn("Total sales", response)

    def test_top_product_query(self):
        response = get_ai_response("Which product sold the most?", self.df, self.col_map)
        self.assertIn("generated the highest revenue", response)

    def test_profit_margin_query(self):
        response = get_ai_response("What is the profit margin?", self.df, self.col_map)
        self.assertIn("profit margin", response.lower())

    def test_anomaly_query(self):
        response = get_ai_response("Are there any anomalies?", self.df, self.col_map)
        self.assertIn("anomal", response.lower())


class TestReports(unittest.TestCase):
    def setUp(self):
        self.df = generate_sales_data()
        self.col_map = detect_column_type(self.df)

    def test_excel_report(self):
        data = generate_excel_report(self.df, self.col_map, "test.xlsx", False)
        self.assertIsNotNone(data)
        self.assertGreater(len(data), 0)

    def test_pdf_report(self):
        data = generate_pdf_report(self.df, self.col_map, "test.pdf", False)
        self.assertIsNotNone(data)
        self.assertGreater(len(data), 0)


if __name__ == "__main__":
    unittest.main()
