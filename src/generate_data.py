"""Made-up rollout data for Tallyway, a fictional pay-over-time company.

Tallyway is moving 2,400 existing merchants to a new merchant agreement over 12 weeks (from 11 January 2027).
The new agreement changes pricing from a flat merchant fee to volume tiers, adds merchant-funded 0% promotions,
and updates dispute terms. Some merchants pay less under the new pricing and some pay more.

40 Client Success reps each own about 60 merchants. To measure whether training works, reps are randomly split
into two waves: wave A is trained in week 1 and wave B in week 5. Before training, a rep still sends the agreement
but answers questions less well, so merchants move more slowly.

Each week an unsigned merchant may move one stage: sent > reviewed > questions or legal review > signed.
Planted effects the analysis should find:
- trained reps move merchants faster
- merchants whose fee rises sign more slowly, and enterprise merchants spend longer in legal review
- the reasons merchants stall differ: fee increase, dispute terms, promotion funding cost, or no response

Writes data/reps.csv, data/merchants.csv and data/weekly_status.csv. Run: python src/generate_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEED, REPS, MERCHANTS, WEEKS = 2027, 40, 2400, 12
START = pd.Timestamp("2027-01-11")
STAGES = ["Not sent", "Sent", "Reviewed", "Questions or legal review", "Signed"]


def main():
    rng = np.random.default_rng(SEED)
    DATA.mkdir(exist_ok=True)
    reps = pd.DataFrame({"rep": [f"R{i:02d}" for i in range(1, REPS + 1)]})
    reps["wave"] = rng.permutation(np.r_[["A"] * (REPS // 2), ["B"] * (REPS // 2)])
    reps["trained_week"] = np.where(reps.wave == "A", 1, 5)

    tier = rng.choice(["Small", "Mid-market", "Enterprise"], MERCHANTS, p=[0.60, 0.30, 0.10])
    gmv = np.where(tier == "Small", rng.lognormal(np.log(250_000), 0.6, MERCHANTS),
                   np.where(tier == "Mid-market", rng.lognormal(np.log(2_000_000), 0.5, MERCHANTS),
                            rng.lognormal(np.log(15_000_000), 0.5, MERCHANTS))).round(-3)
    old_fee = np.full(MERCHANTS, 5.99)
    new_fee = np.select([gmv < 500_000, gmv < 5_000_000], [6.49, 5.49], 4.99)
    m = pd.DataFrame({"merchant": [f"M{i:04d}" for i in range(1, MERCHANTS + 1)],
                      "rep": rng.choice(reps.rep, MERCHANTS), "tier": tier, "annual_gmv": gmv,
                      "old_fee_pct": old_fee, "new_fee_pct": new_fee})
    m["fee_change_pts"] = (m.new_fee_pct - m.old_fee_pct).round(2)
    m["uses_promotions"] = rng.random(MERCHANTS) < np.where(tier == "Small", 0.25, 0.55)
    m = m.merge(reps, on="rep")

    # Stall reason if a merchant gets stuck: depends on what the change means for them
    w = np.c_[np.where(m.fee_change_pts > 0, 3.0, 0.4),            # fee increase
              np.where(m.tier == "Enterprise", 2.5, 0.6),           # dispute terms (legal review)
              np.where(m.uses_promotions, 1.5, 0.3),                # promotion funding cost
              np.full(len(m), 1.0)]                                 # no response
    w = w / w.sum(1, keepdims=True)
    reasons = np.array(["Fee goes up", "Dispute terms", "Cost of funding promotions", "No response"])
    m["main_concern"] = [reasons[rng.choice(4, p=p)] for p in w]

    rows, stage = [], np.zeros(len(m), int)
    send_week = rng.integers(1, 4, len(m))                            # agreements go out over the first 3 weeks
    for week in range(1, WEEKS + 1):
        trained = week >= m.trained_week.to_numpy()
        for i in range(len(m)):
            s = stage[i]
            if s == 0:
                if week >= send_week[i]:
                    stage[i] = 1
            elif s < 4:
                p = 0.30 + 0.20 * trained[i]                          # trained reps answer questions better
                if s >= 2:
                    p -= 0.10 * (m.fee_change_pts[i] > 0)
                    p -= 0.12 * (m.tier[i] == "Enterprise") * (s == 3)
                    p -= 0.08 * (m.main_concern[i] == "No response")
                if rng.random() < max(p, 0.03):
                    stage[i] = s + 1
            rows.append((week, m.merchant[i], STAGES[stage[i]]))
    status = pd.DataFrame(rows, columns=["week", "merchant", "stage"])
    status["week_start"] = (START + pd.to_timedelta((status.week - 1) * 7, unit="D")).dt.strftime("%Y-%m-%d")

    reps.to_csv(DATA / "reps.csv", index=False)
    m.drop(columns=["wave", "trained_week"]).to_csv(DATA / "merchants.csv", index=False)
    status.to_csv(DATA / "weekly_status.csv", index=False)
    final = status[status.week == WEEKS].stage.value_counts()
    print(f"{len(m):,} merchants, {REPS} reps; signed by week {WEEKS}: {final.get('Signed', 0):,}")


if __name__ == "__main__":
    main()
