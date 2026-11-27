#!/usr/bin/env Rscript
# Step 26 (Amendment P, post hoc, exploratory): does ToxCast activity add anything once INDEPENDENT literature
# attention (PubMed / NCBI Gene counts, not CTD records) is accounted for?  Plan frozen in docs/decision_log.md
# (Amendment P, commit 3acf8d4) before any counts were fetched.
# Run from the project root:  Rscript scripts/26_attention_models.R
# Inputs : data/processed/obs_table_v1.csv, data/processed/pubmed_attention_v1.csv (from 26_pubmed_attention_fetch.py)
# Outputs: results/step26_models.csv, step26_diagnostics.csv, step26_descriptive.csv, step26_auc.csv, step26_repro_check.csv
suppressPackageStartupMessages({library(lme4)})
set.seed(20261127)
obs <- read.csv("data/processed/obs_table_v1.csv", stringsAsFactors = FALSE, colClasses = c(gid = "character"))
att <- read.csv("data/processed/pubmed_attention_v1.csv", stringsAsFactors = FALSE, colClasses = c(gid = "character"))
d <- subset(obs, scope == "primary_related" & N_strict > 0)
d <- merge(d, att[, c("dtxsid", "gid", "chem_n", "gene_n", "pair_n")], by = c("dtxsid", "gid"), all.x = TRUE, sort = FALSE)
stopifnot(!any(is.na(d$chem_n)))
d$chem <- factor(d$dtxsid); d$gene <- factor(d$gid); d$rel <- factor(d$relationship)
d$logN <- log1p(d$N_strict)
d$lit  <- as.numeric(scale(d$log_pubmed)); d$ngen <- as.numeric(scale(log1p(d$n_human_genes)))   # CTD-derived (step 14)
d$chem_z <- as.numeric(scale(log1p(d$chem_n))); d$gene_z <- as.numeric(scale(log1p(d$gene_n))); d$pair_z <- as.numeric(scale(log1p(d$pair_n)))
d$active <- as.integer(d$A_strict > 0)
cat(sprintf("Observations %d, chemicals %d, genes %d, CTD-positive %d\n", nrow(d), nlevels(droplevels(d$chem)), nlevels(droplevels(d$gene)), sum(d$y)))

# ---- helpers (same as step 14) ----
tidy <- function(label, est, se, n_ch, n_ge, n, set) {
  nm <- names(est); isA <- nm %in% c("A_within", "A_chem_mean")
  data.frame(set = set, model = label, term = nm, estimate = as.numeric(est), se = as.numeric(se),
             OR = ifelse(isA, exp(0.10 * est), exp(est)),
             OR_lo = ifelse(isA, exp(0.10 * (est - 1.96 * se)), exp(est - 1.96 * se)),
             OR_hi = ifelse(isA, exp(0.10 * (est + 1.96 * se)), exp(est + 1.96 * se)),
             or_unit = ifelse(isA, "per 0.10 increase in A", "per SD or unit"), n = n, chemicals = n_ch, genes = n_ge, stringsAsFactors = FALSE)
}
cluster_logit <- function(formula, data, cluster) {
  fit <- glm(formula, data = data, family = binomial())
  X <- model.matrix(fit); p <- fitted(fit); W <- p * (1 - p)
  bread <- solve(crossprod(X * W, X)); u <- rowsum(X * (data$y - p), cluster)
  G <- nrow(u); n <- nrow(X); k <- ncol(X)
  V <- (G / (G - 1)) * ((n - 1) / (n - k)) * bread %*% crossprod(u) %*% bread
  list(est = coef(fit), se = sqrt(diag(V)))
}
fit_models <- function(data, specs, set) {
  rows <- list(); dg <- list(); re <- " + (1 | chem) + (1 | gene)"
  for (nm in names(specs)) {
    f <- specs[[nm]]; msgs <- character(0)
    fit <- withCallingHandlers(
      tryCatch(glmer(as.formula(paste(paste(deparse(f, width.cutoff = 500L), collapse = " "), re)), data = data, family = binomial(),
                     control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))),
               error = function(e) { msgs <<- c(msgs, paste("ERROR:", conditionMessage(e))); NULL }),
      warning = function(w) { msgs <<- c(msgs, conditionMessage(w)); invokeRestart("muffleWarning") })
    nch <- nlevels(droplevels(data$chem)); nge <- nlevels(droplevels(data$gene))
    if (!is.null(fit)) {
      s <- summary(fit)$coefficients; vc <- as.data.frame(VarCorr(fit))
      rows[[length(rows) + 1]] <- tidy(paste0(nm, " | mixed"), s[, 1], s[, 2], nch, nge, nrow(data), set)
      dg[[length(dg) + 1]] <- data.frame(set = set, model = nm, kind = "mixed", singular = isSingular(fit), var_chemical = vc$vcov[vc$grp == "chem"],
          var_gene = vc$vcov[vc$grp == "gene"], AIC = AIC(fit), messages = paste(unique(msgs), collapse = " || "), stringsAsFactors = FALSE)
    } else dg[[length(dg) + 1]] <- data.frame(set = set, model = nm, kind = "mixed", singular = NA, var_chemical = NA, var_gene = NA, AIC = NA,
          messages = paste(unique(msgs), collapse = " || "), stringsAsFactors = FALSE)
    cl <- tryCatch(cluster_logit(f, data, data$chem), error = function(e) NULL)
    if (!is.null(cl)) rows[[length(rows) + 1]] <- tidy(paste0(nm, " | clustered logistic"), cl$est, cl$se, nch, nge, nrow(data), set)
  }
  list(models = do.call(rbind, rows), diag = do.call(rbind, dg))
}

