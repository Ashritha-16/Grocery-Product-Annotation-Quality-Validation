from pathlib import Path
import argparse, sys
import pandas as pd
from src.data_loader import load_data
from src.annotation import suggest_annotations
from src.quality_checks import build_quality_issues
from src.validation import validate_annotations
from src.reporting import metrics, export_workbook
from src.create_sample_data import create_sample

ROOT=Path(__file__).resolve().parent

def run(input_path):
    raw=load_data(input_path)
    suggestions=raw.apply(lambda r:suggest_annotations(r),axis=1,result_type="expand")
    suggestions.columns=["suggested_category","suggested_product_type","suggested_packaging_type","category_confidence","product_type_confidence","packaging_confidence"]
    annotated=pd.concat([raw,suggestions],axis=1)
    annotated["duplicate_barcode"]=annotated["barcode"].ne("") & annotated["barcode"].duplicated(keep="first")
    issues=build_quality_issues(annotated)
    validated=validate_annotations(annotated)
    for c in ["final_category","final_product_type","final_packaging_type","reviewer_correction","reviewer_notes"]: validated[c]=""
    out=ROOT/"data/processed"; reports=ROOT/"reports"; outputs=ROOT/"outputs"
    for p in [out,reports,outputs]: p.mkdir(parents=True,exist_ok=True)
    raw.to_csv(out/"raw_normalized.csv",index=False)
    validated.to_csv(out/"annotated_products.csv",index=False)
    issues.to_csv(outputs/"data_quality_issues.csv",index=False)
    validation_cols=["record_id","barcode","product_name","suggested_category","suggested_product_type","suggested_packaging_type","category_confidence","product_type_confidence","packaging_confidence","validation_status","validation_reasons","final_category","final_product_type","final_packaging_type","reviewer_correction","reviewer_notes"]
    validated[validation_cols].to_csv(outputs/"validation_report.csv",index=False)
    guide_lines=(ROOT/"guidelines/annotation_guidelines.md").read_text(encoding="utf-8").splitlines()
    m=metrics(validated,issues,validated)
    export_workbook(reports/"Grocery_Product_Annotation_Quality_Report.xlsx",raw,validated,pd.DataFrame({"Guideline / rule":guide_lines}),issues,validated,m)
    pd.DataFrame([{"metric":k,"value":v} for k,v in m.items()]).to_csv(outputs/"summary_metrics.csv",index=False)
    print("\nPROJECT RUN COMPLETE")
    for k,v in m.items(): print(f"{k}: {v}")
    print(f"\nWorkbook: {reports/'Grocery_Product_Annotation_Quality_Report.xlsx'}")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description="Grocery product annotation and quality validation portfolio simulation")
    parser.add_argument("--input",default=str(ROOT/"data/raw/sample_grocery_products.csv"),help="CSV input using normalized schema")
    parser.add_argument("--make-sample",action="store_true",help="Regenerate deterministic 1,000-row synthetic sample")
    parser.add_argument("--download-openfoodfacts",action="store_true",help="Download up to 1,000 current Open Food Facts records (requires internet)")
    args=parser.parse_args()
    if args.make_sample: create_sample(Path(args.input),1000); print(f"Sample created: {args.input}")
    elif args.download_openfoodfacts:
        from src.download_openfoodfacts import download
        try:
            count=download(args.input)
            if count == 0:
                raise RuntimeError("The API returned no product records. Check the query, network connection and API availability.")
            print(f"Downloaded {count} Open Food Facts products to {args.input}")
            run(args.input)
        except Exception as exc:
            print(f"Open Food Facts download failed: {exc}", file=sys.stderr)
            sys.exit(1)
    else:
        try:
            run(args.input)
        except Exception as exc:
            print(f"Project run failed: {exc}", file=sys.stderr)
            sys.exit(1)
