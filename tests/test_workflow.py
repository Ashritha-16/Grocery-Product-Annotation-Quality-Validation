import unittest
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from src.annotation import suggest_annotations
from src.validation import validate_annotations, VALID_CATEGORIES, VALID_TYPES, VALID_PACKAGING

ROOT=Path(__file__).resolve().parents[1]

class WorkflowTests(unittest.TestCase):
    def test_annotation_labels_stay_in_taxonomy(self):
        row={"product_name":"Orange juice","generic_name":"Fruit juice","source_category":"Beverages","ingredients":"Orange juice","packaging":"Bottle"}
        category,ptype,packaging,*_=suggest_annotations(row)
        self.assertIn(category,VALID_CATEGORIES); self.assertIn(ptype,VALID_TYPES); self.assertIn(packaging,VALID_PACKAGING)

    def test_generated_outputs_exist_and_have_expected_size(self):
        annotated=pd.read_csv(ROOT/"data/processed/annotated_products.csv")
        issues=pd.read_csv(ROOT/"outputs/data_quality_issues.csv")
        self.assertEqual(len(annotated),1000)
        self.assertGreater(len(issues),0)
        self.assertIn("validation_status",annotated.columns)

    def test_workbook_has_required_sheets_and_charts(self):
        wb=load_workbook(ROOT/"reports/Grocery_Product_Annotation_Quality_Report.xlsx",data_only=False)
        self.assertEqual(set(wb.sheetnames),{"Raw Data","Annotated Data","Annotation Guidelines","Data Quality Issues","Validation Report","Summary Dashboard"})
        self.assertGreaterEqual(len(wb["Summary Dashboard"]._charts),5)
        self.assertTrue(str(wb["Summary Dashboard"]["B4"].value).startswith("=COUNTA"))

if __name__=="__main__": unittest.main()
