"""Runs the rollout analysis in order and writes the headline numbers.

1. src/generate_data.py      made-up rollout data (if missing)
2. sql/*.sql                 adoption by week and wave, stalls, concerns, fee changes, rep progress (DuckDB)
3. training effect           gap in share signed between reps trained in week 1 and week 5, with a bootstrap
                             that resamples whole reps (merchants of one rep move together)
4. src/check_proof_points.py flags proof points that are stale or have no source

Run: python src/run_analysis.py
"""
from pathlib import Path
import sys
import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, SQL, RES = ROOT / "data", ROOT / "sql", ROOT / "results"
sys.path.insert(0, str(ROOT / "src"))
import generate_data, check_proof_points

SEED, BOOT, GAP_WEEK = 11, 2000, 6


def training_gap(con):
    d = con.execute(f"""SELECT r.rep, r.wave, (s.stage = 'Signed')::INT AS signed
                        FROM weekly_status s JOIN merchants m USING (merchant) JOIN reps r USING (rep)
                        WHERE s.week = {GAP_WEEK}""").df()
    by_rep = d.groupby(["rep", "wave"]).signed.agg(["sum", "size"]).reset_index()
    def gap(t):
        a, b = t[t.wave == "A"], t[t.wave == "B"]
        return a["sum"].sum() / a["size"].sum() - b["sum"].sum() / b["size"].sum()
    rng = np.random.default_rng(SEED)
    a, b = by_rep[by_rep.wave == "A"], by_rep[by_rep.wave == "B"]
    boots = [gap(pd.concat([a.sample(len(a), replace=True, random_state=rng.integers(1e9)),
                            b.sample(len(b), replace=True, random_state=rng.integers(1e9))])) for _ in range(BOOT)]
    return gap(by_rep), np.quantile(boots, 0.025), np.quantile(boots, 0.975)


def main():
    RES.mkdir(exist_ok=True)
    if not (DATA / "weekly_status.csv").exists():
        generate_data.main()
    con = duckdb.connect()
    for t in ("reps", "merchants", "weekly_status"):
        con.execute(f"CREATE TABLE {t} AS SELECT * FROM read_csv_auto('{DATA / (t + '.csv')}')")
    out = {}
    for f in sorted(SQL.glob("*.sql")):
        stem = f.stem.split("_", 1)[1]
        out[stem] = con.execute(f.read_text()).df()
        out[stem].to_csv(RES / f"{stem}.csv", index=False)
    gap, lo, hi = training_gap(con)
    pp = check_proof_points.main()

    a = out["adoption_by_week"].pivot(index="week", columns="wave", values="share_signed")
    c = out["by_concern"].set_index("main_concern")
    fee = out["by_fee_change"]
    small = fee[fee.tier == "Small"].set_index("fee_change_pts").share_signed
    head = {
        "merchants": 2400, "reps": 40,
        "signed_week12_share": float(con.execute("SELECT avg((stage='Signed')::INT) FROM weekly_status WHERE week=12").fetchone()[0].__round__(3)),
        "wave_a_signed_week6": float(a.loc[GAP_WEEK, "A"]), "wave_b_signed_week6": float(a.loc[GAP_WEEK, "B"]),
        "training_gap_week6_points": round(gap * 100, 1), "training_gap_low": round(lo * 100, 1), "training_gap_high": round(hi * 100, 1),
        "wave_a_signed_week12": float(a.loc[12, "A"]), "wave_b_signed_week12": float(a.loc[12, "B"]),
        "unsigned_gmv_week12": float(c.unsigned_gmv.sum()),
        "no_response_share_of_unsigned_gmv": float(c.loc["No response", "share_of_unsigned_gmv"]),
        "dispute_terms_share_of_unsigned_gmv": float(c.loc["Dispute terms", "share_of_unsigned_gmv"]),
        "dispute_terms_unsigned_merchants": int(c.loc["Dispute terms", "unsigned_merchants"]),
        "small_fee_up_signed": float(small.loc[0.5]), "small_fee_down_signed": float(small.loc[-0.5]),
        "proof_points_flagged": int((pp.status != "OK").sum()),
    }
    pd.Series(head).to_csv(RES / "headline_numbers.csv", header=["value"])
    print(pd.Series(head).to_string())


if __name__ == "__main__":
    main()
