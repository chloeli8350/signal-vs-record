all_files <- list.files("~/Documents/NCISC", full.names = TRUE)
length(all_files)
basename(all_files)
library(tidyverse)
library(readxl)


library(tidyverse)
pick <- function(pattern) {
  hit <- all_files[grepl(pattern, basename(all_files), ignore.case = TRUE)]
  if (length(hit) != 1) {
    stop("Pattern '", pattern, "' matched ", length(hit), " files: ",
         paste(basename(hit), collapse = " | "))
  }
  hit
}

dict_skeleton <- function(df, label, sheet = NA_character_, note = "") {
  tibble(
    file = label,
    sheet = sheet,
    column = names(df),
    type = map_chr(df, ~ class(.x)[1]),
    example = map_chr(df, ~ as.character(first(na.omit(.x)))),
    n_unique_in_sample = map_int(df, n_distinct),
    meaning = "",
    note = note
  )
}

read_ctd <- function(f, n_max = Inf) {
  top <- read_lines(f, n_max = 100)
  fields_line <- which(grepl("^# Fields", top))[1]
  header <- strsplit(sub("^# ", "", top[fields_line + 1]), "\t")[[1]]
  n_comment <- which(!startsWith(top, "#"))[1] - 1
  read_tsv(f, skip = n_comment, col_names = header,
           n_max = n_max, show_col_types = FALSE)
}

dd_list <- list()

exists("pick"); exists("dict_skeleton"); exists("read_ctd"); exists("dd_list")


read_ctd <- function(f, n_max = Inf) {
  top <- read_lines(f, n_max = 100)
  fields_line <- which(grepl("^# Fields", top))[1]
  header <- strsplit(sub("^# ", "", top[fields_line + 1]), "\t")[[1]]
  n_comment <- which(!startsWith(top, "#"))[1] - 1
  read_tsv(f, skip = n_comment, col_names = header, n_max = n_max, show_col_types = FALSE)
}
exists("read_ctd")

files <- all_files
f <- pick("^Chemical List")

pick <- function(pattern) {
  hit <- all_files[grepl(pattern, basename(all_files), ignore.case = TRUE)]
  if (length(hit) != 1) {
    stop("Pattern '", pattern, "' matched ", length(hit), " files: ", paste(basename(hit), collapse = " | "))
  }
  hit
}
pick("^Chemical List")

f <- pick("^Chemical List")
chem_list <- read_csv(f, guess_max = 10000, show_col_types = FALSE)
exists("chem_list")
glimpse(chem_list)

dd_list$chem_list <- dict_skeleton(chem_list, "Chemical List (FDA)")
head(chem_list$DTXSID, 3)
chem_list$dtxsid_clean <- sub(".*/", "", chem_list$DTXSID)
head(chem_list$dtxsid_clean, 5)


chem_list$dtxsid_clean <- sub(".*/", "", chem_list$DTXSID)
head(chem_list$dtxsid_clean, 5)
table(grepl("^DTXSID[0-9]+$", chem_list$dtxsid_clean))
sum(is.na(chem_list$dtxsid_clean))
sum(is.na(chem_list$CASRN))
sum(duplicated(chem_list$dtxsid_clean))
sum(duplicated(chem_list$CASRN))
head(unique(chem_list$`# ToxCast Active`), 15)

for (nm in c("FoodSubstances", "SCOGS", "ColorAdditives")) { cat("\n=====", nm, "=====\n"); print(substr(read_lines(pick(nm), n_max = 8), 1, 150)) }
for (nm in c("FoodSubstances", "SCOGS", "ColorAdditives")) { x <- read_csv(pick(nm), skip = 4, guess_max = 10000, show_col_types = FALSE); fda[[nm]] <- x; cat("\n=====", nm, ":", nrow(x), "rows,", ncol(x), "columns =====\n"); print(names(x)); dd_list[[nm]] <- dict_skeleton(x, nm, note = "first 4 lines are download note and blank lines; read with skip = 4") }
for (nm in c("FoodSubstances", "SCOGS", "ColorAdditives")) cat(nm, ": ", sum(fda[[nm]]$cas_clean %in% chem_list$CASRN), "of", nrow(fda[[nm]]), "match chem_list CASRN\n")


fda$FoodSubstances$cas_clean <- trimws(fda$FoodSubstances[["CAS Reg No (or other ID)"]])
fda$ColorAdditives$cas_clean <- trimws(fda$ColorAdditives[["CAS Reg No or other ID code"]])
head(fda$FoodSubstances$cas_clean, 3)
head(fda$SCOGS$cas_clean, 3)