specs <- list(
  M0_activity_only      = y ~ A_within + A_chem_mean + logN + rel,
  M1_plus_chem_attn     = y ~ A_within + A_chem_mean + logN + rel + chem_z,
  M2_plus_gene_attn     = y ~ A_within + A_chem_mean + logN + rel + chem_z + gene_z,
  M3_plus_pair_attn     = y ~ A_within + A_chem_mean + logN + rel + chem_z + gene_z + pair_z,
  B_ctd_literature      = y ~ A_within + A_chem_mean + logN + rel + lit   # step 14 Model B, for comparison
)
main <- fit_models(d, specs, "main")

# ---- sensitivity (O3) ----
sens_specs <- specs[c("M0_activity_only", "M1_plus_chem_attn", "M3_plus_pair_attn")]
s1 <- subset(d, chem_n <= 50000)
s1 <- droplevels(s1); S1 <- fit_models(s1, sens_specs, "S1_drop_chem_n_over_50000")
s2 <- droplevels(subset(d, identifier_confirmed %in% c(TRUE, "True", "TRUE", 1)))
S2 <- fit_models(s2, sens_specs, "S2_identifier_confirmed_only")
models <- rbind(main$models, S1$models, S2$models); dg <- rbind(main$diag, S1$diag, S2$diag)
dir.create("results", showWarnings = FALSE)
write.csv(models, "results/step26_models.csv", row.names = FALSE); write.csv(dg, "results/step26_diagnostics.csv", row.names = FALSE)

# ---- reproduction check against step 14 (R version here differs from the original run) ----
s14 <- read.csv("results/step14_models.csv", stringsAsFactors = FALSE)
chk <- list()
for (pair in list(c("A_main | mixed (chemical + gene random intercepts)", "M0_activity_only | mixed"),
                  c("A_main | logistic, chemical-clustered SE", "M0_activity_only | clustered logistic"),
                  c("B_plus_literature | mixed (chemical + gene random intercepts)", "B_ctd_literature | mixed"),
                  c("B_plus_literature | logistic, chemical-clustered SE", "B_ctd_literature | clustered logistic"))) {
  a <- subset(s14, model == pair[1] & term %in% c("A_within", "A_chem_mean")); b <- subset(models, set == "main" & model == pair[2] & term %in% c("A_within", "A_chem_mean"))
  m <- merge(a[, c("term", "OR")], b[, c("term", "OR")], by = "term", suffixes = c("_step14", "_step26"))
  m$step14_model <- pair[1]; m$abs_diff <- abs(m$OR_step14 - m$OR_step26); chk[[length(chk) + 1]] <- m
}
chk <- do.call(rbind, chk); write.csv(chk, "results/step26_repro_check.csv", row.names = FALSE)
cat("\nReproduction check vs step 14 (OR):\n"); print(chk, row.names = FALSE)

