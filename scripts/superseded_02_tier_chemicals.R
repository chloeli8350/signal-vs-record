# SUPERSEDED (2026-11-24). Reads data/processed/chemicals_tier1.csv, which was renamed to
# superseded_chemicals_tier1_pre_cleanup.csv, so this script no longer runs. Kept for provenance.
# Tier 1 for all analyses comes from data/processed/chemicals_tiered_all_clean.csv (Tier 1 = 2,720).

library(readr); library(dplyr); library(stringr)
getwd()    # should end in signal-vs-record

tier1 <- read_csv('data/processed/chemicals_tier1.csv', col_types = cols(.default = 'c'))

set.seed(2026)
audit <- tier1 %>% slice_sample(n = 50) %>%
  mutate(dashboard_url = str_c('https://comptox.epa.gov/dashboard/chemical/details/', dtxsid),
         reviewer1 = NA_character_, reviewer2 = NA_character_, note = NA_character_) %>%
  select(dtxsid, cas_all, canonical_name, dsstox_preferred_name, multicomponent,
         dashboard_url, reviewer1, reviewer2, note)

dir.create('results', showWarnings = FALSE)
write_csv(audit, 'results/tier1_audit_sample_50.csv')

install.packages('writexl')
writexl::write_xlsx(audit, 'results/tier1_audit_sample_50.xlsx')

file.exists('results/tier1_audit_sample_50.csv')
shell.exec(normalizePath('results'))    # opens the folder in Windows Explorer