fda$SCOGS$cas_clean <- trimws(fda$SCOGS[["CAS Reg. No. or other ID CODE"]])
head(fda$SCOGS$cas_clean, 3)
for (nm in c("FoodSubstances", "SCOGS", "ColorAdditives")) cat(nm, ":", sum(fda[[nm]]$cas_clean %in% chem_list$CASRN), "of", nrow(fda[[nm]]), "match chem_list CASRN\n")

unm <- fda$FoodSubstances[!(fda$FoodSubstances$cas_clean %in% chem_list$CASRN), ]
head(unm$cas_clean, 15)
sum(!grepl("^[0-9]+-[0-9]{2}-[0-9]$", unm$cas_clean))


f <- pick("^mc5-6")
substr(read_lines(f, n_max = 2), 1, 300)
mc5 <- read_csv(f, n_max = 5000, show_col_types = FALSE)
names(mc5)
dd_list$mc5 <- dict_skeleton(mc5, "mc5-6 hit calls", note = "first 5000 rows only")


for (pat in c("^analytical_qc", "^assay_annotations", "^assay_target_mappings", "^cytotox")) { f <- pick(pat); cat("\n=====", basename(f), "=====\n"); print(excel_sheets(f)) }
xl <- list(); for (pat in c("^analytical_qc", "^assay_annotations", "^assay_target_mappings", "^cytotox")) { f <- pick(pat); for (s in excel_sheets(f)) { x <- read_excel(f, sheet = s, n_max = 2000); key <- paste(sub("_invitrodb.*", "", basename(f)), s, sep = "|"); xl[[key]] <- x; dd_list[[key]] <- dict_skeleton(x, basename(f), sheet = s, note = "first 2000 rows"); cat("\n=====", key, ":", ncol(x), "columns =====\n"); print(names(x)) } }

tm <- read_excel(pick("^assay_target_mappings"), sheet = 1)
nrow(tm)
as.data.frame(head(tm, 5))
table(tm$target_type)
table(tm$ncbi_taxon_id)
head(unique(tm$target_id), 10)

table(tm$target_type, useNA = "ifany")
genes <- tm[tm$target_type %in% "entrez_gene_id", ]
nrow(genes)
length(unique(genes$aeid))
length(unique(genes$target_id))

exists("read_ctd")
ctd <- read_ctd(pick("^CTD_chem_gene_ixns\\.tsv\\.gz$"), n_max = 20000)
names(ctd)
as.data.frame(head(ctd, 3))
table(ctd$Organism)[1:5]


mean(is.na(ctd$CasRN))
ctd_chem <- read_ctd(pick("^CTD_chemicals\\.tsv\\.gz$"), n_max = 20000)
names(ctd_chem)
as.data.frame(head(ctd_chem, 3))


dd_list$ctd <- dict_skeleton(ctd, "CTD_chem_gene_ixns", note = "first 20000 rows (alphabetical, not representative)")
dd_list$ctd_chem <- dict_skeleton(ctd_chem, "CTD_chemicals", note = "first 20000 rows")
genes_human <- genes[genes$ncbi_taxon_id %in% 9606, ]
c(nrow(genes_human), length(unique(genes_human$aeid)), length(unique(genes_human$target_id)))


dir.create("docs", showWarnings = FALSE)
write.csv(do.call(rbind, dd_list), "docs/data_dictionary.csv", row.names = FALSE)

names(dd_list)

top <- read_lines(pick("^CTD_chemicals\\.tsv\\.gz$"), n_max = 100)
n_comment <- which(!startsWith(top, "#"))[1] - 1
n_comment
ctd_chem_full <- read_tsv(pick("^CTD_chemicals\\.tsv\\.gz$"), skip = n_comment, col_names = names(ctd_chem), col_select = c(ChemicalName, ChemicalID, CasRN, DTXSID), col_types = cols(.default = "c"), show_col_types = FALSE)
exists("ctd_chem_full")
nrow(ctd_chem_full)
head(na.omit(ctd_chem_full$DTXSID), 3)
mean(!is.na(ctd_chem_full$DTXSID))
sum(chem_list$dtxsid_clean %in% ctd_chem_full$DTXSID)
sum(chem_list$CASRN %in% ctd_chem_full$CasRN)


