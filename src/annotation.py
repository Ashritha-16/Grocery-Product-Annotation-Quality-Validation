import re

CATEGORY_KEYWORDS = {
 "Dairy": ["milk", "cheese", "yogurt", "yoghurt", "butter", "cream", "curd", "paneer", "ghee"],
 "Beverages": ["juice", "water", "cola", "soda", "coffee", "tea", "drink", "beverage", "lemonade", "milkshake"],
 "Snacks": ["chips", "crisps", "cracker", "popcorn", "nuts", "trail mix", "pretzel", "chocolate", "candy", "cookie"],
 "Bakery": ["bread", "bun", "cake", "muffin", "croissant", "biscuit", "pastry", "rusk", "loaf"],
 "Fruits and Vegetables": ["apple", "banana", "orange", "mango", "tomato", "potato", "onion", "carrot", "spinach", "lettuce", "vegetable", "fruit", "grape", "broccoli"],
 "Meat and Seafood": ["chicken", "beef", "pork", "fish", "salmon", "tuna", "shrimp", "prawn", "mutton", "sausage", "meat"],
 "Frozen Foods": ["frozen", "ice cream", "frozen pizza", "frozen peas", "frozen fries"],
 "Pantry Staples": ["rice", "flour", "pasta", "noodle", "lentil", "beans", "sugar", "salt", "oil", "spice", "cereal", "oats", "honey", "sauce", "vinegar", "dal"]
}
FOOD_HINTS = set(sum(CATEGORY_KEYWORDS.values(), [])) | {"food", "grocery", "ingredient", "soup", "meal", "syrup", "jam"}
NONFOOD_HINTS = ["detergent", "shampoo", "soap", "toothpaste", "tissue", "cleaner", "dishwash", "battery", "toothbrush", "napkin"]
PACKAGING = {"Bottle":["bottle"],"Can":["can","tin"],"Packet":["packet","pouch","sachet","wrapper"],"Box":["box","carton"],"Jar":["jar"],"Bag":["bag","sack"]}

def _contains(text, words):
    return any(re.search(r"\b"+re.escape(w)+r"\b", text) for w in words)

def suggest_annotations(row):
    name_text = " ".join(str(row.get(c, "")) for c in ["product_name", "generic_name"]).lower()
    ingredient_text = str(row.get("ingredients", "")).lower()
    source_category = str(row.get("source_category", "")).strip()
    name_hits = [cat for cat, words in CATEGORY_KEYWORDS.items() if _contains(name_text, words)]
    # A normalized source category can resolve an ambiguous name; otherwise rely on name evidence first.
    if len(name_hits) == 1:
        category, cat_conf = name_hits[0], "High"
    elif source_category in set(CATEGORY_KEYWORDS) | {"Other"}:
        category, cat_conf = source_category, "High"
    elif len(name_hits) > 1:
        category, cat_conf = "Other", "Low"
    else:
        ingredient_hits = [cat for cat, words in CATEGORY_KEYWORDS.items() if _contains(ingredient_text, words)]
        if len(ingredient_hits) == 1:
            category, cat_conf = ingredient_hits[0], "Medium"
        else:
            category, cat_conf = "Other", "Low"
    text = " ".join([name_text, source_category.lower(), ingredient_text])
    if _contains(text, NONFOOD_HINTS): ptype, type_conf = "Non-food", "High"
    elif _contains(text, list(FOOD_HINTS)): ptype, type_conf = "Food", "Medium" if len(name_hits)!=1 else "High"
    else: ptype, type_conf = "Unknown", "Low"
    pack_text = " ".join([str(row.get("packaging","")), str(row.get("product_name",""))]).lower()
    pack_hits = [lab for lab, words in PACKAGING.items() if _contains(pack_text, words)]
    if len(pack_hits)==1: packaging, pack_conf = pack_hits[0], "High"
    elif len(pack_hits)>1: packaging, pack_conf = "Unknown", "Low"
    else: packaging, pack_conf = ("Other", "Low") if row.get("packaging","") else ("Unknown", "Low")
    return category, ptype, packaging, cat_conf, type_conf, pack_conf
