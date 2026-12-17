VALID_CATEGORIES={"Dairy","Beverages","Snacks","Bakery","Fruits and Vegetables","Meat and Seafood","Frozen Foods","Pantry Staples","Other"}
VALID_TYPES={"Food","Non-food","Unknown"}
VALID_PACKAGING={"Bottle","Can","Packet","Box","Jar","Bag","Other","Unknown"}

def validate_annotations(df):
    out=df.copy()
    results=[]
    for _,r in out.iterrows():
        reasons=[]
        if r["suggested_category"] not in VALID_CATEGORIES: reasons.append("Invalid category label")
        if r["suggested_product_type"] not in VALID_TYPES: reasons.append("Invalid product type label")
        if r["suggested_packaging_type"] not in VALID_PACKAGING: reasons.append("Invalid packaging label")
        if not r["product_name"]: reasons.append("Product name missing")
        if r["category_confidence"] != "High": reasons.append("Category suggestion needs review")
        if r["product_type_confidence"] == "Low": reasons.append("Product type suggestion uncertain")
        if r["packaging_confidence"] != "High": reasons.append("Packaging suggestion needs review")
        if r["duplicate_barcode"]: reasons.append("Duplicate barcode")
        status="Accepted - rule-based" if not reasons else "Review Required"
        results.append({"validation_status":status,"validation_reasons":"; ".join(reasons),"validation_pass":status=="Accepted - rule-based"})
    return out.join(__import__('pandas').DataFrame(results,index=out.index))
