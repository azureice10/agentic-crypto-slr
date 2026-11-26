# Changelog — Release 3.6.4

**Baseline:** Release `3.6.3` (commit `95814986824ad0bddcb887c04e16a787cabe5c13`)
**Eligibility Cutoff:** `2026-10-15T23:59:59Z` (inclusive)
**Target Venue:** Journal of Artificial Intelligence Research (JAIR)

## Added
- **Blind Dual-Reviewer False-Negative Sensitivity Audit (`sensitivity_audit/`):**
  - `REKONSILIASI_TUGAS1_25_KANDIDAT_R1_R2_ADJUDICATED.csv` (`N = 25`: 16 pinned pre-cutoff arXiv preprints + 9 ACM Digital Library records; cutoff agreement `25/25 = 100.0%`, κ = `1.000`; binary eligibility `22/25 = 88.0%`, κ = `0.7458`; adjudicated `15` eligible [`7 M`, `6 A`, `2 M+A`], `3` excluded, `1` context-only, `6` post-cutoff).
  - `REKONSILIASI_TUGAS2_SAMPEL_N200_R1_R2_ADJUDICATED.csv` (`n = 200`, `seed = 20261126` from `N = 3,365` rejected arXiv IDs; Stage A agreement `87.0%`, κ = `0.7489`; net-missed binary agreement `86.0%`, κ = `0.6682`; adjudicated `46/200 = 23.00%` net missed [95% Wilson CI `17.71%–29.31%`; est. `774` (`596–986`)], comprising `2/200 = 1.00%` Stream M [95% CI `0.27%–3.57%`; est. `34` (`9–120`)] and `44/200 = 22.00%` Stream A [95% CI `16.82%–28.24%`], plus `1` already in corpus `[073]`).
  - Raw blind R1 and R2 Excel audit workbooks archived in `sensitivity_audit/workbooks/`.
  - `scripts/recompute_v364_metrics.py` and verified JSON output `sensitivity_audit/v364_audit_metrics.json`.
- **Supplement Revision Pack & Appendix F (`supplement/`):**
  - `evidence_supplement_v3.6.4.docx` (Tables S28–S30 + all 8 drop-in replacement blocks).
  - Regenerated `supplement/fig_s3_v364_latency_levels.png`.

## Changed (Synchronised with Revised JAIR Manuscript)
- **Latency Classification (Table 8 / Table S12 / Table S13 / Fig. S3):** Reclassified MAGIQ `R12-E06-MET-007` (`CLM-0336`, `20.33 ms`) from `L2` to `L3` and removed it from the pooled PQC primitive-family median (`L2`: `50` rows / `10.35 ms`; `L3`: `41` rows / `173.86 ms`; excl. 3 disputed timers `L3`: `39` rows / `351.9 ms`).
- **AITH Implementation Note (Table S26):** Removed unsupported `5.4 µs` 6-check engine claim; retained verified `0.21 µs` HMAC-SHA-256 boundary check (`CLM-0420–0422` remain `FLAGGED`, zero READY rows affected).
- **PQC Exposure Disaggregation (Table S15):** Foregrounded `82` direct (`30.8%`) + `51` conditional (`19.2%`) = `133/266` active dependencies (`2` Stage 4–5 READY reports: `MAGIQ`, `QSC`; `0` Stage 6 deployments).
- **Publication-Status Sensitivity (Table S16):** Added footnote and 6-record crosswalk (`212/230` -> `218/224`).
- **Editorial & LaTeX Hygiene:** Fixed raw `Section~/ref{sec:4.5}` -> `Section 4.7 of the main article`, stripped internal revision tags (`CS1`, `R3`, `4 November 2026`), deduplicated double citations, normalised `1--5` -> `1–5`, and cleaned stray `\*` escapes in Scopus queries.
- **Note for Main Manuscript Table 12:** Verify row 1 (`Priority audit: arXiv (n = 16)`) displays `6 M, 4 A, 2 M+A` (which sums with ACM DL `1 M, 2 A` to the total `7 M, 6 A, 2 M+A`).
