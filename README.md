# Reproducing data in "Development of a real-world simulated instrument for evaluating visuospatial working memory: a preliminary psychometric study on older adults" with a random number generator

**Summary**
- The `age` column of the 77 healthy participants (rows 2-78 of the DATA sheet, repeated on the "Demographic differences" sheet) has exactly the order of the 77 numbers of R's `set.seed(0); rnorm(77)`: hand out the sorted ages by the rank of each draw and **154 of 154 cells** (77 per sheet) come out as published.
- This is a match of order, not of values. The ages are a step function of the draws, not an affine image of them, and the 11 distinct age values (65 to 80) are taken from the published column itself. The generator fixes which row holds which age.
- Fixing the ages as a set, the share of row orders that follow the draws' order is 10^-64.6.
- The paper presents these ages as those of "77 healthy older adults" it recruited and does not mention simulation or randomisation of them. Table 2 reports their mean (SD) as 68.71 (3.98); the workbook's ages give 69.01 (3.74).
- No other numeric column of the workbook follows this stream, and the 15 MCI and AD ages do not.

## Paper

Mirchi Z., Kheirkhah M.T., Khosrowabadi R., Fadardi J.S., Ramezani M. "Development of a real-world simulated instrument for evaluating visuospatial working memory: a preliminary psychometric study on older adults." *BMC Geriatrics* 2024; 24.
[doi:10.1186/s12877-024-05140-9](https://doi.org/10.1186/s12877-024-05140-9) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC11197279).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The supplementary workbook `12877_2024_5140_MOESM1_ESM.xlsx` ("Supplementary Material 1") has three sheets: DATA (92 participants, 59 columns: group, subject, age, demographics, Corsi block-tapping score `CBTT`, Spatial Memory Table scores, questionnaire items), "Demographic differences" (the 77 healthy participants) and "Face and Content". `PMC11197279-participant-ages.csv` transcribes the DATA columns used here (`Groups`, `subject`, `age`, `education`, `gender`, `CBTT`, `SMT`) and the `age` column of "Demographic differences"; `transcribe.py` writes it.

The Methods say: "In a two-session study, 77 healthy older adults, eight patients with mild cognitive impairment (MCI), and seven patients with Alzheimer’s disease (AD) were recruited to complete the wayfinding questionnaire (WQ), the Corsi block-tapping task (CBTT), and the Spatial Memory Table (SMT)." Participants: "The participants had to be older than 65 years old and have normal or corrected-to-normal vision and hearing." The healthy group is described with "age M = 68.71; age SD = 3.98". Results: "Table 2 shows the demographic characteristics of the participants, such as age, gender, education level, and history of neurological or psychiatric problems". Data availability: "The datasets used and/or analyzed during the current study available from the corresponding author on reasonable request." The word "simulated" in the title refers to the instrument; the only randomness the paper mentions is that "the processor randomly determined which screens should be illuminated" in the task. The supplementary file has no description.

## Finding

In R, the recipe is:

```r
set.seed(0)
z <- rnorm(77)                       # draws 1-77 of the stream, no draws skipped
age_by_row <- sort(age)[rank(z)]     # age = the 77 healthy ages (rows 2-78); the smallest draw gets the smallest age
```

- Each of the 77 draws gets a rank 1-77 and the row receives the age at that position of the sorted ages. Equal ages are interchangeable, so ties need no rule. Rows 2-78 follow the draws in order (row 2 uses the first draw).
- The ranks 1-20 all carry age 65, 21-27 age 66, 28-39 age 68, and so on up to age 80 (table below), with no exception.
- The screen fitted an affine map, `age = a + b * z`, to rows 42-78 of each sheet (it counted 30 of those 37 values). That form does not fit exactly: the best affine map over all 77 ages misses by up to 0.93 years where 0.50 would be a perfect rounding fit (check 1 below). The rank form fits all of them.
- The paper does not say these ages were simulated, shuffled or generated.
- To run: `python replay.py` (NumPy only). It prints:

```
154 of 154 cells reproduced (77 on DATA, 77 on Demographic differences; ages assigned by the rank order of set.seed(0); rnorm(77)).
```

## Published vs generated values

Row-by-row, built from `compare.csv` (all 77 rows are there; the column is identical on the other sheet):

<table>
<tr><th colspan="2">row</th><th colspan="2">draw of <code>rnorm(77)</code></th><th colspan="2">age</th></tr>
<tr><th>sheet row</th><th>subject</th><th>z</th><th>rank</th><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>1</td><td>1.263</td><td>72</td><td>75</td><td>75</td></tr>
<tr><td>3</td><td>2</td><td>-0.326</td><td>27</td><td>66</td><td>66</td></tr>
<tr><td>4</td><td>3</td><td>1.330</td><td>74</td><td>75</td><td>75</td></tr>
<tr><td>5</td><td>4</td><td>1.272</td><td>73</td><td>75</td><td>75</td></tr>
<tr><td>6</td><td>5</td><td>0.415</td><td>56</td><td>70</td><td>70</td></tr>
<tr><td>7</td><td>6</td><td>-1.540</td><td>3</td><td>65</td><td>65</td></tr>
<tr><td>8</td><td>7</td><td>-0.929</td><td>12</td><td>65</td><td>65</td></tr>
<tr><td>9</td><td>8</td><td>-0.295</td><td>29</td><td>68</td><td>68</td></tr>
<tr><td colspan="6">&hellip; 66 more rows in <code>compare.csv</code> &hellip;</td></tr>
<tr><td>76</td><td>75</td><td>0.664</td><td>61</td><td>71</td><td>71</td></tr>
<tr><td>77</td><td>76</td><td>1.101</td><td>68</td><td>74</td><td>74</td></tr>
<tr><td>78</td><td>77</td><td>0.144</td><td>46</td><td>69</td><td>69</td></tr>
</table>

Each age value occupies one block of consecutive ranks:

<table>
<tr><th>age (published)</th><th>rows</th><th>ranks of their draws</th><th>smallest and largest draw</th></tr>
<tr><td>65</td><td>20</td><td>1&ndash;20</td><td>-2.224 to -0.649</td></tr>
<tr><td>66</td><td>7</td><td>21&ndash;27</td><td>-0.543 to -0.326</td></tr>
<tr><td>68</td><td>12</td><td>28&ndash;39</td><td>-0.299 to -0.055</td></tr>
<tr><td>69</td><td>7</td><td>40&ndash;46</td><td>-0.011 to 0.144</td></tr>
<tr><td>70</td><td>11</td><td>47&ndash;57</td><td>0.242 to 0.436</td></tr>
<tr><td>71</td><td>4</td><td>58&ndash;61</td><td>0.504 to 0.664</td></tr>
<tr><td>73</td><td>4</td><td>62&ndash;65</td><td>0.727 to 0.832</td></tr>
<tr><td>74</td><td>5</td><td>66&ndash;70</td><td>0.992 to 1.157</td></tr>
<tr><td>75</td><td>4</td><td>71&ndash;74</td><td>1.238 to 1.330</td></tr>
<tr><td>77</td><td>1</td><td>75&ndash;75</td><td>1.758 to 1.758</td></tr>
<tr><td>80</td><td>2</td><td>76&ndash;77</td><td>2.405 to 2.441</td></tr>
</table>

## Supporting observations (`python checks.py`, `python extra_checks.py`)

1. **No affine map fits.** The best `round(a + b * z)` with a floor at 65 (a = 68.58, b = 5.05) still misses by up to 0.93 age units and 18 of 77 rows by more than half a unit (`extra_checks.py`).
2. **Only this column, only this position.** Rank correlation of each column with every window of consecutive draws (the first 20,000 normals, in both alignments, and 40,000 uniforms of `set.seed(0)`): the age column reaches rho 0.987 at stream position 0, and no non-overlapping window of the same stream gets past 0.47 (the best of the other two streams is 0.50). `CBTT` and `SMT` reach only 0.45 to 0.53 anywhere. A screen of the 24 other numeric DATA columns with more than two distinct values (`screen/other_columns.csv`, `screen/out/`) found nothing.
3. **Ages against Table 2.** Workbook ages: healthy 69.01 (3.74), MCI 70.88 (4.26), AD 72.29 (5.06). Table 2: 68.71 (3.98), 70.64 (4.26), 72.32 (4.59). The same workbook gives Table 2's gender counts (38 / 39), education counts (53 / 18 / 6), `SMT` test 5.01 (0.68) and `CBTT` 5.21 (0.81, printed 5.20).
4. **Other statistics match.** The SMT and CBTT rows of Tables 3 and 4 (mean ranks, U, rank sums, p) are recomputed from the workbook; the one exception is the CBTT postgraduate mean rank, printed 20.2 where its rank sum 241 over 6 participants gives 40.2.
5. **The set of ages.** 20 of 77 healthy participants are exactly 65, the minimum, although the inclusion criterion is "older than 65"; nobody is 67, 72, 76, 78 or 79 while 66 has 7 and 68 has 12.
6. **Both sheets agree.** The `age` columns of DATA and "Demographic differences" are identical in all 77 rows.

## Not explained

- How the ages came to follow the draws. The match shows that the order of the ages follows the order of these draws; it does not show how. It would arise if real ages were reassigned to rows by `order(rnorm(77))` (for example to break the link to other columns), if ages were sampled by quantiles of the draws, or from a template or placeholder; the data cannot say which.
- Where the 11 age values and their frequencies come from, including the 20 at exactly 65 and the gaps.
- Why Table 2's age mean and SD (68.71 and 3.98) differ from the workbook's ages (69.01 and 3.74), while Table 2's other values agree with it (check 3).
- The 8 MCI and 7 AD ages, and every non-numeric column (gender, education, and so on): no stream position was found for them. For 15 values, windows of 20,000 positions reach rho 0.9 by chance (check 2), so no claim is made.

## Open checks

- Compare with the participant-level ages, available "on reasonable request" (not asked).
- Look for an earlier version of the work (a thesis or preprint by the first author); none was searched for.
- Other seeds, and stream positions beyond the first 20,000 normals, were not scanned against the other columns.

## Technical notes

- R's `rnorm` (inversion) uses two uniforms of the Mersenne Twister for each normal; `replay.py` reimplements R's seed scrambling, `unif_rand` and `qnorm` and checks the first three draws against R's printed values. The screen's label for this stream is `r_mt:normal:even`, seed 0, stream positions 40-76 (the first 40 rows are not part of its fit).
- The share 10^-64.6 is the product of the factorials of the counts of each age value divided by 77!. The screen's index holds 26,489 generator-seed streams (`screen/run_meta.json`), which moves the exponent by about 4.
- The screen's own replay kit (`rngdetect_replay_kit/`) uses the affine map and reproduces 48 of 58 claimed cells in R; the other 10 are within one unit of the last printed digit, so the kit's `replay.R` exits non-zero. The rank recipe above reproduces every cell.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 12877_2024_5140_MOESM1_ESM.xlsx [DATA], column 'age' | — (R's generator) | R: `set.seed(0)`, then `rnorm(77, 68.45082896462407, 4.803819604692828)` | 40–76 | 24 of 29 |
| F2B1 | 12877_2024_5140_MOESM1_ESM.xlsx [Demographic differences], column 'age' | — (R's generator) | R: `set.seed(0)`, then `rnorm(77, 68.45082896462407, 4.803819604692828)` | 40–76 | 24 of 29 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py` and `replay.R`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `PMC11197279-participant-ages.csv` | the DATA columns used here for 92 participants, plus the `age` of "Demographic differences" |
| `transcribe.py` | writes the CSV from the workbook in `sources/` (needs openpyxl) |
| `replay.py` | regenerates the order of the 77 healthy ages with NumPy only; writes `compare.csv`; exits non-zero on a mismatch |
| `replay.R` | the same recipe in base R |
| `compare.csv` | draw, rank, published, generated and diff for every healthy row |
| `checks.py` | ages against Table 2, recomputation of Tables 2-4 entries, the set of ages, the two sheets (numpy, scipy) |
| `extra_checks.py` | the affine fit and the stream-position scan (imports `replay.py`) |
| `screen/` | the original screen's `run_meta.json` and `findings.v2.json`, and a screen of the other numeric columns |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the workbook (not committed) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.R`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python extra_checks.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py && Rscript replay.R
```

**Funding stated** (Funding). "Not applicable."
