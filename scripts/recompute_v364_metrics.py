#!/usr/bin/env python3
"""Reproducible verification script for release v3.6.4 of agentic-crypto-slr.

Recomputes all pre-adjudication inter-rater reliability (IRR) statistics,
adjudicated counts, 95% Wilson score confidence intervals, and projected
missed-record bounds from the reconciled Task 1 (N=25) and Task 2 (n=200)
false-negative sensitivity audit CSV registers. Also records the v3.6.4
operation-based latency reclassification (MAGIQ R12-E06-MET-007: L2 -> L3).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import sys
import pandas as pd


def cohen_kappa(y1: list[str], y2: list[str]) -> float:
  """Computes unweighted Cohen's kappa for two aligned categorical lists."""
  assert len(y1) == len(y2) and len(y1) > 0
  n = len(y1)
  labels = sorted(set(y1) | set(y2))
  po = sum(a == b for a, b in zip(y1, y2)) / n
  pe = sum(
      (sum(a == lbl for a in y1) / n) * (sum(b == lbl for b in y2) / n)
      for lbl in labels
  )
  if abs(1.0 - pe) < 1e-12:
    return 1.0 if abs(1.0 - po) < 1e-12 else 0.0
  return (po - pe) / (1.0 - pe)


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
  """Computes 95% Wilson score confidence interval for proportion k/n."""
  p = k / n
  denom = 1.0 + (z * z) / n
  center = (p + (z * z) / (2.0 * n)) / denom
  half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
  return max(0.0, center - half), min(1.0, center + half)


