"""Transcribe the DATA sheet of the supplementary workbook (sources/12877_2024_5140_MOESM1_ESM.xlsx,
saved from the PMC Open Access copy) into PMC11197279-participant-ages.csv.

Columns are the sheet's own names. Formula cells are not copied (age, group and the demographic and
score columns used by checks.py are all typed values). Needs openpyxl; replay.py and checks.py do not.
"""
import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
KEEP = ["Groups", "subject", "age", "education", "gender", "CBTT", "SMT"]

wb = openpyxl.load_workbook(HERE / "sources" / "12877_2024_5140_MOESM1_ESM.xlsx")
ws = wb["DATA"]
dd = wb["Demographic differences"]   # 77 healthy rows, same participants; its 'age' column is column B
header = [c.value for c in ws[1]]
idx = [header.index(k) for k in KEEP]
with open(HERE / "PMC11197279-participant-ages.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["sheet_row"] + KEEP + ["age_in_Demographic_differences_sheet"])
    for r in ws.iter_rows(min_row=2, max_row=93):
        vals = [r[i].value for i in idx]
        if isinstance(vals[3], str):
            vals[3] = vals[3].replace("\xa0", " ")
        r0 = r[0].row
        dd_age = dd.cell(row=r0, column=2).value if r0 <= dd.max_row else ""
        w.writerow([r0] + vals + [dd_age])
print("wrote", ws.max_row - 1, "rows")
