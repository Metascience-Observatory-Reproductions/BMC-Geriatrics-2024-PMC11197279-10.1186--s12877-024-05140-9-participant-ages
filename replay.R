# Regenerate the order of the 77 healthy-group ages of PMC11197279 in base R:
# the draws of set.seed(0); rnorm(77) hand out the sorted ages by rank. Exits non-zero on any mismatch.

pub <- read.csv("PMC11197279-participant-ages.csv", encoding = "UTF-8", stringsAsFactors = FALSE)
healthy <- pub[pub$Groups == "Healthy", ]
stopifnot(nrow(healthy) == 77)

set.seed(0)
z <- rnorm(77)
gen <- sort(healthy$age)[rank(z, ties.method = "first")]

ok    <- sum(healthy$age == gen)
ok_dd <- sum(healthy$age_in_Demographic_differences_sheet == gen)
cat(sprintf("DATA sheet, column 'age', rows 2-78: %d of 77 cells equal the age the draws' ranks assign\n", ok))
cat(sprintf("Demographic differences sheet, column 'age', rows 2-78: %d of 77 cells equal it\n", ok_dd))
cat(sprintf("\n%d of 154 cells reproduced in R (ages assigned by the rank order of set.seed(0); rnorm(77)).\n", ok + ok_dd))
quit(status = if (ok + ok_dd == 154) 0 else 1)
