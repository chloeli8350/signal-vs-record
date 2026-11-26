#!/usr/bin/env Rscript
# Step 14: exploratory secondary analysis at the Primary+Related level (Amendments H, I, K).
# Run from the project root:  Rscript scripts/14_exploratory_model.R
# Input : data/processed/obs_table_v1.csv      Output: results/step14_models.csv, results/step14_diagnostics.csv
# The strict (Primary) level is NOT modelled: Amendment I found it not estimable (6 CTD-positive observations, 3 informative chemicals).
suppressPackageStartupMessages(library(lme4))

obs <- read.csv("data/processed/obs_table_v1.csv", stringsAsFactors = FALSE, colClasses = c(gid = "character"))
d <- subset(obs, scope == "primary_related" & N_strict > 0)
d$chem <- factor(d$dtxsid); d$gene <- factor(d$gid); d$rel <- factor(d$relationship)
d$logN <- log1p(d$N_strict)
d$lit  <- as.numeric(scale(d$log_pubmed))              # log(1 + unique PubMed IDs per chemical), standardized
d$ngen <- as.numeric(scale(log1p(d$n_human_genes)))     # log(1 + curated human genes per chemical), standardized
d$active <- as.integer(d$A_strict > 0)
cat(sprintf("Observations %d, chemicals %d, genes %d, CTD-positive %d\n", nrow(d), nlevels(droplevels(d$chem)), nlevels(droplevels(d$gene)), sum(d$y)))

specs <- list(
  A_main            = y ~ A_within + A_chem_mean + logN + rel,
  B_plus_literature = y ~ A_within + A_chem_mean + logN + rel + lit,
  C_plus_lit_genes  = y ~ A_within + A_chem_mean + logN + rel + lit + ngen,
  D_binary_active   = y ~ active + logN + rel + lit
)
re <- " + (1 | chem) + (1 | gene)"
rows <- list(); diag <- list()
tidy <- function(model, label, est, se, n_ch, n_ge, n) {
  nm <- names(est)
  data.frame(model = label, term = nm, estimate = as.numeric(est), se = as.numeric(se),
             OR = ifelse(nm %in% c("A_within", "A_chem_mean"), exp(0.10 * est), exp(est)),
             OR_lo = ifelse(nm %in% c("A_within", "A_chem_mean"), exp(0.10 * (est - 1.96 * se)), exp(est - 1.96 * se)),
             OR_hi = ifelse(nm %in% c("A_within", "A_chem_mean"), exp(0.10 * (est + 1.96 * se)), exp(est + 1.96 * se)),
             or_unit = ifelse(nm %in% c("A_within", "A_chem_mean"), "per 0.10 increase in A", "per unit"),
             n = n, chemicals = n_ch, genes = n_ge, stringsAsFactors = FALSE)
}
cluster_logit <- function(formula, data, cluster) {      # chemical-clustered logistic (companion / fallback)
  fit <- glm(formula, data = data, family = binomial())
  X <- model.matrix(fit); p <- fitted(fit); W <- p * (1 - p)
  bread <- solve(crossprod(X * W, X)); u <- rowsum(X * (data$y - p), cluster)
  G <- nrow(u); n <- nrow(X); k <- ncol(X)
  V <- (G / (G - 1)) * ((n - 1) / (n - k)) * bread %*% crossprod(u) %*% bread
  list(fit = fit, est = coef(fit), se = sqrt(diag(V)))
}

for (nm in names(specs)) {
  f <- specs[[nm]]
  # cross-classified mixed model
  msgs <- character(0)
  fit <- withCallingHandlers(
    tryCatch(glmer(as.formula(paste(deparse(f), re)), data = d, family = binomial(),
                   control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))),
             error = function(e) { msgs <<- c(msgs, paste("ERROR:", conditionMessage(e))); NULL }),
    warning = function(w) { msgs <<- c(msgs, conditionMessage(w)); invokeRestart("muffleWarning") })
  if (!is.null(fit)) {
    s <- summary(fit)$coefficients
    rows[[length(rows) + 1]] <- tidy(fit, paste0(nm, " | mixed (chemical + gene random intercepts)"), s[, 1], s[, 2],
                                    nlevels(droplevels(d$chem)), nlevels(droplevels(d$gene)), nrow(d))
    vc <- as.data.frame(VarCorr(fit))
    diag[[length(diag) + 1]] <- data.frame(model = nm, kind = "mixed", singular = isSingular(fit),
        var_chemical = vc$vcov[vc$grp == "chem"], var_gene = vc$vcov[vc$grp == "gene"],
        max_abs_coef = max(abs(s[, 1])), max_se = max(s[, 2]), messages = paste(unique(msgs), collapse = " || "), stringsAsFactors = FALSE)
  } else {
    diag[[length(diag) + 1]] <- data.frame(model = nm, kind = "mixed", singular = NA, var_chemical = NA, var_gene = NA,
        max_abs_coef = NA, max_se = NA, messages = paste(unique(msgs), collapse = " || "), stringsAsFactors = FALSE)
  }
  # chemical-clustered logistic (always reported; the fallback if the mixed model fails)
  cl <- tryCatch(cluster_logit(f, d, d$chem), error = function(e) NULL)
  if (!is.null(cl)) {
    rows[[length(rows) + 1]] <- tidy(NULL, paste0(nm, " | logistic, chemical-clustered SE"), cl$est, cl$se,
                                    nlevels(droplevels(d$chem)), nlevels(droplevels(d$gene)), nrow(d))
    diag[[length(diag) + 1]] <- data.frame(model = nm, kind = "clustered logistic", singular = NA, var_chemical = NA, var_gene = NA,
        max_abs_coef = max(abs(cl$est)), max_se = max(cl$se), messages = "", stringsAsFactors = FALSE)
  }
}
out <- do.call(rbind, rows); dg <- do.call(rbind, diag)
dir.create("results", showWarnings = FALSE)
write.csv(out, "results/step14_models.csv", row.names = FALSE); write.csv(dg, "results/step14_diagnostics.csv", row.names = FALSE)
key <- subset(out, term %in% c("A_within", "A_chem_mean", "active", "lit", "ngen"))
key[, c("estimate", "se", "OR", "OR_lo", "OR_hi")] <- round(key[, c("estimate", "se", "OR", "OR_lo", "OR_hi")], 3)
options(width = 220); print(key[, c("model", "term", "OR", "OR_lo", "OR_hi", "or_unit")], row.names = FALSE)
cat("\nDiagnostics\n"); print(dg, row.names = FALSE)
cat("\nWrote results/step14_models.csv and results/step14_diagnostics.csv\n")
