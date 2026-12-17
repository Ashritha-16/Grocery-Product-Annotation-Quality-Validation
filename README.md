# Grocery Product Data Annotation & Quality Validation

> **Portfolio simulation only.** This project is an independent demonstration of product-data annotation workflows. It is not Amazon work, does not represent Amazon policies or systems, and does not claim professional annotation experience.

## Project overview
A reproducible Python + Excel workflow that ingests grocery product records, proposes product category/type/packaging labels, flags data-quality issues, validates labels against a documented taxonomy, and produces review-ready CSV reports plus an Excel 2019 dashboard.

## Business problem
Grocery catalogs contain inconsistent descriptions, missing attributes, duplicate identifiers and uneven category/packaging metadata. These issues can reduce catalog searchability, product discoverability and downstream reporting quality. This project demonstrates a structured review process that preserves source data and separates automated suggestions from accepted annotations.

## Dataset and attribution
The checked-in dataset `data/raw/sample_grocery_products.csv` is a **synthetic demonstration dataset** generated deterministically by `src/create_sample_data.py`. Its 1,000 rows are not real product records and must not be described as Open Food Facts observations. Deliberate missing fields and duplicate barcodes are injected to test the quality checks. All reported metrics are calculated from this included sample.

For real records, the project includes an optional Open Food Facts API downloader (`--download-openfoodfacts`). Open Food Facts product data is community-contributed; the database is available under ODbL 1.0 and individual contents under DbCL. Reusers must review the official terms, provide attribution and comply with share-alike obligations where applicable. Attribution: **“Contains information from Open Food Facts, which is made available under the Open Database License (ODbL).”** Product images have separate licensing and are not downloaded or redistributed here. Sources: [Open Food Facts API search documentation](https://openfoodfacts.github.io/documentation/docs/Product-Opener/v2/search/get-search/) · [Open Food Facts license guidance](https://openfoodfacts.github.io/documentation/docs/Product-Opener/api/tutorials/license-be-on-the-legal-side/) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The downloader fetches up to 1,000 records from the public API at run time; live results may change. Use it only after reviewing current API terms and rate limits. The project deliberately does not bundle a downloaded third-party dataset because network access was unavailable during this build.

### Expected normalized input schema
`product_name, generic_name, brand, source_category, ingredients, packaging, barcode, source_product_type`. If using another source, map its columns to this schema and retain its source attribution.

## Annotation taxonomy
- **Category:** Dairy; Beverages; Snacks; Bakery; Fruits and Vegetables; Meat and Seafood; Frozen Foods; Pantry Staples; Other.
- **Product type:** Food; Non-food; Unknown.
- **Packaging:** Bottle; Can; Packet; Box; Jar; Bag; Other; Unknown.

Full definitions, ambiguity rules, confidence handling and manual-review guidance are in [`guidelines/annotation_guidelines.md`](guidelines/annotation_guidelines.md). Automated rules are assistive only. Low-confidence, ambiguous, incomplete or duplicate records are routed to `Review Required`. Final human-reviewed labels remain blank until a reviewer fills them in; the code does not pretend automated suggestions are human decisions.

## Tools
Python 3.10+ · Pandas · NumPy · OpenPyXL · Microsoft Excel 2019-compatible workbook. No paid API, cloud service, deep-learning model or external ML framework is required.

## Workflow
1. Load and normalize raw CSV fields without overwriting source values.
2. Explore dimensions, types, missing fields and duplicate barcodes.
3. Generate rule-based category, product-type and packaging suggestions with confidence bands. Exact normalized source categories can resolve ambiguous names; nonstandard source categories are flagged.
4. Create record-level quality issue flags.
5. Validate allowed labels and route uncertain records for manual review.
6. Preserve suggested labels, validation reasons and blank reviewer correction fields as an audit trail.
7. Export processed CSVs and an Excel dashboard.

## Quality checks and validation
Checks cover missing product name, barcode, brand, ingredients, packaging and source category, duplicate non-empty barcodes, invalid taxonomy labels and low-confidence suggestions. Validation pass means **all automated rules passed for that record**; it is not human-reviewed annotation accuracy. Completion means all three suggestion fields were populated, including conservative fallback labels; it does not imply correctness.

## Actual results (included synthetic sample)
The current checked-in sample contains 1,000 generated rows. The following values were recalculated by a successful end-to-end run of `python main.py`; `outputs/summary_metrics.csv` is the machine-generated metric export.

| Metric | Result | Definition |
|---|---:|---|
| Total products | 1,000 | Input records, including intentionally duplicated records |
| Annotated products | 1,000 | All three suggestion fields populated; includes fallback labels |
| Products requiring review | 223 | Failed at least one confidence, completeness, duplicate or taxonomy validation rule |
| Missing field instances | 99 | Count of individual missing-field issue flags, not unique products |
| Duplicate records | 10 | Repeated non-empty barcode occurrences after the first record |
| Label uncertainty records | 207 | Unique records with at least one non-high-confidence label condition |
| Annotation completion | 100.0% | Populated suggestion fields / total records; not correctness |
| Rule-based validation pass | 77.7% | Records passing all implemented automated checks / total records |

Category suggestion distribution: Dairy 139; Snacks 136; Beverages 135; Pantry Staples 135; Other 97; Fruits and Vegetables 90; Bakery 90; Frozen Foods 90; Meat and Seafood 88. Product type: Food 815; Unknown 95; Non-food 90. Packaging: Packet 224; Bag 224; Bottle 222; Box 90; Other 89; Can 88; Jar 44; Unknown 19.

These are metrics from the synthetic test fixture, not real-world product-catalog performance. Rule-based validation pass rate is not annotation accuracy or human quality score.

## Excel dashboard
Workbook: [`reports/Grocery_Product_Annotation_Quality_Report.xlsx`](reports/Grocery_Product_Annotation_Quality_Report.xlsx). Sheets: Summary Dashboard, Raw Data, Annotated Data, Annotation Guidelines, Data Quality Issues, Validation Report. Includes KPI cells, category/type/packaging charts, tables, filters, frozen headers and status conditional formatting. Open in Microsoft Excel 2019.

### Dashboard screenshots
- `[Add screenshot: Summary Dashboard]`
- `[Add screenshot: Annotated Data review queue]`

No screenshots are included because no genuine Excel application screenshots were captured during generation.

## Project structure
```text
grocery-product-data-annotation/
├── data/
│   ├── raw/sample_grocery_products.csv
│   └── processed/
├── guidelines/annotation_guidelines.md
├── notebooks/
├── outputs/
├── reports/Grocery_Product_Annotation_Quality_Report.xlsx
├── tests/test_workflow.py
├── src/
│   ├── annotation.py
│   ├── create_sample_data.py
│   ├── data_loader.py
│   ├── download_openfoodfacts.py
│   ├── quality_checks.py
│   ├── reporting.py
│   └── validation.py
├── main.py
├── requirements.txt
└── README.md
```

## Installation and execution
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Regenerate the deterministic synthetic sample and run it:
```bash
python main.py --make-sample
python main.py
```

Download live Open Food Facts records (internet required):
```bash
python main.py --download-openfoodfacts --input data/raw/openfoodfacts_products.csv
```

Run a supplied CSV after mapping it to the normalized schema:
```bash
python main.py --input data/raw/your_products.csv
```

## Limitations and future improvements
- Rule-based keyword suggestions can miss context, synonyms and multilingual names; confidence bands are heuristic, not calibrated probabilities.
- The included synthetic sample is for testing only; replace it with licensed real records before presenting domain findings.
- No human reviewer has adjudicated the sample. Add a reviewer workflow, double annotation and adjudication before calculating inter-annotator agreement or label accuracy.
- Barcode duplication is a review signal; variants can share identifiers in malformed or merged data.
- Future improvements: source-specific mapping, multilingual rules, reviewer assignment, versioned taxonomy, stratified quality sampling, inter-annotator agreement, and Power Query/Power Pivot analysis.

## Interview positioning
Explain the distinction between source attributes, machine-generated suggestions, validation rules and human-approved final labels. Discuss how you would prioritize missing identifiers, duplicates and ambiguous taxonomy cases, document edge cases, and protect original data.
