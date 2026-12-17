# Grocery Product Annotation Guidelines

## Purpose and scope
These guidelines define a consistent portfolio-simulation taxonomy for grocery and adjacent retail product records. Labels are assigned from the available product name, generic name, source category, ingredients and packaging text. Do not infer facts that are not supported by the record.

## Product category (choose one)
- **Dairy**: milk, cheese, yogurt/curd, butter, cream, paneer and dairy-based products.
- **Beverages**: drinking water, juice, soft drinks, tea, coffee and ready-to-drink beverages.
- **Snacks**: chips, crisps, nuts sold as snacks, crackers, popcorn, confectionery and snack bars.
- **Bakery**: bread, buns, cakes, muffins, biscuits, pastries and baked goods.
- **Fruits and Vegetables**: fresh or minimally processed fruit, vegetables and herbs.
- **Meat and Seafood**: meat, poultry, fish and shellfish, fresh or preserved.
- **Frozen Foods**: products explicitly identified as frozen, including frozen meals, vegetables and desserts.
- **Pantry Staples**: shelf-stable cooking staples such as rice, flour, pasta, pulses, oils, spices, sugar and sauces.
- **Other**: non-food products, mixed/ambiguous products, or products that cannot be assigned confidently to a listed category.

If a record contains evidence for multiple categories, or the name is missing/too generic, use **Other** as the suggestion and mark for manual review. The taxonomy is a project taxonomy, not an official Open Food Facts taxonomy.

## Product type
- **Food**: edible products or ingredients intended for human consumption.
- **Non-food**: household, personal-care or other non-edible retail products.
- **Unknown**: evidence is insufficient or contradictory.

Do not decide from packaging alone. A product with no reliable name or category evidence should be Unknown and reviewed.

## Packaging type
- **Bottle**: bottle-shaped container, including plastic or glass bottles.
- **Can**: metal beverage/food can or tin.
- **Packet**: flexible packet, pouch, sachet or wrapper.
- **Box**: rigid box or carton.
- **Jar**: jar-shaped container.
- **Bag**: bag or sack.
- **Other**: packaging is described but does not fit the listed shapes (e.g. tray, cup, tub).
- **Unknown**: packaging is absent or cannot be determined.

## Confidence and manual review
The rule-based engine emits a suggestion and a confidence band (High/Medium/Low). Confidence is a triage aid, not a probability. A suggestion is not a verified annotation. Review is required when category or packaging confidence is not High, product type confidence is Low, product name is missing, barcode is duplicated, or a label falls outside the allowed values.

## Ambiguous and insufficient records
- Never fabricate a brand, ingredient, barcode, category or package.
- Keep source fields unchanged; corrections belong in separate annotation fields.
- Leave a final human-reviewed label blank until a reviewer makes a decision.
- Escalate conflicting evidence and retain a concise review reason.
- A duplicate barcode is a potential duplicate, not automatic proof of identical products; inspect product names and variants.

## Audit trail
The output preserves all raw fields and records the suggested labels, confidence bands, validation status and validation reasons. This demonstration does not claim a human reviewer completed the review queue.
