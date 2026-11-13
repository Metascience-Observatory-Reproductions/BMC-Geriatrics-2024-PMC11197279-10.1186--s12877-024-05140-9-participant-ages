"""Consistency checks on PMC11197279 that need no random-number generator: the ages in the supplementary
workbook against what the paper reports. Needs numpy and scipy.

Run:  python checks.py
"""

import csv
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import kruskal, mannwhitneyu, rankdata

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "PMC11197279-participant-ages.csv", encoding="utf-8")))
by = {g: [r for r in rows if r["Groups"] == g] for g in ("Healthy", "MCI", "AD")}

# Table 2 of the paper, as printed: Age M (SD), n, Male n, CBTT M (SD), SMT Test M (SD)
TABLE2 = {"Healthy": (68.71, 3.98), "MCI": (70.64, 4.26), "AD": (72.32, 4.59)}

print("1. Age in the workbook against Table 2 (Age, M (SD))")
for g, (m, sd) in TABLE2.items():
    a = np.array([float(r["age"]) for r in by[g]])
    print(f"   {g:8s} n={len(a):2d}  workbook {a.mean():.2f} ({a.std(ddof=1):.2f})   Table 2 {m:.2f} ({sd:.2f})   "
          f"difference {a.mean() - m:+.2f} ({a.std(ddof=1) - sd:+.2f})")
a = np.array([float(r["age"]) for r in by["Healthy"]])
print(f"   the paper's text for the healthy group: n = 77; age M = 68.71; age SD = 3.98 (same as Table 2)")

print("\n2. Other Table 2 entries recomputed from the workbook (healthy group, n = 77)")
h = by["Healthy"]
print(f"   Male {sum(r['gender'] == 'M' for r in h)} / Female {sum(r['gender'] == 'F' for r in h)}   (Table 2: 38 / 39)")
edu = Counter(r["education"] for r in h)
print(f"   Education {dict(edu)}   (Table 2: 53 / 18 / 6)")
cb = np.array([float(r["CBTT"]) for r in h])
sm = np.array([float(r["SMT"]) for r in h])
print(f"   CBTT {cb.mean():.2f} ({cb.std(ddof=1):.2f})   (Table 2: 5.20 (0.81))")
print(f"   SMT test {sm.mean():.2f} ({sm.std(ddof=1):.2f})   (Table 2: 5.01 (0.68))")

print("\n3. The healthy ages as a set of values")
c = Counter(int(x) for x in a)
print("   counts:", dict(sorted(c.items())))
print(f"   minimum {int(a.min())}, held by {c[int(a.min())]} of 77 participants; "
      f"the paper's inclusion criterion: 'The participants had to be older than 65 years old'")
missing = [v for v in range(int(a.min()), int(a.max()) + 1) if v not in c]
print(f"   whole-year ages between {int(a.min())} and {int(a.max())} that nobody has: {missing}")
allv = sorted({int(float(r['age'])) for r in rows})
print(f"   all 92 participants together: values {allv}")

print("\n4. The two sheets")
same = sum(r["age"] == r["age_in_Demographic_differences_sheet"] for r in h)
print(f"   'age' on the DATA sheet equals 'age' on the 'Demographic differences' sheet in {same} of 77 healthy rows")

print("\n5. Tables 3 and 4 (SMT and CBTT rows) recomputed from the workbook, healthy group")
T3 = {"SMT": (36.32, 41.60, 842.50, 0.281), "CBTT": (38.88, 39.11, 745.50, 0.967)}   # MR males, MR females, U, p
T4 = {"SMT": ((40.80, 36.60, 30.20), (2164, 658, 182), 1.62, 0.443), "CBTT": ((38.20, 40.90, 20.20), (2026, 736, 241), 0.21, 0.897)}
gender = np.array([r["gender"] for r in h])
edu_arr = np.array([r["education"] for r in h])
levels = ["Diploma or below", "Associate and bachelor", "Postgraduate education"]
for col, x in (("SMT", sm), ("CBTT", cb)):
    rk = rankdata(x)
    u = mannwhitneyu(x[gender == "M"], x[gender == "F"], method="asymptotic")
    u_other = (gender == "M").sum() * (gender == "F").sum() - u.statistic
    t3 = T3[col]
    print(f"   Table 3 {col}: MR {rk[gender == 'M'].mean():.2f} / {rk[gender == 'F'].mean():.2f}, U {u_other:.1f}, p {u.pvalue:.3f}"
          f"   (paper {t3[0]} / {t3[1]}, U {t3[2]}, p {t3[3]})")
    k = kruskal(*[x[edu_arr == lv] for lv in levels])
    t4 = T4[col]
    print(f"   Table 4 {col}: MR " + " / ".join(f"{rk[edu_arr == lv].mean():.2f}" for lv in levels)
          + ", RS " + " / ".join(f"{rk[edu_arr == lv].sum():.0f}" for lv in levels)
          + f", chi2 {k.statistic:.2f}, p {k.pvalue:.3f}   (paper MR {t4[0]}, RS {t4[1]}, chi2 {t4[2]}, p {t4[3]})")
