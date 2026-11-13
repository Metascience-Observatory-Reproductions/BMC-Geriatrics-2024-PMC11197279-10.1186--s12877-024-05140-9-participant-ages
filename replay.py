"""Regenerate the order of the 77 healthy-group ages of PMC11197279 from R's set.seed(0); rnorm(77), with NumPy only.

Paper: Mirchi Z., Kheirkhah M.T., Khosrowabadi R., Fadardi J.S., Ramezani M., "Development of a real-world
simulated instrument for evaluating visuospatial working memory: a preliminary psychometric study on older
adults", BMC Geriatrics 24 (2024). https://doi.org/10.1186/s12877-024-05140-9
Source: supplementary workbook 12877_2024_5140_MOESM1_ESM.xlsx, column 'age' of the DATA sheet (rows 2-78, the
77 healthy participants) and of the 'Demographic differences' sheet, transcribed in PMC11197279-participant-ages.csv.

The stream is R's default generator: set.seed(0), then rnorm(77). R scrambles the seed, loads the Mersenne Twister
and turns each normal from two uniforms by inversion (R's RNG.c, norm_rand.c and qnorm.c, algorithm AS 241). This
script does all of that itself; NumPy's raw MT19937 only supplies the 32-bit words.

Recipe (in R: sort(age)[rank(rnorm(77))]):
  1. draw z[0..76] = set.seed(0); rnorm(77)
  2. sort the 77 published healthy ages ascending
  3. row i receives the sorted age whose position equals the rank of z[i] among the 77 draws
So the draws fix which row holds which age, but not the set of age values, which is taken from the published
column itself. The ages are not an affine function of the draws (see extra_checks.py): they are a step function of
them. Ties between equal ages do not matter because equal ages are interchangeable.

Run:  python replay.py   (needs only numpy; writes compare.csv; exits non-zero if any cell differs)
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 0
N = 77

# Reference values printed by R 4.x: set.seed(0); sprintf("%.17g", rnorm(3))
R_REFERENCE = [1.2629542848807933, -0.3262333607056494, 1.3297992629225006]


def r_unif(seed, n):
    """R: set.seed(seed); runif(n) as floats (Mersenne Twister, R's own seed scrambling)."""
    s = seed & 0xFFFFFFFF
    for _ in range(50):                                   # R: initial scrambling of the seed
        s = (69069 * s + 1) & 0xFFFFFFFF
    words = []
    for _ in range(625):                                  # R: 625 words, the first one is overwritten
        s = (69069 * s + 1) & 0xFFFFFFFF
        words.append(s)
    bg = np.random.MT19937()
    bg.state = {"bit_generator": "MT19937",
                "state": {"key": np.array(words[1:], dtype=np.uint32), "pos": 624}}   # R: dummy[0] = 624
    raw = bg.random_raw(n).astype(np.float64)
    u = raw * 2.3283064365386963e-10                      # R: MT_genrand() = genrand * 2^-32
    return np.clip(u, 0.5 * 2.328306437080797e-10, 1 - 0.5 * 2.328306437080797e-10)   # R: fixup()


def qnorm(p):
    """R's qnorm(p), lower tail, mean 0, sd 1 (Wichura's AS 241), vectorised."""
    p = np.asarray(p, dtype=np.float64)
    q = p - 0.5
    out = np.empty_like(p)
    c = np.abs(q) <= 0.425
    r = 0.180625 - q[c] * q[c]
    out[c] = q[c] * (((((((r * 2509.0809287301226727 + 33430.575583588128105) * r + 67265.770927008700853) * r
                         + 45921.953931549871457) * r + 13731.693765509461125) * r + 1971.5909503065514427) * r
                      + 133.14166789178437745) * r + 3.387132872796366608) / (
        ((((((r * 5226.495278852545925 + 28729.085735721942674) * r + 39307.89580009271061) * r
            + 21213.794301586595867) * r + 5394.1960214247511077) * r + 687.1870074920579083) * r
          + 42.313330701600911252) * r + 1.0)
    t = ~c
    r = np.where(q[t] < 0, p[t], 1.0 - p[t])
    r = np.sqrt(-np.log(r))
    val = np.empty_like(r)
    m = r <= 5.0
    a = r[m] - 1.6
    val[m] = (((((((a * 7.7454501427834140764e-4 + 0.0227238449892691845833) * a + 0.24178072517745061177) * a
                  + 1.27045825245236838258) * a + 3.64784832476320460504) * a + 5.7694972214606914055) * a
               + 4.6303378461565452959) * a + 1.42343711074968357734) / (
        ((((((a * 1.05075007164441684324e-9 + 5.475938084995344946e-4) * a + 0.0151986665636164571966) * a
            + 0.14810397642748007459) * a + 0.68976733498510000455) * a + 1.6763848301838038494) * a
          + 2.05319162663775882187) * a + 1.0)
    a = r[~m] - 5.0
    val[~m] = (((((((a * 2.01033439929228813265e-7 + 2.71155556874348757815e-5) * a + 0.0012426609473880784386) * a
                   + 0.026532189526576123093) * a + 0.29656057182850489123) * a + 1.7848265399172913358) * a
                + 5.4637849111641143699) * a + 6.6579046435011037772) / (
        ((((((a * 2.04426310338993978564e-15 + 1.4215117583164458887e-7) * a + 1.8463183175100546818e-5) * a
            + 7.868691311456132591e-4) * a + 0.0148753612908506148525) * a + 0.13692988092273580531) * a
          + 0.59983220655588793769) * a + 1.0)
    val = np.where(q[t] < 0, -val, val)
    out[t] = val
    return out


def r_rnorm(seed, n):
    """R: set.seed(seed); rnorm(n)  (norm.type 'Inversion': two uniforms per normal, BIG = 2^27)."""
    big = 134217728.0
    u = r_unif(seed, 2 * n)
    u1, u2 = u[0::2], u[1::2]
    return qnorm((np.floor(big * u1) + u2) / big)


def load():
    rows = list(csv.DictReader(open(HERE / "PMC11197279-participant-ages.csv", encoding="utf-8")))
    healthy = [r for r in rows if r["Groups"] == "Healthy"]
    assert len(healthy) == N
    return healthy


def assign(z, ages):
    """Sorted ages handed out by the rank of the draws (rank 0 = smallest draw gets the smallest age)."""
    order = np.argsort(z, kind="stable")
    rank = np.empty(len(z), dtype=int)
    rank[order] = np.arange(len(z))
    return np.sort(np.asarray(ages, dtype=float))[rank], rank


def log10_chance(ages):
    """log10 of the share of the 77! row orders that put the ages in this non-decreasing order of the draws:
    (product of the factorials of the counts of each age value) / 77!."""
    counts = {}
    for a in ages:
        counts[a] = counts.get(a, 0) + 1
    ln = sum(math.lgamma(c + 1) for c in counts.values()) - math.lgamma(len(ages) + 1)
    return ln / math.log(10)


def main():
    z = r_rnorm(SEED, N)
    assert np.allclose(z[:3], R_REFERENCE, rtol=0, atol=1e-13), "stream does not match R's set.seed(0); rnorm()"
    healthy = load()
    pub = [float(r["age"]) for r in healthy]
    pub_dd = [float(r["age_in_Demographic_differences_sheet"]) for r in healthy]
    gen, rank = assign(z, pub)
    out = []
    ok = ok_dd = 0
    for i, r in enumerate(healthy):
        d = pub[i] - float(gen[i])
        ok += d == 0
        ok_dd += pub_dd[i] == float(gen[i])
        out.append({"sheet_row": r["sheet_row"], "subject": r["subject"], "draw": repr(float(z[i])),
                    "rank_of_draw": int(rank[i]) + 1, "published": r["age"], "generated": repr(float(gen[i])),
                    "diff": "0" if d == 0 else f"{d:.2e}"})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"DATA sheet, column 'age', rows 2-78: {ok} of {N} cells equal the age the draws' ranks assign")
    print(f"Demographic differences sheet, column 'age', rows 2-78: {ok_dd} of {N} cells equal it")
    print(f"{len(set(pub))} distinct age values; share of row orders consistent with the draws' order: "
          f"10^{log10_chance(pub):.1f} (before allowing for the number of generators and seeds searched)")
    total = ok + ok_dd
    print(f"\n{total} of {2 * N} cells reproduced (77 on DATA, 77 on Demographic differences; ages assigned by the "
          f"rank order of set.seed(0); rnorm(77)).")
    return 0 if total == 2 * N else 1


if __name__ == "__main__":
    sys.exit(main())
