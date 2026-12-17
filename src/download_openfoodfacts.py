from pathlib import Path
import requests, pandas as pd, time

FIELDS="code,product_name,generic_name,brands,categories,ingredients_text,packaging,packaging_text,product_type"
BASE="https://world.openfoodfacts.org/api/v2/search"

def download(path, limit=1000, page_size=100):
    rows=[]; page=1; headers={"User-Agent":"GroceryProductAnnotationPortfolio/1.0 (educational project)"}
    while len(rows)<limit:
        params={"fields":FIELDS,"page_size":min(page_size,limit-len(rows)),"page":page,"sort_by":"unique_scans_n"}
        response=requests.get(BASE,params=params,headers=headers,timeout=45); response.raise_for_status(); payload=response.json()
        products=payload.get("products",[])
        if not products: break
        for p in products:
            rows.append({"product_name":p.get("product_name") or "","generic_name":p.get("generic_name") or "","brand":p.get("brands") or "","source_category":p.get("categories") or "","ingredients":p.get("ingredients_text") or "","packaging":p.get("packaging") or p.get("packaging_text") or "","barcode":str(p.get("code") or ""),"source_product_type":p.get("product_type") or ""})
        page+=1; time.sleep(1)
    df=pd.DataFrame(rows).drop_duplicates(subset=["barcode"],keep="first"); Path(path).parent.mkdir(parents=True,exist_ok=True); df.to_csv(path,index=False); return len(df)