# ---- O1 descriptive ----
d$band <- cut(d$pair_n, c(-Inf, 0, 4, Inf), labels = c("0", "1-4", "5+"))
desc <- do.call(rbind, lapply(split(d, d$band), function(g) data.frame(group = paste0("pair_n ", g$band[1]), observations = nrow(g), ctd_same_relationship = sum(g$y),
        rate = round(mean(g$y), 4), active_obs = sum(g$active == 1), stringsAsFactors = FALSE)))
act <- subset(d, active == 1 & y == 0)
gap <- data.frame(group = c("active, no same-relationship CTD record: all", "  pair_n = 0 (literature-silent)", "  pair_n > 0 (co-mentioned, not curated as same relationship)",
                            "  of those: identifier-only CTD record (other relationship)"),
                  observations = c(nrow(act), sum(act$pair_n == 0), sum(act$pair_n > 0), sum(act$pair_n > 0 & act$identifier_only %in% c(TRUE, "True", "TRUE", 1))),
                  ctd_same_relationship = NA, rate = NA, active_obs = NA, stringsAsFactors = FALSE)
rownames(desc) <- NULL; desc <- rbind(desc, gap); write.csv(desc, "results/step26_descriptive.csv", row.names = FALSE)
cat("\nDescriptive:\n"); print(desc, row.names = FALSE)

# ---- O2(c) grouped cross-validated AUC ----
auc <- function(y, p) { r <- rank(p); n1 <- sum(y == 1); n0 <- sum(y == 0); (sum(r[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * n0) }
chems <- levels(droplevels(d$chem)); fold_of <- setNames(sample(rep(1:10, length.out = length(chems))), chems)
d$fold <- fold_of[as.character(d$chem)]
fs <- list(activity_only = y ~ A_within + A_chem_mean + logN + rel,
           attention_only = y ~ chem_z + gene_z + pair_z + logN + rel,
           both = y ~ A_within + A_chem_mean + chem_z + gene_z + pair_z + logN + rel)
pred <- sapply(fs, function(f) { p <- numeric(nrow(d))
  for (k in 1:10) { tr <- d$fold != k; fit <- suppressWarnings(glm(f, data = d[tr, ], family = binomial())); p[!tr] <- suppressWarnings(predict(fit, d[!tr, ], type = "response")) }; p })
a_hat <- apply(pred, 2, function(p) auc(d$y, p))
B <- 1000; idx_by_chem <- split(seq_len(nrow(d)), d$chem); bs <- matrix(NA, B, 4, dimnames = list(NULL, c(names(fs), "gain_both_minus_attention")))
for (b in 1:B) { pick <- sample(names(idx_by_chem), replace = TRUE); ii <- unlist(idx_by_chem[pick], use.names = FALSE)
  if (sum(d$y[ii]) == 0) next
  a <- apply(pred[ii, ], 2, function(p) auc(d$y[ii], p)); bs[b, ] <- c(a, a["both"] - a["attention_only"]) }
ci <- apply(bs, 2, quantile, c(0.025, 0.975), na.rm = TRUE)
auc_out <- data.frame(model = colnames(bs), auc = c(a_hat, a_hat["both"] - a_hat["attention_only"]), lo = ci[1, ], hi = ci[2, ],
                      note = c("", "", "", "difference in AUC"), row.names = NULL)
write.csv(auc_out, "results/step26_auc.csv", row.names = FALSE)
cat("\nGrouped 10-fold CV AUC (chemical-cluster bootstrap 95% CI):\n"); print(transform(auc_out, auc = round(auc, 3), lo = round(lo, 3), hi = round(hi, 3)), row.names = FALSE)
key <- subset(models, set == "main" & term %in% c("A_within", "A_chem_mean", "chem_z", "gene_z", "pair_z", "lit"))
key[, c("OR", "OR_lo", "OR_hi")] <- round(key[, c("OR", "OR_lo", "OR_hi")], 3); options(width = 200)
cat("\nKey odds ratios (main):\n"); print(key[, c("model", "term", "OR", "OR_lo", "OR_hi")], row.names = FALSE)
cat("\nWrote results/step26_*.csv\n")