ctd_hit <- chem_list$dtxsid_clean %in% ctd_chem_full$DTXSID | chem_list$CASRN %in% ctd_chem_full$CasRN
sum(ctd_hit)
sum(!is.na(chem_list$`Total Assays`))
sum(ctd_hit & !is.na(chem_list$`Total Assays`))
write.csv(do.call(rbind, dd_list), "docs/data_dictionary.csv", row.names = FALSE)

f_plain <- pick("^CTD_chemicals\\.tsv$")
f_gz <- pick("^CTD_chemicals\\.tsv\\.gz$")
a <- read_lines(f_plain)

getwd()
file.exists("docs/data_dictionary.csv")
list.files("docs")

f_plain <- pick("^CTD_chemicals\\.tsv$")
f_plain
f_gz <- pick("^CTD_chemicals\\.tsv\\.gz$")

a <- read_lines(f_plain)
b <- read_lines(f_gz)
c(length(a), length(b))
identical(a, b)


fs <- read_csv(pick("^FoodSubstances"), skip = 4, guess_max = 10000, show_col_types = FALSE)
fs$cas_clean <- trimws(fs[["CAS Reg No (or other ID)"]])
chem_list <- read_csv(pick("^Chemical List"), guess_max = 10000, show_col_types = FALSE)
chem_list$dtxsid_clean <- sub(".*/", "", chem_list$DTXSID)
exists("ctd_chem_full")
n_records <- nrow(fs)
n_unique_ids <- length(unique(na.omit(fs$cas_clean)))
is_real_cas <- grepl("^[0-9]{2,7}-[0-9]{2}-[0-9]$", fs$cas_clean) & !grepl("^977", fs$cas_clean)
cas_u <- unique(fs$cas_clean[is_real_cas])
n_real_cas <- length(cas_u)
c(records = n_records, unique_ids = n_unique_ids, rows_with_real_cas = sum(is_real_cas), unique_real_cas = n_real_cas)

dtx_map <- chem_list[chem_list$CASRN %in% cas_u, c("CASRN", "dtxsid_clean")]
n_dtxsid <- length(unique(dtx_map$dtxsid_clean))
c(cas_with_dtxsid = nrow(dtx_map), unique_dtxsid = n_dtxsid)

mc5_ids <- read_csv_chunked(pick("^mc5-6"), DataFrameCallback$new(function(x, pos) data.frame(id = unique(x$dsstox_substance_id))), chunk_size = 500000, col_types = cols_only(dsstox_substance_id = col_character()))
mc5_u <- unique(na.omit(mc5_ids$id))
n_in_toxcast <- sum(unique(dtx_map$dtxsid_clean) %in% mc5_u)
c(toxcast_unique_dtxsid_total = length(mc5_u), fda_dtxsid_in_toxcast = n_in_toxcast)

n_in_ctd <- sum(cas_u %in% ctd_chem_full$CasRN)
n_in_ctd


n_dsstox_cas <- sum(cas_u %in% chem_list$CASRN)
n_dsstox_cas

both <- sum(dtx_map$dtxsid_clean %in% mc5_u & dtx_map$CASRN %in% ctd_chem_full$CasRN)
both

dir.create("results", showWarnings = FALSE)
funnel <- data.frame(step = c("1a", "1b", "1c", "1d", "2", "3", "4", "5", "extra"), description = c("FDA FoodSubstances records", "Unique non-missing CAS/other-ID values", "Rows with a real CAS number (excluding 977 placeholders)", "Unique real CAS numbers (starting population)", "Real CAS with a DTXSID (EPA FDAFOODSUBS list)", "Of those, DTXSID present in mc5-6", "Real CAS exact-match to a CTD chemical", "Real CAS exact-match to DSSTox (provisional: same source as step 2)", "Both: DTXSID in mc5-6 AND CAS in CTD (extra)"), count = c(n_records, n_unique_ids, sum(is_real_cas), n_real_cas, n_dtxsid, n_in_toxcast, n_in_ctd, n_dsstox_cas, both), stringsAsFactors = FALSE)
write.csv(funnel, "results/funnel_day1.csv", row.names = FALSE)
funnel

getwd()
dir.create("paper", showWarnings = FALSE)
getwd()
dir.exists("paper")

file.create("paper/manuscript.md", "paper/references.bib")
list.files("paper")
file.edit("paper/manuscript.md")
file.exists("paper/manuscript.md")
file.edit("paper/references.bib")
list.files("paper")
file.info("paper/references.bib")$size
read_lines(pick("^CTD_chem_gene_ixns"), n_max = 6)
read_lines(pick("^CTD_chem_gene_ixns"), n_max = 15)
grep(
  "Report Created|Generated|Created",
  read_lines(pick("^CTD_chem_gene_ixns"), n_max = 100),
  value = TRUE,
  ignore.case = TRUE
)

