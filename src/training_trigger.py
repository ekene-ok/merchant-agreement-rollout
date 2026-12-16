"""Early-warning rule: which reps need training or coaching, and on what.

Rep rule: each week, take the share of a rep's merchants that have at least opened the agreement (reviewed or further).
Flag a rep when that share sits 10 or more points below the team median two weeks running.
Topic rule: each week, share of stalled merchants (open but no move that week) by main concern, to choose the training topic.

Run after src/run_analysis.py: python src/training_trigger.py
"""
from pathlib import Path
import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, RES = ROOT / "data", ROOT / "results"
GAP, RUN = 0.10, 2


def main():
    con = duckdb.connect()
    for t in ("reps", "merchants", "weekly_status"):
        con.execute(f"CREATE TABLE {t} AS SELECT * FROM read_csv_auto('{DATA / (t + '.csv')}')")
    d = con.execute("""SELECT s.week, m.rep, r.wave, r.trained_week,
                              avg((s.stage IN ('Reviewed', 'Questions or legal review', 'Signed'))::INT) AS opened
                       FROM weekly_status s JOIN merchants m USING (merchant) JOIN reps r USING (rep)
                       WHERE s.week >= 2 GROUP BY ALL""").df().sort_values(["rep", "week"])
    d["below_median_pts"] = (d.opened - d.groupby("week").opened.transform("median")) * 100
    d["low"] = d.below_median_pts <= -GAP * 100
    d["flag"] = d.low & d.groupby("rep").low.shift(1, fill_value=False)
    d["trained_yet"] = d.week >= d.trained_week
    first = d[d.flag].groupby("rep").week.min().rename("first_flag_week")
    reps = d.drop_duplicates("rep")[["rep", "wave", "trained_week"]].set_index("rep").join(first).reset_index()
    reps.sort_values(["first_flag_week", "rep"]).to_csv(RES / "training_trigger_by_rep.csv", index=False)

    flagged = d[d.flag]
    summary = {
        "untrained_reps_flagged": int(reps[reps.wave == "B"].first_flag_week.notna().sum()),
        "trained_reps_flagged": int(reps[reps.wave == "A"].first_flag_week.notna().sum()),
        "reps_per_wave": int((reps.wave == "A").sum()),
        "first_flag_week": int(flagged.week.min()),
        "last_flag_week": int(flagged.week.max()),
        "flags_before_training": int((~flagged.trained_yet).sum()),
        "flags_after_training": int(flagged.trained_yet.sum()),
    }
    topics = con.execute("""WITH s AS (SELECT *, lag(stage) OVER (PARTITION BY merchant ORDER BY week) AS prev FROM weekly_status)
                            SELECT week, main_concern, count(*) AS stalled
                            FROM s JOIN merchants USING (merchant)
                            WHERE prev NOT IN ('Not sent', 'Signed') AND stage = prev GROUP BY ALL""").df()
    topics["share_of_stalled"] = (topics.stalled / topics.groupby("week").stalled.transform("sum")).round(3)
    topics.sort_values(["week", "stalled"], ascending=[True, False]).to_csv(RES / "stalled_by_concern_by_week.csv", index=False)
    nr = topics[topics.main_concern == "No response"].set_index("week").share_of_stalled
    summary.update({"no_response_share_stalled_week2": float(nr.loc[2]), "no_response_share_stalled_week12": float(nr.loc[12])})
    pd.Series(summary).to_csv(RES / "training_trigger_summary.csv", header=["value"])
    print(pd.Series(summary).to_string())


if __name__ == "__main__":
    main()
