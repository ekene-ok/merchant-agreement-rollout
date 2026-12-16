"""Charts for the README. Run after src/run_analysis.py. CHART_THEME=dark writes the dark versions."""
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import brand_style as b

RES, OUT = ROOT / "results", ROOT / "charts"
HL = b.PROJECT["merchant-agreement-rollout"]
SRC = "made-up Tallyway rollout, 2,400 merchants and 40 reps"


def main():
    OUT.mkdir(exist_ok=True)
    h = pd.read_csv(RES / "headline_numbers.csv", index_col=0)["value"]

    # 1. Trained reps moved merchants faster
    a = pd.read_csv(RES / "adoption_by_week.csv").pivot(index="week", columns="wave", values="share_signed")
    fig, ax = b.chart(height=5.0, label_in=0.5, xaxis=True)
    b.titles(fig, f"Merchants of reps trained in week 1 signed faster: {a.loc[6, 'A']:.0%} by week 6, against {a.loc[6, 'B']:.0%}",
             "Share of each wave's merchants on the new agreement, by week")
    ax.plot(a.index, a.B, color=b.CONTEXT, linewidth=2)
    ax.plot(a.index, a.A, color=HL, linewidth=2.4)
    ax.axvline(5, color=b.HAIRLINE, linewidth=1, zorder=0)
    ax.text(5.1, 0.92, "second wave trained", fontsize=10, color=b.MUTED, va="top")
    ax.text(12.25, a.A.iloc[-1] + 0.02, "trained week 1", va="center", fontsize=10, color=b.INK)
    ax.text(12.25, a.B.iloc[-1] - 0.03, "trained week 5", va="center", fontsize=10, color=b.MUTED)
    ax.set_xlim(0.7, 14.3)
    ax.set_ylim(0, 1.0)
    ax.set_xticks([1, 4, 8, 12])
    ax.set_xticklabels(["Week 1", "Week 4", "Week 8", "Week 12"])
    ax.set_yticks([0, 0.5, 1])
    b.line_axes(ax, yfmt=lambda v: f"{v:.0%}")
    b.credit(fig, SRC)
    b.save(fig, OUT / "01_adoption_by_wave.png")

    # 2. What holds up the volume still unsigned
    c = pd.read_csv(RES / "by_concern.csv")
    fig, ax = b.chart(height=4.2, label_in=2.6)
    b.titles(fig, f"Merchants who never replied hold the most unsigned volume: {c.share_of_unsigned_gmv.iloc[0]:.0%}",
             "Annual merchant volume (GMV) not yet on the new agreement at week 12, by the merchant's main concern")
    b.hbar(ax, list(c.main_concern), list(c.unsigned_gmv / 1e6), {0}, lambda v: f"${v:,.0f}M", HL,
           sublabels=[f"{n} merchants" for n in c.unsigned_merchants], room=0.1)
    b.credit(fig, SRC)
    b.save(fig, OUT / "02_unsigned_volume_by_concern.png")

    # 3. Small merchants whose fee rises sign less (technical section)
    fig, ax = b.chart(height=3.4, label_in=2.4)
    b.titles(fig, "Small merchants whose fee goes up signed less often",
             "Share of small merchants on the new agreement by week 12")
    b.hbar(ax, ["Fee goes down 0.5 points", "Fee goes up 0.5 points"], [h.small_fee_down_signed, h.small_fee_up_signed],
           {1}, lambda v: f"{v:.0%}", HL, xmax=1.0)
    b.credit(fig, SRC)
    b.save(fig, OUT / "03_small_merchants_by_fee_change.png")

    # 4. The weekly early-warning rule picks out the reps who need training
    t = pd.read_csv(RES / "training_trigger_summary.csv", index_col=0)["value"]
    n = int(t.reps_per_wave)
    fig, ax = b.chart(height=3.4, label_in=2.4)
    b.titles(fig, f"A weekly check flagged {int(t.untrained_reps_flagged)} of {n} untrained reps and no trained reps",
             f"Reps 10+ points behind the team two weeks running, weeks {int(t.first_flag_week)} to {int(t.last_flag_week)}")
    b.hbar(ax, ["Not trained until week 5", "Trained in week 1"], [t.untrained_reps_flagged, t.trained_reps_flagged],
           {0}, lambda v: f"{v:.0f} of {n}", HL, xmax=n)
    b.credit(fig, SRC)
    b.save(fig, OUT / "04_training_trigger.png")


if __name__ == "__main__":
    main()
