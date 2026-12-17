from pathlib import Path
import pandas as pd, random

PRODUCTS = [
("Amul toned milk","Toned milk","Amul","Dairy","Milk","Pouch","Food"),("Greek yogurt plain","Plain yogurt","MilkyMist","Dairy","Milk cultures","Cup","Food"),("Cheddar cheese block","Cheddar cheese","DairyBest","Dairy","Milk, salt","Packet","Food"),("Orange juice","Fruit juice","FreshSip","Beverages","Orange juice","Bottle","Food"),("Sparkling water","Carbonated water","AquaPure","Beverages","Water, carbon dioxide","Can","Food"),("Instant coffee","Coffee powder","BrewCo","Beverages","Coffee","Jar","Food"),("Potato chips","Salted chips","Crunchy","Snacks","Potato, oil, salt","Packet","Food"),("Roasted almonds","Almonds","NutHouse","Snacks","Almonds","Bag","Food"),("Dark chocolate bar","Chocolate","CocoaCo","Snacks","Cocoa, sugar","Wrapper","Food"),("Whole wheat bread","Sliced bread","DailyBake","Bakery","Wheat flour, yeast","Packet","Food"),("Vanilla muffins","Muffins","BakeFresh","Bakery","Flour, sugar, egg","Box","Food"),("Fresh apples","Apples","FarmFresh","Fruits and Vegetables","Apples","Bag","Food"),("Baby spinach","Spinach leaves","GreenLeaf","Fruits and Vegetables","Spinach","Bag","Food"),("Chicken breast","Raw chicken","MeatCo","Meat and Seafood","Chicken","Tray","Food"),("Tuna chunks","Canned tuna","OceanCatch","Meat and Seafood","Tuna, water","Can","Food"),("Frozen green peas","Green peas","FrostFarm","Frozen Foods","Peas","Bag","Food"),("Frozen pizza","Cheese pizza","QuickMeal","Frozen Foods","Wheat, cheese, tomato","Box","Food"),("Basmati rice","Rice","GrainGold","Pantry Staples","Basmati rice","Bag","Food"),("Olive oil","Extra virgin olive oil","Oliva","Pantry Staples","Olive oil","Bottle","Food"),("Tomato ketchup","Tomato sauce","Saucy","Pantry Staples","Tomato, sugar, vinegar","Bottle","Food"),("Dishwash liquid","Dishwashing liquid","CleanHome","Other","Surfactants","Bottle","Non-food"),("Shampoo","Hair shampoo","CarePlus","Other","Water, surfactants","Bottle","Non-food") ]

def create_sample(path, n=1000, seed=42):
    random.seed(seed); rows=[]
    for i in range(n):
        p=PRODUCTS[i%len(PRODUCTS)]; name,generic,brand,cat,ingredients,pack,ptype=p
        rows.append({"product_name":name,"generic_name":generic,"brand":brand,"source_category":cat,"ingredients":ingredients,"packaging":pack,"barcode":str(8900000000000+i),"source_product_type":ptype})
    # deterministic data-quality challenges, deliberately disclosed in project documentation
    for i in range(0,n,37): rows[i]["brand"]=""
    for i in range(0,n,41): rows[i]["ingredients"]=""
    for i in range(0,n,53): rows[i]["packaging"]=""
    for i in range(0,n,67): rows[i]["source_category"]=""
    for i in range(22,n,101): rows[i]["source_category"]="dairy & chilled"  # intentionally inconsistent source taxonomy value
    for i in range(15,n,89): rows[i]["product_name"]=""
    # Duplicate some earlier product rows and barcode identifiers to test duplicate detection
    for i in range(30,n,97):
        src=max(0,i-7); rows[i]=rows[src].copy()
    df=pd.DataFrame(rows); Path(path).parent.mkdir(parents=True,exist_ok=True); df.to_csv(path,index=False); return df

if __name__ == "__main__":
    create_sample(Path(__file__).resolve().parents[1]/"data/raw/sample_grocery_products.csv")