grep(
  "Report Created|Generated|Created",
  read_lines("~/Documents/NCISC/CTD_chemicals.tsv.gz", n_max = 100),
  value = TRUE,
  ignore.case = TRUE
)

file.exists("paper/manuscript.md")


getwd()
lines <- readLines("paper/manuscript.md", warn = FALSE)
manuscript_lines <- readLines(
  "paper/manuscript.md",
  warn = FALSE
)

manuscript_lines <- readLines("paper/manuscript.md", warn = FALSE)
grep("Food_Additive_Tox_Project|docs/file_checksums_sha256|data/toxcast_reference|file_checksums_sha256|DSSTox_CCD_dump", manuscript_lines, value = TRUE)

file.exists(path.expand(c("~/Documents/NCISC/FoodSubstances.csv","~/Documents/NCISC/GRASNotices.csv","~/Documents/NCISC/SCOGS.csv","~/Documents/NCISC/ColorAdditives.csv","~/Documents/NCISC/CTD_chemicals.tsv.gz","~/Documents/NCISC/CTD_chem_gene_ixns.tsv.gz","~/Documents/NCISC/mc5-6_winning_model_fits-flags_invitrodbv4_3_AUG2024.csv","~/Documents/NCISC/file_checksums_sha256.txt","~/Downloads/DSSTox_CCD_dump_12092025")))

grep("FoodSubstances|GRAS|SCOGS|Color Additives|FDAFOODSUBS|November|2026-11-21", manuscript_lines, value = TRUE, ignore.case = TRUE)

grep("FDA|Food|chemical|substance", manuscript_lines, value = TRUE, ignore.case = TRUE)
file.info("paper/manuscript.md")$size
head(readLines("paper/manuscript.md", warn = FALSE), 15)

file.info("paper/manuscript.md")$size
head(readLines("paper/manuscript.md", warn = FALSE), 5)
grep("FoodSubstances|GRAS|SCOGS|Color Additives|FDAFOODSUBS|November|2026-11-21", manuscript_lines <- readLines("paper/manuscript.md", warn = FALSE), value = TRUE, ignore.case = TRUE)


cat(readLines("paper/references.bib", warn = FALSE), sep = "\n")

grep("\\[Your name\\]|\\[Your school\\]|\\[Describe|\\[Report|\\[Specify|\\[Interpret|\\[Discuss|\\[References", readLines("paper/manuscript.md"), value = TRUE)

file.edit("paper/references.bib")
file.edit("paper/references.bib")
readLines("paper/references.bib")

x <- readLines("paper/manuscript.md", warn = FALSE)
readLines("paper/manuscript.md", warn = FALSE)

mc5_aeid <- read_csv_chunked(pick("^mc5-6"), DataFrameCallback$new(function(x, pos) data.frame(aeid = unique(x$aeid))), chunk_size = 500000, col_types = cols_only(aeid = col_integer()))
mc5_aeid_u <- unique(na.omit(mc5_aeid$aeid))
ann_aeid <- unique(read_excel(pick("^assay_annotations"), sheet = "assay_component_endpoint")$aeid)
tm_aeid <- unique(read_excel(pick("^assay_target_mappings"), sheet = 1)$aeid)
c(mc5 = length(mc5_aeid_u), annotations = length(ann_aeid), mc5_in_annotations = sum(mc5_aeid_u %in% ann_aeid), mc5_in_target_map = sum(mc5_aeid_u %in% tm_aeid))

mc5_pairs <- read_csv_chunked(pick("^mc5-6"), DataFrameCallback$new(function(x, pos) unique(data.frame(aeid = x$aeid, aenm = x$aenm))), chunk_size = 500000, col_types = cols_only(aeid = col_integer(), aenm = col_character()))
mc5_pairs <- unique(mc5_pairs)
ann <- read_excel(pick("^assay_annotations"), sheet = "assay_component_endpoint")[, c("aeid", "assay_component_endpoint_name")]
m <- merge(mc5_pairs, ann, by = "aeid")
c(pairs = nrow(m), name_matches = sum(m$aenm == m$assay_component_endpoint_name, na.rm = TRUE))
write.csv(data.frame(check = c("mc5 endpoints", "annotation endpoints", "mc5 in annotations", "mc5 in target map"), n = c(1583, 1647, 1583, 1583)), "results/toxcast_version_check.csv", row.names = FALSE)


