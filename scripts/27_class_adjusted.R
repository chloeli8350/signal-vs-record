#!/usr/bin/env Rscript
# Step 27 (Amendment Q, post hoc, exploratory): does the chemical-level activity association survive adjustment
# for FDA use class?  Plan frozen in docs/decision_log.md (Amendment Q, commit e2b7018) before any class-adjusted model was fitted.
# Run from the project root:  Rscript scripts/27_class_adjusted.R
# Inputs : data/processed/obs_table_v1.csv, data/processed/pubmed_attention_v1.csv, results/step27_use_class.csv (python3 scripts/27_use_class.py first)
# Outputs: results/step27_models.csv, results/step27_auc.csv, results/step27_class_counts.csv
suppressPackageStartupMessages(library(lme4))
set.seed(20261127)
obs <- read.csv("data/processed/obs_table_v1.csv", stringsAsFactors = FALSE, colClasses = c(gid = "character"))
att <- read.csv("data/processed/pubmed_attention_v1.csv", stringsAsFactors = FALSE, colClasses = c(gid = "character"))
d <- subset(obs, scope == "primary_related" & N_strict > 0)
d <- merge(d, att[, c("dtxsid", "gid", "chem_n", "gene_n", "pair_n")], by = c("dtxsid", "gid"), all.x = TRUE, sort = FALSE)
d$chem <- factor(d$dtxsid); d$gene <- factor(d$gid); d$rel <- factor(d$relationship); d$logN <- log1p(d$N_strict)
d$chem_z <- as.numeric(scale(log1p(d$chem_n))); d$gene_z <- as.numeric(scale(log1p(d$gene_n))); d$pair_z <- as.numeric(scale(log1p(d$pair_n)))

# ---- use class: coarse 3-level factor from results/step27_use_class.csv (made by scripts/27_use_class.py, step 21D keyword rules) ----
uc <- read.csv("results/step27_use_class.csv", stringsAsFactors = FALSE)
u3 <- setNames(uc$use3, uc$dtxsid)
stopifnot(all(as.character(d$chem) %in% names(u3)))
d$use3 <- factor(u3[as.character(d$chem)], levels = c("flavoring", "other_known", "unknown"))
cc <- data.frame(use3 = names(table(u3)), chemicals = as.integer(table(u3)))
cc$observations <- as.integer(table(d$use3)[cc$use3]); cc$ctd_positive <- as.integer(tapply(d$y, d$use3, sum)[cc$use3])
write.csv(cc, "results/step27_class_counts.csv", row.names = FALSE); print(cc, row.names = FALSE)

# ---- models (same helpers as step 26) ----
tidy <- function(label, est, se, n_ch, n_ge, n) {
  nm <- names(est); isA <- nm %in% c("A_within", "A_chem_mean")
  data.frame(model = label, term = nm, estimate = as.numeric(est), se = as.numeric(se),
             OR = ifelse(isA, exp(0.10 * est), exp(est)), OR_lo = ifelse(isA, exp(0.10 * (est - 1.96 * se)), exp(est - 1.96 * se)),
             OR_hi = ifelse(isA, exp(0.10 * (est + 1.96 * se)), exp(est + 1.96 * se)), n = n, chemicals = n_ch, genes = n_ge, stringsAsFactors = FALSE)
}
cluster_logit <- function(formula, data, cluster) {
  fit <- glm(formula, data = data, family = binomial()); X <- model.matrix(fit); p <- fitted(fit); W <- p * (1 - p)
  bread <- solve(crossprod(X * W, X)); u <- rowsum(X * (data$y - p), cluster); G <- nrow(u); n <- nrow(X); k <- ncol(X)
  V <- (G / (G - 1)) * ((n - 1) / (n - k)) * bread %*% crossprod(u) %*% bread
  list(est = coef(fit), se = sqrt(diag(V)))
}
specs <- list(M0 = y ~ A_within + A_chem_mean + logN + rel,
              M0_class = y ~ A_within + A_chem_mean + logN + rel + use3,
              M3 = y ~ A_within + A_chem_mean + logN + rel + chem_z + gene_z + pair_z,
              M3_class = y ~ A_within + A_chem_mean + logN + rel + chem_z + gene_z + pair_z + use3)
