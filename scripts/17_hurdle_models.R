#!/usr/bin/env Rscript
# Step 17, Part 1 (Amendment L): two-part "studied" / "confirmed given studied" models.
# Called by scripts/17_posthoc_extension.py. Input: results/step17_obs_work.csv (written by the python script).
# Outputs: results/step17_hurdle_model.csv, results/step17_hurdle_diagnostics.csv (and feasibility rows).
suppressPackageStartupMessages(library(lme4))
d <- read.csv("results/step17_obs_work.csv", stringsAsFactors = FALSE, colClasses = c(gid = "character"))
d$chem <- factor(d$dtxsid); d$gene <- factor(d$gid); d$rel <- factor(d$relationship)
d$logN <- log1p(d$N_strict)
# Standardization follows Amendment L decision 1: scale on the FULL Primary+Related modelling data, reused for Step 2.
sc <- function(x) { m <- mean(x); s <- sd(x); list(m = m, s = s) }
sl <- sc(d$log_pubmed); sn <- sc(d$logN)
d$lit  <- (d$log_pubmed - sl$m) / sl$s
d$logN <- (d$logN - sn$m) / sn$s       # pure rescaling of step 14's raw logN; odds ratio per 1 SD instead of per unit
f_rhs <- "A_within + A_chem_mean + logN + rel + lit"
re <- " + (1 | chem) + (1 | gene)"

cluster_logit <- function(formula, data, cluster) {
  fit <- glm(formula, data = data, family = binomial())
  X <- model.matrix(fit); p <- fitted(fit); W <- p * (1 - p)
  bread <- solve(crossprod(X * W, X)); u <- rowsum(X * (data$outcome - p), cluster)
  G <- nrow(u); n <- nrow(X); k <- ncol(X)
  V <- (G / (G - 1)) * ((n - 1) / (n - k)) * bread %*% crossprod(u) %*% bread
  list(est = coef(fit), se = sqrt(diag(V)))
}
tidy <- function(label, est, se, dat) {
  nm <- names(est); big <- nm %in% c("A_within", "A_chem_mean"); k <- ifelse(big, 0.10, 1)
  data.frame(model = label, term = nm, estimate = as.numeric(est), se = as.numeric(se),
             OR = exp(k * est), OR_lo = exp(k * (est - 1.96 * se)), OR_hi = exp(k * (est + 1.96 * se)),
             or_unit = ifelse(big, "per 0.10 increase in A", ifelse(nm %in% c("logN", "lit"), "per 1 SD", "per unit")),
             n = nrow(dat), chemicals = nlevels(droplevels(dat$chem)), genes = nlevels(droplevels(dat$gene)),
             outcome_positive = sum(dat$outcome), stringsAsFactors = FALSE)
}
rows <- list(); diag <- list(); feas <- list()
fit_one <- function(step, dat) {
  nm <- paste0(step)
  inf_chem <- sum(tapply(dat$outcome, droplevels(dat$chem), function(v) length(unique(v)) == 2))
  inf_gene <- sum(tapply(dat$outcome, droplevels(dat$gene), function(v) length(unique(v)) == 2))
  feas[[length(feas) + 1]] <<- data.frame(model = nm, observations = nrow(dat), positives = sum(dat$outcome),
    chemicals = nlevels(droplevels(dat$chem)), genes = nlevels(droplevels(dat$gene)),
    informative_chemicals = inf_chem, informative_genes = inf_gene, stringsAsFactors = FALSE)
  f <- as.formula(paste("outcome ~", f_rhs)); msgs <- character(0)
  fit <- withCallingHandlers(
    tryCatch(glmer(as.formula(paste("outcome ~", f_rhs, re)), data = dat, family = binomial(),
                   control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))),
             error = function(e) { msgs <<- c(msgs, paste("ERROR:", conditionMessage(e))); NULL }),
    warning = function(w) { msgs <<- c(msgs, conditionMessage(w)); invokeRestart("muffleWarning") })
  if (!is.null(fit)) {
    s <- summary(fit)$coefficients; vc <- as.data.frame(VarCorr(fit))
    rows[[length(rows) + 1]] <<- tidy(paste0(nm, " | mixed (chemical + gene random intercepts)"), s[, 1], s[, 2], dat)
    diag[[length(diag) + 1]] <<- data.frame(model = nm, kind = "mixed", singular = isSingular(fit),
      var_chemical = vc$vcov[vc$grp == "chem"], var_gene = vc$vcov[vc$grp == "gene"],
      max_abs_coef = max(abs(s[, 1])), max_se = max(s[, 2]), messages = paste(unique(msgs), collapse = " || "), stringsAsFactors = FALSE)
  } else {
    diag[[length(diag) + 1]] <<- data.frame(model = nm, kind = "mixed", singular = NA, var_chemical = NA, var_gene = NA,
      max_abs_coef = NA, max_se = NA, messages = paste(unique(msgs), collapse = " || "), stringsAsFactors = FALSE)
  }
  cl <- tryCatch(cluster_logit(f, dat, dat$chem), error = function(e) NULL)
  if (!is.null(cl)) {
    rows[[length(rows) + 1]] <<- tidy(paste0(nm, " | logistic, chemical-clustered SE"), cl$est, cl$se, dat)
    diag[[length(diag) + 1]] <<- data.frame(model = nm, kind = "clustered logistic", singular = NA, var_chemical = NA, var_gene = NA,
      max_abs_coef = max(abs(cl$est)), max_se = max(cl$se), messages = "", stringsAsFactors = FALSE)
  }
}
d1 <- d; d1$outcome <- d1$y_studied
fit_one("Step1_studied", d1)
d2 <- droplevels(subset(d, y_studied == 1)); d2$outcome <- d2$y_confirmed
fit_one("Step2_confirmed_given_studied", d2)
out <- do.call(rbind, rows); dg <- do.call(rbind, diag); fs <- do.call(rbind, feas)
write.csv(out, "results/step17_hurdle_model.csv", row.names = FALSE)
write.csv(dg, "results/step17_hurdle_diagnostics.csv", row.names = FALSE)
write.csv(fs, "results/step17_hurdle_feasibility.csv", row.names = FALSE)
print(fs, row.names = FALSE); print(dg, row.names = FALSE)
