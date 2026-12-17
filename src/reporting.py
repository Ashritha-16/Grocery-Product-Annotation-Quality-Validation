from pathlib import Path
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.chart import BarChart, DoughnutChart, Reference
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter

def metrics(df, issues, validated):
    total=len(df); annotated=int((df[["suggested_category","suggested_product_type","suggested_packaging_type"]].ne("").all(axis=1)).sum())
    review=int((validated.validation_status=="Review Required").sum()); pass_n=int(validated.validation_pass.sum())
    return {"Total products":total,"Annotated products":annotated,"Products requiring review":review,"Missing field instances":int(issues.issue_type.str.startswith("Missing").sum()) if len(issues) else 0,"Duplicate records":int((issues.issue_type=="Duplicate barcode").sum()) if len(issues) else 0,"Label inconsistencies / uncertainty":int(validated.validation_reasons.str.contains("needs review|uncertain|Invalid",case=False,regex=True).sum()),"Annotation completion %":round(100*annotated/total,2) if total else 0,"Validation pass %":round(100*pass_n/total,2) if total else 0}

def export_workbook(path, raw, annotated, guidelines, issues, validation, m):
    wb=Workbook(); ws=wb.active; ws.title="Summary Dashboard"
    navy="17365D"; blue="D9EAF7"; light="F3F6FA"; green="E2F0D9"; red="FCE4D6"; white="FFFFFF"
    ws.sheet_view.showGridLines=False; ws.merge_cells("A1:H1"); ws["A1"]="GROCERY PRODUCT ANNOTATION & QUALITY DASHBOARD"; ws["A1"].font=Font(size=16,bold=True,color=white); ws["A1"].fill=PatternFill("solid",fgColor=navy); ws["A1"].alignment=Alignment(horizontal="center")
    ws.merge_cells("A2:H2"); ws["A2"]="Portfolio simulation | Open Food Facts schema-compatible synthetic sample | Metrics calculated from included records"; ws["A2"].font=Font(italic=True,color="666666",size=9)
    kpis=list(m.items()); positions=[("A4","B4"),("C4","D4"),("E4","F4"),("G4","H4"),("A7","B7"),("C7","D7"),("E7","F7"),("G7","H7")]
    for (label,val),(a,b) in zip(kpis,positions):
        ws[a]=label; ws[b]=val; ws[a].font=Font(bold=True,color=white); ws[a].fill=PatternFill("solid",fgColor=navy); ws[b].font=Font(bold=True,size=14,color=navy); ws[b].fill=PatternFill("solid",fgColor=blue); ws[a].alignment=ws[b].alignment=Alignment(horizontal="center",vertical="center",wrap_text=True)
        if "%" in label: ws[b].number_format='0.00"%"'
    for row in [4,7]: ws.row_dimensions[row].height=34
    # Chart source tables on dashboard, located to the right / lower area
    cat=annotated.suggested_category.value_counts().rename_axis("Category").reset_index(name="Count")
    typ=annotated.suggested_product_type.value_counts().rename_axis("Product Type").reset_index(name="Count")
    pack=annotated.suggested_packaging_type.value_counts().rename_axis("Packaging").reset_index(name="Count")
    status=validation.validation_status.value_counts().rename_axis("Status").reset_index(name="Count")
    issue=issues.issue_type.value_counts().rename_axis("Issue").reset_index(name="Count") if len(issues) else pd.DataFrame(columns=["Issue","Count"])
    blocks=[("A11",cat,"Category distribution"),("D11",typ,"Product type distribution"),("G11",pack,"Packaging distribution"),("A29",status,"Annotation status"),("D29",issue,"Quality issue breakdown")]
    for cell,frame,title in blocks:
        from openpyxl.utils.cell import coordinate_from_string
        col,row=coordinate_from_string(cell); cidx=__import__('openpyxl').utils.column_index_from_string(col)
        ws.cell(row,cidx,title).font=Font(bold=True,color=white); ws.cell(row,cidx).fill=PatternFill("solid",fgColor=navy)
        for j,h in enumerate(frame.columns): ws.cell(row+1,cidx+j,h).font=Font(bold=True)
        for ri,vals in enumerate(frame.itertuples(index=False,name=None),row+2):
            for j,v in enumerate(vals): ws.cell(ri,cidx+j,v)
    def add_chart(cell, data_col, cats_col, nrows, title, kind="bar"):
        ch=BarChart() if kind=="bar" else DoughnutChart(); ch.title=title; ch.height=7; ch.width=11
        data=Reference(ws,min_col=data_col,min_row=12,max_row=11+nrows); cats=Reference(ws,min_col=cats_col,min_row=13,max_row=12+nrows)
        ch.add_data(data,titles_from_data=True); ch.set_categories(cats); ch.legend=None; ws.add_chart(ch,cell)
    add_chart("A16",2,1,len(cat),"Products by category")
    add_chart("D16",5,4,len(typ),"Products by type")
    add_chart("G16",8,7,len(pack),"Products by packaging")
    # Other sheets
    sheets=[("Raw Data",raw),("Annotated Data",annotated),("Data Quality Issues",issues),("Validation Report",validation),("Annotation Guidelines",guidelines)]
    for name,frame in sheets:
        sh=wb.create_sheet(name); sh.sheet_view.showGridLines=False
        if frame is None or len(frame.columns)==0: frame=pd.DataFrame({"No records":[]})
        sh.append(list(frame.columns))
        for row in frame.itertuples(index=False,name=None): sh.append([None if pd.isna(x) else x for x in row])
        sh.freeze_panes="A2"; sh.auto_filter.ref=sh.dimensions
        for cell in sh[1]: cell.font=Font(bold=True,color=white); cell.fill=PatternFill("solid",fgColor=navy); cell.alignment=Alignment(wrap_text=True,vertical="center")
        sh.row_dimensions[1].height=32
        for col in sh.columns:
            letter=get_column_letter(col[0].column); maxlen=max([len(str(c.value)) if c.value is not None else 0 for c in list(col)[:300]]+[10]); sh.column_dimensions[letter].width=min(max(maxlen+2,12),42)
        if sh.max_row>1 and sh.max_column>0:
            ref=f"A1:{get_column_letter(sh.max_column)}{sh.max_row}"; tab=Table(displayName="T"+''.join(ch for ch in name.title() if ch.isalnum())[:20],ref=ref); tab.tableStyleInfo=TableStyleInfo(name="TableStyleMedium2",showRowStripes=True,showColumnStripes=False); sh.add_table(tab)
        if name=="Annotated Data":
            headers={c.value:c.column for c in sh[1]}
            if "validation_status" in headers:
                col=get_column_letter(headers["validation_status"]); sh.conditional_formatting.add(f"{col}2:{col}{sh.max_row}",FormulaRule(formula=[f'{col}2="Review Required"'],fill=PatternFill("solid",fgColor=red)))
                sh.conditional_formatting.add(f"{col}2:{col}{sh.max_row}",FormulaRule(formula=[f'{col}2="Accepted - rule-based"'],fill=PatternFill("solid",fgColor=green)))
    # Add status and issue charts using their compact dashboard summary tables.
    def add_summary_chart(anchor, start_row, start_col, count, title, doughnut=False):
        ch = DoughnutChart() if doughnut else BarChart()
        ch.title = title; ch.height = 7; ch.width = 11; ch.legend = None
        data = Reference(ws, min_col=start_col+1, min_row=start_row+1, max_row=start_row+count+1)
        cats = Reference(ws, min_col=start_col, min_row=start_row+2, max_row=start_row+count+1)
        ch.add_data(data, titles_from_data=True); ch.set_categories(cats); ws.add_chart(ch, anchor)
    add_summary_chart("A34", 29, 1, len(status), "Annotation status summary", True)
    if len(issue): add_summary_chart("D34", 29, 4, len(issue), "Data quality issue breakdown", False)

    # Formula-driven KPI cells. Excel 2019 recalculates these when the workbook opens.
    raw_last = len(raw) + 1; ann_last = len(annotated) + 1; issue_last = len(issues) + 1
    formula_map = {
        "B4": f"=COUNTA('Raw Data'!A2:A{raw_last})",
        "D4": f"=COUNTIFS('Annotated Data'!J2:J{ann_last},\"<>\",'Annotated Data'!K2:K{ann_last},\"<>\",'Annotated Data'!L2:L{ann_last},\"<>\")",
        "F4": f"=COUNTIF('Annotated Data'!Q2:Q{ann_last},\"Review Required\")",
        "H4": f"=COUNTIF('Data Quality Issues'!D2:D{issue_last},\"Missing*\")",
        "B7": f"=COUNTIF('Data Quality Issues'!D2:D{issue_last},\"Duplicate barcode\")",
        "D7": f"=SUMPRODUCT(--((('Annotated Data'!M2:M{ann_last}<>\"High\")+('Annotated Data'!N2:N{ann_last}=\"Low\")+('Annotated Data'!O2:O{ann_last}<>\"High\"))>0))",
        "F7": "=IFERROR(D4/B4*100,0)",
        "H7": f"=IFERROR(COUNTIF('Validation Report'!S2:S{ann_last},TRUE)/B4*100,0)"
    }
    # Keep displayed values meaningful in viewers that do not calculate formulas; Excel will refresh formulas.
    for cell, formula in formula_map.items(): ws[cell] = formula
    wb.calculation.fullCalcOnLoad=True; wb.calculation.forceFullCalc=True; wb.calculation.calcMode="auto"
    Path(path).parent.mkdir(parents=True,exist_ok=True); wb.save(path)