length(tm_aeid)

grep("/Users/cl/", readLines("paper/manuscript.md"), value = TRUE)


c(fs = exists("fs"), chem_list = exists("chem_list"), mc5_u = exists("mc5_u"), ctd_chem_full = exists("ctd_chem_full"))
blank <- is.na(fs$cas_clean) | fs$cas_clean == ""
ph <- !blank & grepl("^977", fs$cas_clean)
fmt <- grepl("^[0-9]{2,7}-[0-9]{2}-[0-9]$", fs$cas_clean)
fs$status <- ifelse(blank, "blank_id", ifelse(ph, "fda_placeholder_977", ifelse(!fmt, "not_cas_format", ifelse(!cas_valid(fs$cas_clean), "fails_check_digit", "valid_cas"))))

cas_valid <- function(x) {
  vapply(as.character(x), function(z) {
    if (is.na(z) || !grepl("^[0-9]{2,7}-[0-9]{2}-[0-9]$", z)) return(FALSE)
    d <- as.integer(strsplit(gsub("-", "", z), "")[[1]])
    sum(rev(d[-length(d)]) * seq_along(d[-length(d)])) %% 10 == d[length(d)]
  }, logical(1))
}
fmt <- grepl("^[0-9]{2,7}-[0-9]{2}-[0-9]$", fs$cas_clean)
fs$status <- ifelse(blank, "blank_id", ifelse(ph, "fda_placeholder_977", ifelse(!fmt, "not_cas_format", ifelse(!cas_valid(fs$cas_clean), "fails_check_digit", "valid_cas"))))
table(fs$status)
sum(fs$status == "fails_check_digit" & fs$cas_clean %in% chem_list$CASRN)


pop <- fs[fs$status == "valid_cas" & !duplicated(fs$cas_clean), ]
pop <- data.frame(cas = pop$cas_clean, substance = pop$Substance, technical_effect = pop[["Used for (Technical Effect)"]], stringsAsFactors = FALSE)
pop$dtxsid <- chem_list$dtxsid_clean[match(pop$cas, chem_list$CASRN)]
pop$in_toxcast <- pop$dtxsid %in% mc5_u
pop$in_ctd_catalog <- pop$cas %in% ctd_chem_full$CasRN | pop$dtxsid %in% ctd_chem_full$DTXSID
c(universe = nrow(pop), with_dtxsid = sum(!is.na(pop$dtxsid)), in_toxcast = sum(pop$in_toxcast), in_ctd_catalog = sum(pop$in_ctd_catalog), both = sum(pop$in_toxcast & pop$in_ctd_catalog), dup_dtxsid = sum(duplicated(na.omit(pop$dtxsid))))

write.csv(as.data.frame(table(fs$status)), "results/exclusion_log.csv", row.names = FALSE)
write.csv(pop, "results/superseded_study_population_v0.csv", row.names = FALSE)

library(readr)
qc_data <- read_csv("~/Documents/NCISC/Chemical List FDAFOODSUBS-2026-11-21.csv", show_col_types = FALSE)
class(qc_data)
names(qc_data)
sort(unique(qc_data$`QC Level`))

table(qc_data$`QC Level`, useNA = "ifany")
qc_data %>%
  count(`QC Level`, sort = TRUE)

ds_files <- list.files("~/Downloads/DSSTox_CCD_dump_12092025", pattern = "[.]csv$", full.names = TRUE)
ds_sample <- readr::read_csv(ds_files[1], col_types = readr::cols(.default = "c"), show_col_types = FALSE)
head(ds_sample$IDENTIFIER, 10)
names(ds_sample)
head(ds_sample, 3)


fda <- readr::read_csv("~/Documents/NCISC/FoodSubstances.csv", skip = 4, show_col_types = FALSE)
names(fda)
head(fda, 2)


ds_sample %>%
  filter(!is.na(CASRN), CASRN != "") %>%
  count(CASRN) %>%
  filter(n > 1)
nrow(ds_sample)
sum(is.na(ds_sample$CASRN) | ds_sample$CASRN == "")

ds_files <- list.files("~/Downloads/DSSTox_CCD_dump_12092025", pattern = "[.]csv$", full.names = TRUE)
length(ds_files)
dsstox <- dplyr::bind_rows(lapply(ds_files, function(x) readr::read_csv(x, col_types = readr::cols(.default = "c"), show_col_types = FALSE)))
nrow(dsstox)


