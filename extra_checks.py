"""Two checks that use the generator: (1) no affine map reproduces the ages, (2) which stream positions
and which columns follow the order of the draws. Needs numpy and scipy; imports the stream code from replay.py.

Run:  python extra_checks.py
"""

import csv
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.optimize import linprog
from scipy.stats import rankdata

import replay

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "PMC11197279-participant-ages.csv", encoding="utf-8")))
healthy = [r for r in rows if r["Groups"] == "Healthy"]
age = np.array([float(r["age"]) for r in healthy])

# ---- 1. best affine map -------------------------------------------------------------------------
# The screen fits  age = a + b * z  (printed = round, held at the lower bound 65).  Find the (a, b) that minimise
# the largest excess over a rounding half-step (0.5) on the 77 healthy ages; excess 0 would be a perfect fit.
z = replay.r_rnorm(0, 77)
A, b = [], []
for zi, oi in zip(z, age):
    if oi > 65:
        A += [[1, zi, -1], [-1, -zi, -1]]
        b += [oi + 0.5, -(oi - 0.5)]
    else:                                  # 65 is the floor: any latent value up to 65.5 prints as 65 or is clipped
        A.append([1, zi, -1])
        b.append(65.5)
res = linprog([0, 0, 1], A_ub=A, b_ub=b, bounds=[(None, None), (0, None), (0, None)])
a_fit, b_fit, excess = res.x
g = a_fit + b_fit * z
miss = np.where(age > 65, np.abs(age - g), np.maximum(g - 65.0, 0))
print("1. Best affine map  age = round(a + b * z), floor 65, over all 77 healthy ages")
print(f"   a = {a_fit:.3f}, b = {b_fit:.3f}; largest miss = {0.5 + excess:.2f} age units (a perfect map needs <= 0.50)")
print(f"   {int((miss > 0.5).sum())} of 77 rows still miss by more than half a unit")

# ---- 2. rank agreement, every stream position ---------------------------------------------------
M = 20000
u = replay.r_unif(0, 2 * M + 2)
big = 134217728.0
streams = {
    "R normal (even alignment)": replay.qnorm((np.floor(big * u[0:2 * M:2]) + u[1:2 * M:2]) / big),
    "R normal (odd alignment: one runif first)": replay.qnorm((np.floor(big * u[1:2 * M + 1:2]) + u[2:2 * M + 2:2]) / big),
    "R uniform": u[:2 * M],
}


def best_window(col, stream):
    n = len(col)
    w = sliding_window_view(stream, n)
    rk = np.argsort(np.argsort(w, axis=1), axis=1).astype(float)
    rc = rankdata(col)
    rc = (rc - rc.mean()) / rc.std()
    rk = (rk - rk.mean(axis=1, keepdims=True)) / rk.std(axis=1, keepdims=True)
    rho = rk @ rc / n
    j = int(np.argmax(np.abs(rho)))
    far = np.abs(np.arange(len(rho)) - j) >= n          # windows that do not overlap the best one
    k = int(np.argmax(np.where(far, np.abs(rho), -1)))
    return j, float(rho[j]), k, float(rho[k])


cols = {
    "age, healthy (77)": age,
    "CBTT, healthy (77)": np.array([float(r["CBTT"]) for r in healthy]),
    "SMT, healthy (77)": np.array([float(r["SMT"]) for r in healthy]),
    "age, MCI and AD (15)": np.array([float(r["age"]) for r in rows if r["Groups"] != "Healthy"]),
}
print(f"\n2. Spearman rho between a column and every window of consecutive draws (first {M} normals, "
      f"{2 * M} uniforms of set.seed(0))")
print("   best |rho| over all windows, with its stream position:")
for cname, col in cols.items():
    parts = []
    for sname, s in streams.items():
        j, r_, k, r2 = best_window(col, s)
        parts.append(f"{sname}: position {j}, rho {r_:+.3f}; best non-overlapping window: position {k}, rho {r2:+.3f}")
    print(f"   {cname}")
    for p in parts:
        print(f"      {p}")
