"""v3.6.4 JAIR descriptive checks; reads the unchanged release 3.6.3 canonical CSVs.

Reclassifies MAGIQ metric R12-E06-MET-007 (CLM-0336, 20.33 ms, cryptographic
cost per A-session) from L2 to L3 in memory without modifying data/*.csv,
reproducing Table 8, Table 9, and Table S12-S13 of the JAIR submission.
"""
from pathlib import Path
import hashlib
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
c = pd.read_csv(DATA / "claims.csv").fillna("")
w = pd.read_csv(DATA / "rq3_latency_crosswalk.csv").fillna("")

mechanism = c.Claim_Category.isin(["DEFENSIVE_MECHANISM", "FORMAL_FRAMEWORK", "SYSTEM_PROTOTYPE"])
role_results = {}
for label, mask in [("mechanism", mechanism), ("attack_benchmark", ~mechanism)]:
  d = c.loc[mask].copy()
  d["supported"] = d.Claim_Support_Status.eq("SUPPORTED_WITHIN_SCOPE")
  report_rates = d.groupby("Source_Record_ID").supported.mean()
  role_results[label] = {
      "claims": len(d),
      "reports": len(report_rates),
      "supported_claims": int(d.supported.sum()),
      "claim_support_percent": 100 * d.supported.mean(),
      "mean_within_report_support_percent": 100 * report_rates.mean(),
  }

discordant = ["R1-E03-MET-027", "R1-E05-MET-063", "R1-E05-MET-064"]
eligible = w.loc[
    w.Pooling_Eligibility_v35.eq("ELIGIBLE_PRIMARY_STRATIFIED_SYNTHESIS")
    & w.Claim_QA.eq("READY")
].copy()
eligible["value_ms"] = pd.to_numeric(eligible.Adjudicated_Latency_ms_v35)

# v3.6.4 operation-based reclassification: MAGIQ A-session cost (R12-E06-MET-007) L2 -> L3
eligible["v364_level"] = eligible["Reclassified_Estimand_Level"].str[:2]
eligible.loc[eligible["Metric_ID"].eq("R12-E06-MET-007"), "v364_level"] = "L3"

latency = []
for level, d in eligible.groupby("v364_level"):
  clean = d.loc[~d.Metric_ID.isin(discordant)]
  mean_point = d.loc[d.Dim4_Statistic_Type.eq("MEAN_OR_POINT_REPORTED")]
  latency.append({
      "level": level,
      "rows": len(d),
      "reports": int(d.Source_Record_ID.nunique()),
      "q1_ms": float(d.value_ms.quantile(0.25)),
      "median_ms": float(d.value_ms.median()),
      "q3_ms": float(d.value_ms.quantile(0.75)),
      "report_median_ms": float(d.groupby("Source_Record_ID").value_ms.median().median()),
      "mean_point_rows": len(mean_point),
      "mean_point_median_ms": float(mean_point.value_ms.median()),
      "excluding_discordant_rows": len(clean),
      "excluding_discordant_reports": int(clean.Source_Record_ID.nunique()),
      "excluding_discordant_median_ms": float(clean.value_ms.median()),
  })

per_report = c.groupby("Source_Record_ID").size()
all_four = c.loc[c.Boundary_Codes.eq("B1;B2;B3;B4")]
report = {
    "release": "3.6.4",
    "baseline_release": "3.6.3",
    "date": "2026-11-26",
    "analysis_status": "v3.6.4 operation-based descriptive analysis",
    "reclassified_metric_ids": {"R12-E06-MET-007": "L2 -> L3 (MAGIQ A-session cryptographic cost, 20.33 ms)"},
    "canonical_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(DATA.glob("*.csv"))},
    "claims_per_report_distribution": {str(k): int(v) for k, v in per_report.value_counts().sort_index().items()},
    "role_support_weighting": role_results,
    "latency": latency,
    "excluded_timer_sensitivity_ids": discordant,
    "all_four_boundaries": {
        "claims": len(all_four),
        "supported": int(all_four.Claim_Support_Status.eq("SUPPORTED_WITHIN_SCOPE").sum()),
        "UG": int(all_four.Limitation_Codes_DG_AD_UG_NG.str.split(";").map(lambda x: "UG" in x).sum()),
        "supported_and_UG": int(
            (
                all_four.Claim_Support_Status.eq("SUPPORTED_WITHIN_SCOPE")
                & all_four.Limitation_Codes_DG_AD_UG_NG.str.split(";").map(lambda x: "UG" in x)
            ).sum()
        ),
    },
}
(ROOT / "results/jair_revision_analysis.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
pd.DataFrame(latency).to_csv(ROOT / "results/jair_latency_sensitivity.csv", index=False)
print(json.dumps({k: v for k, v in report.items() if k != "canonical_sha256"}, indent=2))
