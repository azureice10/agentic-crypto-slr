# From Delegation to Audit: A Systematic Review of Cryptographic Assurance in LLM Agents

Companion evidence, screening registers, reproducibility scripts, and false-negative sensitivity audit package for the JAIR manuscript (*From Delegation to Audit: A Systematic Review of Cryptographic Assurance in LLM Agents*).

- **Current Release:** `v3.6.4` (26 November 2026)
- **Canonical Extraction Baseline:** `v3.6.3` (`commit 95814986824ad0bddcb887c04e16a787cabe5c13`, eligibility cutoff `2026-10-15T23:59:59Z` inclusive; `data/*.csv` unchanged)
- **Repository:** https://github.com/azureice10/agentic-crypto-slr
- **Evidence Supplement:** `evidence_supplement.pdf` (and editable Word version `evidence_supplement_v3.6.4.docx`)
- **Licenses:** Data & documentation under `CC BY 4.0`; scripts under `MIT` (see `LICENSE`).

## What Is New in Release 3.6.4

1. **Blind Dual-Reviewer Pre-Screening False-Negative Sensitivity Audit (`sensitivity_audit/`):**
   - Independently audited `N = 25` high-risk priority candidates (`16` pinned pre-cutoff arXiv preprints + `9` ACM Digital Library records; cutoff agreement `25/25 = 100.0%`, κ = `1.000`; binary eligibility `22/25 = 88.0%`, κ = `0.7458`; adjudicated `15` eligible [`7 M`, `6 A`, `2 M+A`], `3` excluded, `1` context-only, `6` post-cutoff) and a seeded random sample of `n = 200` (`seed = 20261126`) from the `3,365` rejected arXiv identifiers (`46/200 = 23.00%` net missed [95% Wilson CI `17.71%–29.31%`], comprising `2/200 = 1.00%` Stream M [95% CI `0.27%–3.57%`] and `44/200 = 22.00%` Stream A [95% CI `16.82%–28.24%`], plus `1` already in corpus `[073]`).
   - Reproducible via `python3 scripts/recompute_v364_metrics.py sensitivity_audit sensitivity_audit/v364_audit_metrics.json`.
2. **Operation-Based Latency Reclassification (`scripts/jair_revision_analysis.py`):**
   - Reclassifies MAGIQ metric `R12-E06-MET-007` (`CLM-0336`, `20.33 ms`, cryptographic cost per A-session) from `L2` to `L3` in memory without modifying `data/*.csv`, reproducing Table 8 & Table 9 of the JAIR manuscript (`L2`: `50` rows / `10.35 ms`; `L3`: `41` rows / `173.86 ms`, excl. 3 disputed timers `39` rows / `351.9 ms`; `L4`: `193` rows / `1,700 ms`, excl. 1 timer `192` rows / `1,641.4 ms`).
3. **Synchronised Evidence Supplement (`evidence_supplement.pdf`, `evidence_supplement_v3.6.4.docx`, `supplement_table_map.json`):**
   - Incorporates Appendix F (`Tables S28–S30`), regenerated `figures/figure_3_rq3_v364.png`, disaggregated Shor-exposed counts (`82` direct + `51` conditional = `133/266`), Table S16 publication-status sensitivity (`212/230` → `218/224`), AITH `0.21 µs` HMAC-SHA-256 clarification (`CLM-0420–0422` FLAGGED), and cleaned cross-references/citations.

## Source of Truth and Canonical Populations (`data/`)

The five canonical CSV files in `data/` remain unchanged from release `3.6.3`:

| File | Scope |
| :--- | :--- |
| `data/studies.csv` | `442` canonical reports: `212` Tier 1 + `230` Tier 2 (`218`/`224` in 6-report publication-status sensitivity) |
| `data/claims.csv` | `584` claims: `530` READY + `54` FLAGGED (`406` reports have ≥ 1 READY claim) |
| `data/rq3_metrics.csv` | `1,111` rows: `1,091` numeric + `20` NR (`1,020` on READY claims: `1,008` numeric + `12` NR) |
| `data/rq3_latency_crosswalk.csv` | `454` time-unit rows: `399` eligible (`362` READY) + `26` sibling duplicates + `3` quarantined conflicts + `26` other strata; `0` HOLD |
| `data/rq4_dependencies.csv` | `283` inventory rows on `248` claims / `245` reports: `266` active crypto/attestation dependencies (`82` direct + `51` conditional Shor-exposed) + `17` excluded non-cryptographic records |

## Repository Layout

- `data/`: Five immutable canonical CSVs (`v3.6.3` baseline).
- `sensitivity_audit/`: Reconciled dual-reviewer false-negative audit CSVs (`REKONSILIASI_TUGAS1_25_KANDIDAT_R1_R2_ADJUDICATED.csv`, `REKONSILIASI_TUGAS2_SAMPEL_N200_R1_R2_ADJUDICATED.csv`), verified JSON metrics (`v364_audit_metrics.json`), and raw blind R1/R2 Excel workbooks (`workbooks/`).
- `screening/`: Normalized Stage 1 & Stage 2 screening, rigor, and family-link registers.
- `stage3_irr/`: Raw Stage 3 reviewer worksheets (18 sheets), 9 adjudication masters, and reproduction scripts.
- `protocol/`: Search strategy, ACM/arXiv expressions (`acm_arxiv_queries.md`), PRISMA checklist, and 188-column `data_dictionary.csv`.
- `scripts/`: Verification and reproduction scripts (`recompute_v364_metrics.py`, `jair_revision_analysis.py`, `reproduce_results.py`, `validate_data.py`, `reproduce_stage3_irr.py`, `screening_support.py`, `reporting_support.py`).
- `results/`: Derived summary tables, latency sensitivity outputs, IRR reports, and source-check ledgers.
- `figures/`: High-resolution RQ figures (`figure_1_rq1.png`–`figure_4_rq4.png`, plus `figure_3_rq3_v364.png`).

## Reproduction Commands

```bash
pip install -r requirements.txt
python3 scripts/recompute_v364_metrics.py sensitivity_audit sensitivity_audit/v364_audit_metrics.json
python3 scripts/jair_revision_analysis.py
python3 scripts/reproduce_stage3_irr.py
python3 scripts/validate_data.py
```

The recorded data-release roles are Herman Kabetta (Reviewer 1), I Komang Setia Buana (Reviewer 2), and Raden Budiarto Hadiprakoso (Corresponding Author & Lead Adjudicator). See `CITATION.cff` for citation metadata and `CHANGELOG.md` for release history.
