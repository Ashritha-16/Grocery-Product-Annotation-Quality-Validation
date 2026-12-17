import pandas as pd

VALID_SOURCE_CATEGORIES={"Dairy","Beverages","Snacks","Bakery","Fruits and Vegetables","Meat and Seafood","Frozen Foods","Pantry Staples","Other"}

def build_quality_issues(df):
    issues=[]
    duplicate_mask=df.duplicated(subset=["barcode"],keep="first") & df["barcode"].ne("")
    for i,row in df.iterrows():
        rid=row["record_id"]
        checks=[("Missing product name", not bool(row["product_name"])),("Missing barcode", not bool(row["barcode"])),("Missing brand", not bool(row["brand"])),("Missing ingredients", not bool(row["ingredients"])),("Missing packaging", not bool(row["packaging"])),("Duplicate barcode", bool(duplicate_mask.iloc[i])),("Missing source category", not bool(row["source_category"])),
                ("Inconsistent source category", bool(row["source_category"]) and row["source_category"] not in VALID_SOURCE_CATEGORIES),
                ("Uncertain category label", row.get("category_confidence", "High") != "High"),
                ("Uncertain product type label", row.get("product_type_confidence", "High") == "Low"),
                ("Uncertain packaging label", row.get("packaging_confidence", "High") != "High")]
        for issue,flag in checks:
            if flag:
                severity="High" if issue in ["Missing product name","Duplicate barcode","Inconsistent source category"] else "Medium"
                details="Field is blank, inconsistent with the project taxonomy, duplicated, or requires manual confirmation."
                issues.append({"record_id":rid,"barcode":row["barcode"],"product_name":row["product_name"],"issue_type":issue,"severity":severity,"details":details})
    return pd.DataFrame(issues,columns=["record_id","barcode","product_name","issue_type","severity","details"])