fda$cas_raw <- fda$`CAS Reg No (or other ID)`
fda$cas_clean <- trimws(fda$cas_raw)
dsstox$cas_clean <- trimws(dsstox$CASRN)
sum(is.na(fda$cas_clean) | fda$cas_clean == "")
dplyr::n_distinct(fda$cas_clean[fda$cas_clean != "" & !is.na(fda$cas_clean)])


cas_format <- grepl("^[0-9]{2,7}-[0-9]{2}-[0-9]$", fda$cas_clean)
sum(cas_format, na.rm = TRUE)
sum(!cas_format & !is.na(fda$cas_clean) & fda$cas_clean != "")
unique(fda$cas_clean[!cas_format & !is.na(fda$cas_clean) & fda$cas_clean != ""])


cas_valid <- function(x) {
  vapply(x, function(z) {
    if (is.na(z) || !grepl("^[0-9]{2,7}-[0-9]{2}-[0-9]$", z)) return(FALSE)
    digits <- as.integer(strsplit(gsub("-", "", z), "")[[1]])
    check <- digits[length(digits)]
    body <- rev(digits[-length(digits)])
    sum(body * seq_along(body)) %% 10 == check
  }, logical(1))
}
sum(cas_valid(fda$cas_clean))
unique(fda$cas_clean[!cas_valid(fda$cas_clean)])

table(
  ifelse(is.na(fda$cas_clean) | fda$cas_clean == "", "blank",
         ifelse(grepl("^977", fda$cas_clean), "977_placeholder",
                ifelse(cas_valid(fda$cas_clean), "valid_CAS", "other_invalid")))
)


fda$cas_status <- ifelse(
  is.na(fda$cas_clean) | fda$cas_clean == "", "blank",
  ifelse(grepl("^977", fda$cas_clean), "fda_placeholder",
         ifelse(cas_valid(fda$cas_clean), "valid_CAS", "invalid_CAS"))
)

fda$cas_without_977 <- ifelse(
  grepl("^977", fda$cas_clean),
  sub("^977", "", fda$cas_clean),
  NA
)
sum(cas_valid(fda$cas_without_977), na.rm = TRUE)

fda[fda$cas_status == "fda_placeholder" &
      cas_valid(fda$cas_without_977),
    c("Substance", "cas_clean", "cas_without_977")]

fda[fda$cas_status == "fda_placeholder",
    c("Substance", "cas_clean")][1:15, ]

table(fda$cas_status)

dsstox |>
  dplyr::count(DTXSID, CASRN) |>
  dplyr::filter(n > 1) |>
  dplyr::summarise(
    repeated_pairs = dplyr::n(),
    extra_rows = sum(n - 1)
  )


nrow(dsstox)
sum(duplicated(dsstox))

nrow(dsstox)
"fda_row_id" %in% names(fda)
fda$fda_row_id <- seq_len(nrow(fda))

library(dplyr)
library(stringr)
library(readr)
p <- "~/Documents/NCISC/"
clean_cas <- function(x) na_if(str_squish(str_replace_all(as.character(x), "[\\u00A0\\u200B]", " ")), "")
cas_pattern <- "^\\d{2,7}-\\d{2}-\\d$"
fda <- read_csv(paste0(p, "FoodSubstances.csv"), col_types = cols(.default = col_character()))
dsstox <- read_csv(paste0(p, "Chemical List FDAFOODSUBS-2026-11-21.csv"), col_types = cols(.default = col_character()))

names(dsstox)


fda_check <- readr::read_csv(
  "~/Documents/NCISC/FoodSubstances.csv",
  skip = 4,
  show_col_types = FALSE
)
names(fda_check)

fda <- fda_check

fda$fda_row_id <- seq_len(nrow(fda))
fda$cas_clean <- clean_cas(fda$`CAS Reg No (or other ID)`)
fda$cas_format_ok <- str_detect(fda$cas_clean, cas_pattern)


dsstox$dtxsid_clean <- str_extract(dsstox$DTXSID, "DTXSID\\d+")
dsstox$cas_clean <- clean_cas(dsstox$CASRN)
dsstox$cas_format_ok <- str_detect(dsstox$cas_clean, cas_pattern)


sum(is.na(dsstox$dtxsid_clean))
head(dsstox[, c(1, which(names(dsstox) == "dtxsid_clean"))], 10)
table(fda$cas_format_ok, useNA = "ifany")
table(dsstox$cas_format_ok, useNA = "ifany")

