#!/usr/bin/env Rscript
# Methodology 8.5: model specification sensitivity. Alternatives are reported side by side; none is selected on its result.
# Run from project root: Rscript scripts/19_model_spec_sensitivity.R
# Output: results/step19_model_spec.csv
suppressPackageStartupMessages({library(lme4); library(survival); library(sandwich)})
obs <- read.csv("data/processed/obs_table_v1.csv", stringsAsFactors = FALSE, colClasses = c(gid = "character"))
d <- subset(obs, scope == "primary_related" & N_strict > 0)
d$chem <- factor(d$dtxsid); d$gene <- factor(d$gid); d$rel <- factor(d$relationship); d$logN <- log1p(d$N_strict)
res <- list()
add <- function(spec, term, est, se, note) res[[length(res)+1]] <<- data.frame(spec = spec, term = term, estimate = est, se = se,
  OR_per_0.10 = exp(0.1*est), lo = exp(0.1*(est-1.96*se)), hi = exp(0.1*(est+1.96*se)), note = note, stringsAsFactors = FALSE)
# 1. Primary-form cross-classified mixed model (as step 14 Model A)
m <- glmer(y ~ A_within + A_chem_mean + logN + rel + (1|chem) + (1|gene), data = d, family = binomial(),
           control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5)))
s <- summary(m)$coefficients
add("crossed mixed (chemical + gene intercepts)", "A_within", s["A_within",1], s["A_within",2], "within-chemical effect")
add("crossed mixed (chemical + gene intercepts)", "A_chem_mean", s["A_chem_mean",1], s["A_chem_mean",2], "between-chemical effect")
# 2. Conditional logistic stratified by chemical (absorbs all chemical-level confounding incl. literature volume);
#    gene-aware inference via gene-clustered robust SE. Only chemicals with both outcomes contribute.
cl <- clogit(y ~ A_within + logN + rel + strata(chem) + cluster(gene), data = d, method = "efron")
cs <- summary(cl)$coefficients
add("conditional logistic by chemical, gene-clustered SE", "A_within", cs["A_within","coef"], cs["A_within","robust se"],
    paste0("informative chemicals ", length(unique(d$chem[ave(d$y, d$chem, FUN = function(v) length(unique(v))) == 2]))))
# 3. Plain logistic, two-way (chemical, gene) cluster-robust SE (Cameron-Gelbach-Miller)
g <- glm(y ~ A_within + A_chem_mean + logN + rel, data = d, family = binomial())
V <- vcovCL(g, cluster = ~chem) + vcovCL(g, cluster = ~gene) - vcovHC(g, type = "HC1")
se <- sqrt(diag(V)); b <- coef(g)
if (all(is.finite(se))) {
  add("logistic, two-way cluster SE (chemical, gene)", "A_within", b["A_within"], se["A_within"], "within-chemical effect")
  add("logistic, two-way cluster SE (chemical, gene)", "A_chem_mean", b["A_chem_mean"], se["A_chem_mean"], "between-chemical effect")
}
out <- do.call(rbind, res); out[, c("estimate","se","OR_per_0.10","lo","hi")] <- round(out[, c("estimate","se","OR_per_0.10","lo","hi")], 3)
write.csv(out, "results/step19_model_spec.csv", row.names = FALSE); options(width = 220); print(out, row.names = FALSE)
