# 03a_toxcast_inventory.R  (Part 2, step 2.2; independent of 03_load_toxcast.py, can run any time)
# Lists every file in data/raw/toxcast/, hashes it, compares the hash with
# docs/data_versions.csv, and records sheets / dimensions / headers.
# Read-only on raw data. No activity values are summarised here.
# Run from the project root.

library(readr); library(dplyr); library(readxl); library(tibble)

raw_dir <- "data/raw/toxcast"
stopifnot(dir.exists(raw_dir))

sha256 <- function(path) {
  # tools::sha256sum exists in R >= 4.5; fall back to certutil on Windows
  if ("sha256sum" %in% getNamespaceExports("tools")) {
    unname(tools::sha256sum(path))
  } else {
    out <- system2("certutil", c("-hashfile", shQuote(path), "SHA256"), stdout = TRUE)
    tolower(gsub(" ", "", out[2]))
  }
}

versions <- read_csv("docs/data_versions.csv", col_types = cols(.default = "c"))

files <- list.files(raw_dir, full.names = TRUE)
inv <- tibble(local_filename = basename(files),
              bytes = file.size(files),
              sha256 = vapply(files, sha256, character(1), USE.NAMES = FALSE)) %>%
  left_join(select(versions, local_filename, registered_sha256 = sha256), by = "local_filename") %>%
  mutate(hash_status = case_when(is.na(registered_sha256) ~ "not_registered",
                                 sha256 == registered_sha256 ~ "match",
                                 TRUE ~ "MISMATCH"))

# Registered files that are not present locally
missing <- versions %>%
  filter(grepl("ToxCast", source_name), !local_filename %in% inv$local_filename) %>%
  transmute(local_filename, bytes = NA_real_, registered_sha256 = sha256,
            sha256 = NA_character_, hash_status = "registered_but_missing_locally") %>%
  relocate(registered_sha256, .after = sha256)

inv <- bind_rows(inv, missing)

# Sheet-level structure for spreadsheets (and the big CSV header if present)
struct <- list()
for (f in files) {
  if (grepl("\\.xlsx$", f)) {
    for (s in excel_sheets(f)) {
      d <- read_excel(f, sheet = s, col_types = "text")
      struct[[length(struct) + 1]] <- tibble(local_filename = basename(f), sheet = s,
                                             n_rows = nrow(d), n_cols = ncol(d),
                                             columns = paste(names(d), collapse = "; "))
    }
  } else if (grepl("\\.csv$", f)) {
    hdr <- names(read_csv(f, n_max = 0, show_col_types = FALSE))
    struct[[length(struct) + 1]] <- tibble(local_filename = basename(f), sheet = NA_character_,
                                           n_rows = NA_integer_, n_cols = length(hdr),
                                           columns = paste(hdr, collapse = "; "))
  }
}
struct <- bind_rows(struct)

print(inv, width = Inf)
print(select(struct, -columns))

dir.create("results", showWarnings = FALSE)
write_csv(inv, "results/toxcast_file_inventory.csv")
write_csv(struct, "results/toxcast_file_structure.csv")

if (any(inv$hash_status == "MISMATCH")) stop("Hash mismatch: see results/toxcast_file_inventory.csv")