rows <- list(); nch <- nlevels(droplevels(d$chem)); nge <- nlevels(droplevels(d$gene))
for (nm in names(specs)) {
  f <- specs[[nm]]
  fit <- suppressWarnings(tryCatch(glmer(as.formula(paste(paste(deparse(f, width.cutoff = 500L), collapse = " "), "+ (1 | chem) + (1 | gene)")), data = d, family = binomial(),
                 control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))), error = function(e) NULL))
  if (!is.null(fit)) { s <- summary(fit)$coefficients; rows[[length(rows) + 1]] <- tidy(paste0(nm, " | mixed"), s[, 1], s[, 2], nch, nge, nrow(d)) }
  cl <- cluster_logit(f, d, d$chem); rows[[length(rows) + 1]] <- tidy(paste0(nm, " | clustered logistic"), cl$est, cl$se, nch, nge, nrow(d))
}
models <- do.call(rbind, rows); write.csv(models, "results/step27_models.csv", row.names = FALSE)

# ---- grouped cross-validated AUC (same fold assignment as step 26) ----
auc <- function(y, p) { r <- rank(p); n1 <- sum(y == 1); n0 <- sum(y == 0); (sum(r[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * n0) }
chems_l <- levels(droplevels(d$chem)); fold_of <- setNames(sample(rep(1:10, length.out = length(chems_l))), chems_l); d$fold <- fold_of[as.character(d$chem)]
fs <- list(activity_only = y ~ A_within + A_chem_mean + logN + rel, attention_only = y ~ chem_z + gene_z + pair_z + logN + rel,
           both = y ~ A_within + A_chem_mean + chem_z + gene_z + pair_z + logN + rel,
           class_only = y ~ use3 + logN + rel, attention_class = y ~ chem_z + gene_z + pair_z + use3 + logN + rel,
           both_class = y ~ A_within + A_chem_mean + chem_z + gene_z + pair_z + use3 + logN + rel)
pred <- sapply(fs, function(f) { p <- numeric(nrow(d))
  for (k in 1:10) { tr <- d$fold != k; fit <- suppressWarnings(glm(f, data = d[tr, ], family = binomial())); p[!tr] <- suppressWarnings(predict(fit, d[!tr, ], type = "response")) }; p })
a_hat <- apply(pred, 2, function(p) auc(d$y, p))
B <- 1000; idx <- split(seq_len(nrow(d)), d$chem)
bs <- matrix(NA, B, length(fs) + 2, dimnames = list(NULL, c(names(fs), "gain_both_minus_attention", "gain_both_class_minus_attention_class")))
for (b in 1:B) { pick <- sample(names(idx), replace = TRUE); ii <- unlist(idx[pick], use.names = FALSE); if (sum(d$y[ii]) == 0) next
  a <- apply(pred[ii, ], 2, function(p) auc(d$y[ii], p)); bs[b, ] <- c(a, a["both"] - a["attention_only"], a["both_class"] - a["attention_class"]) }
ci <- apply(bs, 2, quantile, c(0.025, 0.975), na.rm = TRUE)
est <- c(a_hat, a_hat["both"] - a_hat["attention_only"], a_hat["both_class"] - a_hat["attention_class"])
out <- data.frame(model = colnames(bs), auc = est, lo = ci[1, ], hi = ci[2, ], row.names = NULL); write.csv(out, "results/step27_auc.csv", row.names = FALSE)
cat("\nAUC (grouped 10-fold CV; chemical-cluster bootstrap 95% CI):\n"); print(transform(out, auc = round(auc, 3), lo = round(lo, 3), hi = round(hi, 3)), row.names = FALSE)
key <- subset(models, term %in% c("A_within", "A_chem_mean", "use3other_known", "use3unknown", "pair_z"))
key[, c("OR", "OR_lo", "OR_hi")] <- round(key[, c("OR", "OR_lo", "OR_hi")], 3); options(width = 200)
cat("\nKey odds ratios:\n"); print(key[, c("model", "term", "OR", "OR_lo", "OR_hi")], row.names = FALSE)