names(fda)
"cas_clean" %in% names(fda)
"cas_format_ok" %in% names(fda)
table(fda$cas_format_ok, useNA = "ifany")
sum(is.na(fda$cas_clean))
dsstox[!dsstox$cas_format_ok, c("DTXSID", "CASRN", "cas_clean")]


dsstox_slim <- dsstox |> select(cas_clean, dtxsid_clean, dsstox_url = DTXSID, dsstox_casrn_raw = CASRN)
fda_joined <- left_join(fda, dsstox_slim, by = "cas_clean", na_matches = "never")
nrow(fda_joined)

#flag one
cas_counts <- fda_joined |> filter(!is.na(cas_clean)) |> group_by(cas_clean) |> summarise(n_dtxsid_per_cas = n_distinct(dtxsid_clean, na.rm = TRUE), .groups = "drop")
fda_joined <- fda_joined |> left_join(cas_counts, by = "cas_clean")
fda_joined$flag_multi_dtxsid <- coalesce(fda_joined$n_dtxsid_per_cas > 1, FALSE)

#flag two
dtx_counts <- fda_joined |> filter(!is.na(dtxsid_clean)) |> group_by(dtxsid_clean) |> summarise(n_fda_per_dtxsid = n_distinct(fda_row_id), .groups = "drop")
fda_joined <- fda_joined |> left_join(dtx_counts, by = "dtxsid_clean")
fda_joined$flag_multi_fda <- coalesce(fda_joined$n_fda_per_dtxsid > 1, FALSE)


nrow(fda_joined)
table(fda_joined$flag_multi_dtxsid)
table(fda_joined$flag_multi_fda)
sum(duplicated(dsstox$cas_clean[!is.na(dsstox$cas_clean)]))


fda_joined |> filter(flag_multi_fda) |> select(fda_row_id, `CAS Reg No (or other ID)`, Substance, dtxsid_clean, n_fda_per_dtxsid) |> arrange(dtxsid_clean) |> print(n = 30)
sum(!dsstox$cas_clean %in% fda$cas_clean)
dir.create("results", showWarnings = FALSE)
write_csv(fda_joined, "results/fda_dsstox_join.csv")


fda_joined |> filter(is.na(dtxsid_clean)) |> select(fda_row_id, `CAS Reg No (or other ID)`, Substance) |> print(n = 20)

cas_check_ok <- function(x) vapply(x, function(s) { if (is.na(s)) return(NA); d <- as.integer(strsplit(gsub("-", "", s), "")[[1]]); n <- length(d); sum(d[-n] * rev(seq_len(n - 1))) %% 10 == d[n] }, logical(1))
fda$cas_status <- case_when(is.na(fda$cas_clean) ~ "blank", str_detect(fda$cas_clean, "^977") ~ "fda_placeholder of 977", !coalesce(fda$cas_format_ok, FALSE) | !coalesce(cas_check_ok(fda$cas_clean), FALSE) ~ "invalid_CAS", TRUE ~ "valid_CAS")
table(fda$cas_status)
fda_joined$cas_status <- fda$cas_status[match(fda_joined$fda_row_id, fda$fda_row_id)]
"cas_status" %in% names(fda_joined)
write_csv(fda_joined, "results/fda_dsstox_join.csv")
table(fda_joined$cas_status, matched = !is.na(fda_joined$dtxsid_clean))
nrow(fda_joined)

sum(duplicated(dsstox$dtxsid_clean))
dsstox_names <- dsstox |> select(dtxsid_clean, dsstox_pref_name = `PREFERRED NAME`, dsstox_qc = `QC Level`, dsstox_formula = `MOLECULAR FORMULA`, dsstox_smiles = SMILES)
fda_joined <- left_join(fda_joined, dsstox_names, by = "dtxsid_clean")
fda_joined$fda_name_norm <- str_to_lower(str_squish(fda_joined$Substance))
grep("n_dtxsid_per_cas", names(fda_joined), value = TRUE)
fda_joined <- fda_joined |> select(-n_dtxsid_per_cas.y) |> rename(n_dtxsid_per_cas = n_dtxsid_per_cas.x)
fda_joined <- left_join(fda_joined, dsstox_names, by = "dtxsid_clean")
nrow(fda_joined)
"dsstox_pref_name" %in% names(fda_joined)
fda_joined$fda_name_norm <- str_to_lower(str_squish(fda_joined$Substance))
fda_joined$dsstox_name_norm <- str_to_lower(str_squish(fda_joined$dsstox_pref_name))
fda_joined$name_exact <- fda_joined$fda_name_norm == fda_joined$dsstox_name_norm

