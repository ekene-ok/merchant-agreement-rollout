"""Flags proof points that the field should not use until someone updates them.

Each claim in docs/proof_points.csv needs a source, an owner and a date it was last checked. A claim is flagged
"stale" when it is older than its refresh period on the review date, and "no source" when nobody can point to
where the number comes from. Reps only see claims marked OK.

Run: python src/check_proof_points.py   (review date defaults to the rollout start, 11 January 2027)
"""
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REVIEW_DATE = pd.Timestamp("2027-01-11")


def main(review_date=REVIEW_DATE):
    p = pd.read_csv(ROOT / "docs" / "proof_points.csv", keep_default_na=False)
    p["days_since_validated"] = (review_date - pd.to_datetime(p.last_validated)).dt.days
    p["status"] = "OK"
    p.loc[p.days_since_validated > p.refresh_every_days, "status"] = "stale: ask " + p.owner + " to revalidate"
    p.loc[p.source.str.strip() == "", "status"] = "no source: remove from field material until sourced"
    p.to_csv(ROOT / "results" / "proof_point_review.csv", index=False)
    print(p[["claim", "days_since_validated", "status"]].to_string(index=False))
    return p


if __name__ == "__main__":
    main(pd.Timestamp(sys.argv[1]) if len(sys.argv) > 1 else REVIEW_DATE)