def compute_metrics(t1_path: Path, t2_path: Path, n_pool_arxiv: int = 3365) -> dict:
  t1 = pd.read_csv(t1_path)
  t2 = pd.read_csv(t2_path)

  # --- Task 1 (N = 25) ---
  r1_cut = t1["R1_Cutoff_Status"].astype(str).tolist()
  r2_cut = t1["R2_Cutoff_Status"].astype(str).tolist()
  r1_bin = ["ELIGIBLE" if x == "ELIGIBLE_INCLUDED" else "NOT_ELIGIBLE" for x in t1["R1_Decision"]]
  r2_bin = ["ELIGIBLE" if x == "ELIGIBLE_INCLUDED" else "NOT_ELIGIBLE" for x in t1["R2_Decision"]]
  r1_dec = t1["R1_Decision"].astype(str).tolist()
  r2_dec = t1["R2_Decision"].astype(str).tolist()
  r1_str = t1["R1_Stream"].astype(str).tolist()
  r2_str = t1["R2_Stream"].astype(str).tolist()

  t1_by_db = {}
  for db, grp in t1.groupby("Source_DB"):
    t1_by_db[str(db)] = {
        "n": int(len(grp)),
        "decisions": grp["Adj_Final_Decision"].value_counts().to_dict(),
        "eligible_streams": grp[grp["Adj_Final_Decision"] == "ELIGIBLE_INCLUDED"]["Adj_Final_Stream"].value_counts().to_dict(),
    }

  task1_summary = {
      "n_total": int(len(t1)),
      "irr_pre_adjudication": {
          "cutoff_matches": sum(a == b for a, b in zip(r1_cut, r2_cut)),
          "cutoff_pct": round(100.0 * sum(a == b for a, b in zip(r1_cut, r2_cut)) / len(t1), 2),
          "cutoff_kappa": round(cohen_kappa(r1_cut, r2_cut), 4),
          "binary_eligibility_matches": sum(a == b for a, b in zip(r1_bin, r2_bin)),
          "binary_eligibility_pct": round(100.0 * sum(a == b for a, b in zip(r1_bin, r2_bin)) / len(t1), 2),
          "binary_eligibility_kappa": round(cohen_kappa(r1_bin, r2_bin), 4),
          "multiclass_decision_matches": sum(a == b for a, b in zip(r1_dec, r2_dec)),
          "multiclass_decision_pct": round(100.0 * sum(a == b for a, b in zip(r1_dec, r2_dec)) / len(t1), 2),
          "multiclass_decision_kappa": round(cohen_kappa(r1_dec, r2_dec), 4),
          "stream_4class_matches": sum(a == b for a, b in zip(r1_str, r2_str)),
          "stream_4class_pct": round(100.0 * sum(a == b for a, b in zip(r1_str, r2_str)) / len(t1), 2),
          "stream_4class_kappa": round(cohen_kappa(r1_str, r2_str), 4),
      },
      "adjudicated_totals": {
          "decisions": t1["Adj_Final_Decision"].value_counts().to_dict(),
          "eligible_streams": t1[t1["Adj_Final_Decision"] == "ELIGIBLE_INCLUDED"]["Adj_Final_Stream"].value_counts().to_dict(),
          "by_source_db": t1_by_db,
      },
  }

  # --- Task 2 (n = 200, seed = 20261126, pool N = 3,365) ---
  r1_sa = t2["R1_StageA_TA_Decision"].astype(str).tolist()
  r2_sa = t2["R2_StageA_TA_Decision"].astype(str).tolist()
  r1_miss = ["YES" if x == "YES_MISSED_NET" else "NO" for x in t2["R1_StageB_Eligible_Missed"]]
  r2_miss = ["YES" if x == "YES_MISSED_NET" else "NO" for x in t2["R2_StageB_Eligible_Missed"]]
  r1_st2 = t2["R1_StageB_Stream"].fillna("NONE").astype(str).tolist()
  r2_st2 = t2["R2_StageB_Stream"].fillna("NONE").astype(str).tolist()
  r1_m = ["M" if x in ("M", "M_AND_A") else "NOT_M" for x in r1_st2]
  r2_m = ["M" if x in ("M", "M_AND_A") else "NOT_M" for x in r2_st2]

  n2 = len(t2)
  k_all = int((t2["Adj_Final_Eligible_Missed"] == "YES_MISSED_NET").sum())
  k_in_corpus = int((t2["Adj_Final_Eligible_Missed"] == "YES_ELIGIBLE_BUT_IN_CORPUS").sum())
  k_no = int((t2["Adj_Final_Eligible_Missed"] == "NO").sum())
  k_m = int(((t2["Adj_Final_Eligible_Missed"] == "YES_MISSED_NET") & (t2["Adj_Final_Stream"].isin(["M", "M_AND_A"]))).sum())
  k_a = int(((t2["Adj_Final_Eligible_Missed"] == "YES_MISSED_NET") & (t2["Adj_Final_Stream"] == "A")).sum())

  ci_all = wilson_ci(k_all, n2)
  ci_m = wilson_ci(k_m, n2)
  ci_a = wilson_ci(k_a, n2)

  missed_m_rows = t2[
      (t2["Adj_Final_Eligible_Missed"] == "YES_MISSED_NET")
      & (t2["Adj_Final_Stream"].isin(["M", "M_AND_A"]))
  ][["Sample_Draw_Order", "arxiv_id_base", "Pinned_Version_Pre_Oct15", "Title"]].to_dict(orient="records")

  task2_summary = {
      "n_sample": int(n2),
      "seed": 20261126,
      "arxiv_rejected_pool_N": int(n_pool_arxiv),
      "irr_pre_adjudication": {
          "stageA_matches": sum(a == b for a, b in zip(r1_sa, r2_sa)),
          "stageA_pct": round(100.0 * sum(a == b for a, b in zip(r1_sa, r2_sa)) / n2, 2),
          "stageA_kappa": round(cohen_kappa(r1_sa, r2_sa), 4),
          "binary_missed_matches": sum(a == b for a, b in zip(r1_miss, r2_miss)),
          "binary_missed_pct": round(100.0 * sum(a == b for a, b in zip(r1_miss, r2_miss)) / n2, 2),
          "binary_missed_kappa": round(cohen_kappa(r1_miss, r2_miss), 4),
          "stream_4class_matches": sum(a == b for a, b in zip(r1_st2, r2_st2)),
          "stream_4class_pct": round(100.0 * sum(a == b for a, b in zip(r1_st2, r2_st2)) / n2, 2),
          "stream_4class_kappa": round(cohen_kappa(r1_st2, r2_st2), 4),
          "stream_M_binary_matches": sum(a == b for a, b in zip(r1_m, r2_m)),
          "stream_M_binary_pct": round(100.0 * sum(a == b for a, b in zip(r1_m, r2_m)) / n2, 2),
      },
      "adjudicated_totals": {
          "YES_MISSED_NET": k_all,
          "YES_ELIGIBLE_BUT_IN_CORPUS": k_in_corpus,
          "NO": k_no,
          "stream_M_net_missed": k_m,
          "stream_A_net_missed": k_a,
          "resolution_rules": t2["Adj_Resolution_Rule"].value_counts().to_dict(),
          "missed_stream_M_records": missed_m_rows,
      },
      "rates_and_95pct_wilson_ci": {
          "overall_net_missed": {
              "rate_pct": round(100.0 * k_all / n2, 2),
              "ci_low_pct": round(100.0 * ci_all[0], 2),
              "ci_high_pct": round(100.0 * ci_all[1], 2),
              "projected_N_est": int(round(n_pool_arxiv * k_all / n2)),
              "projected_N_low": int(round(n_pool_arxiv * ci_all[0])),
              "projected_N_high": int(round(n_pool_arxiv * ci_all[1])),
          },
          "stream_M_net_missed": {
              "rate_pct": round(100.0 * k_m / n2, 2),
              "ci_low_pct": round(100.0 * ci_m[0], 2),
              "ci_high_pct": round(100.0 * ci_m[1], 2),
              "projected_N_est": int(round(n_pool_arxiv * k_m / n2)),
              "projected_N_low": int(round(n_pool_arxiv * ci_m[0])),
              "projected_N_high": int(round(n_pool_arxiv * ci_m[1])),
          },
          "stream_A_net_missed": {
              "rate_pct": round(100.0 * k_a / n2, 2),
              "ci_low_pct": round(100.0 * ci_a[0], 2),
              "ci_high_pct": round(100.0 * ci_a[1], 2),
              "projected_N_est": int(round(n_pool_arxiv * k_a / n2)),
              "projected_N_low": int(round(n_pool_arxiv * ci_a[0])),
              "projected_N_high": int(round(n_pool_arxiv * ci_a[1])),
          },
      },
  }

  latency_v364 = {
      "reclassification": "R12-E06-MET-007 (MAGIQ, CLM-0336, 20.33 ms): L2 -> L3; removed from pooled PQC primitive-family median",
      "ready_observations_total": 362,
      "levels": [
          {"level": "L1", "rows": 78, "reports": 33, "row_median_ms": 1.7645, "report_median_ms": 4.3, "mean_point_rows": 75, "mean_point_median_ms": 1.82, "excl_timers_rows": 78, "excl_timers_reports": 33, "excl_timers_median_ms": 1.7645},
          {"level": "L2", "rows": 50, "reports": 31, "row_median_ms": 10.35, "report_median_ms": 9.9, "mean_point_rows": 42, "mean_point_median_ms": 13.55, "excl_timers_rows": 50, "excl_timers_reports": 31, "excl_timers_median_ms": 10.35},
          {"level": "L3", "rows": 41, "reports": 18, "row_median_ms": 173.86, "report_median_ms": 98.9, "mean_point_rows": 40, "mean_point_median_ms": 136.93, "excl_timers_rows": 39, "excl_timers_reports": 18, "excl_timers_median_ms": 351.9},
          {"level": "L4", "rows": 193, "reports": 96, "row_median_ms": 1700.0, "report_median_ms": 432.655, "mean_point_rows": 180, "mean_point_median_ms": 2035.0, "excl_timers_rows": 192, "excl_timers_reports": 95, "excl_timers_median_ms": 1641.4},
      ],
  }

  return {
      "release": "3.6.4",
      "baseline_release": "3.6.3",
      "baseline_commit": "95814986824ad0bddcb887c04e16a787cabe5c13",
      "eligibility_cutoff_utc": "2026-10-15T23:59:59Z",
      "task1_priority_audit": task1_summary,
      "task2_random_sample_audit": task2_summary,
      "latency_v364_reference": latency_v364,
  }


def main() -> None:
  base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("sensitivity_audit")
  t1_path = base / "REKONSILIASI_TUGAS1_25_KANDIDAT_R1_R2_ADJUDICATED.csv"
  t2_path = base / "REKONSILIASI_TUGAS2_SAMPEL_N200_R1_R2_ADJUDICATED.csv"
  out_json = Path(sys.argv[2]) if len(sys.argv) > 2 else base / "v364_audit_metrics.json"

  metrics = compute_metrics(t1_path, t2_path)
  out_json.parent.mkdir(parents=True, exist_ok=True)
  out_json.write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
  print(f"Wrote verified v3.6.4 metrics to {out_json}")
  print(json.dumps(metrics["task1_priority_audit"]["irr_pre_adjudication"], indent=2))
  print(json.dumps(metrics["task2_random_sample_audit"]["rates_and_95pct_wilson_ci"], indent=2))


if __name__ == "__main__":
  main()