fda_joined$name_status <- case_when(is.na(fda_joined$dtxsid_clean) ~ "no_dsstox_match", fda_joined$name_exact ~ "exact", TRUE ~ "disagree_pending_synonym")
table(fda_joined$name_status)
fda_joined |> filter(name_status == "disagree_pending_synonym") |> select(fda_row_id, Substance, dsstox_pref_name) |> print(n = 25)

head(fda$`Other Names`, 8)
table(dsstox$`QC Level`, useNA = "ifany")


clean_alias <- function(v) str_to_lower(str_squish(str_remove(v, "^\\s*&diams;\\s*")))
fda_joined$fda_aliases_norm <- lapply(str_split(fda_joined$`Other Names`, "<br />"), clean_alias)
fda_joined$fda_aliases_norm[[5]]
fda_joined$alias_match <- mapply(function(nm, al) !is.na(nm) && nm %in% al, fda_joined$dsstox_name_norm, fda_joined$fda_aliases_norm, USE.NAMES = FALSE)
table(fda_joined$name_status)
fda_joined |> filter(name_status == "disagree") |> select(fda_row_id, Substance, dsstox_pref_name) |> print(n = 25)
table(fda_joined$alias_match, useNA = "ifany")


fda_joined$name_status <- ifelse(
  fda_joined$name_status == "disagree_pending_synonym" &
    fda_joined$alias_match,
  "synonym_match",
  ifelse(
    fda_joined$name_status == "disagree_pending_synonym" &
      !fda_joined$alias_match,
    "disagree",
    fda_joined$name_status
  )
)
table(fda_joined$name_status, useNA = "ifany")
names(fda_joined)


table(fda_joined$dsstox_qc, useNA = "ifany")
table(fda_joined$flag_multi_fda, useNA = "ifany")


table(
  has_formula = !is.na(fda_joined$dsstox_formula) & fda_joined$dsstox_formula != "",
  has_smiles = !is.na(fda_joined$dsstox_smiles) & fda_joined$dsstox_smiles != ""
)


grep(
  "mixture|extract|polymer|preparation|complex|oil|resin",
  fda_joined$Substance,
  ignore.case = TRUE,
  value = TRUE
)

#flagging mixtures for tier 3
names(fda_joined)
sum(grepl(
  "mixture|mixture of isomers",
  fda_joined$Substance,
  ignore.case = TRUE
), na.rm = TRUE)
grep(
  "mixture|mixture of isomers",
  fda_joined$Substance,
  ignore.case = TRUE,
  value = TRUE
)
fda_joined$flag_mixture <- grepl(
  "mixture",
  fda_joined$Substance,
  ignore.case = TRUE
)
table(fda_joined$flag_mixture)


#flagging botanical extracts for tier 3 
sum(grepl(
  "extract",
  fda_joined$Substance,
  ignore.case = TRUE
), na.rm = TRUE)
grep(
  "extract",
  fda_joined$Substance,
  ignore.case = TRUE,
  value = TRUE
)
fda_joined$flag_extract <- grepl(
  "extract",
  fda_joined$Substance,
  ignore.case = TRUE
)
table(fda_joined$flag_extract)


#flagging polymers and copolymers for tier 3
sum(grepl("polymer|copolymer", fda_joined$Substance, ignore.case = TRUE), na.rm = TRUE)
fda_joined$Substance[
  grepl("polymer|copolymer", fda_joined$Substance, ignore.case = TRUE)
]
fda_joined$flag_polymer <- grepl(
  "polymer|copolymer",
  fda_joined$Substance,
  ignore.case = TRUE
)
table(fda_joined$flag_polymer)


#flagging enzyme preparations for tier 3 
sum(grepl(
  "enzyme|enzymatic|protease|amylase|lipase|cellulase",
  fda_joined$Substance,
  ignore.case = TRUE
), na.rm = TRUE)
fda_joined$Substance[
  grepl(
    "enzyme|enzymatic|protease|amylase|lipase|cellulase",
    fda_joined$Substance,
    ignore.case = TRUE
  )
]
fda_joined$flag_enzyme <- grepl(
  "enzyme preparation|enzymes,|enzyme from|enzyme$|amylase from|cellulase from|protease from|lipase from|hemicellulase|esterase-lipase|milk clotting enzyme|\\burease\\b",
  fda_joined$Substance,
  ignore.case = TRUE
)
table(fda_joined$flag_enzyme)
