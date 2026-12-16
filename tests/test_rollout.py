"""Run after src/run_analysis.py."""
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import check_proof_points

RES = ROOT / "results"


def head():
    return pd.read_csv(RES / "headline_numbers.csv", index_col=0)["value"]


def test_waves_are_balanced():
    r = pd.read_csv(ROOT / "data" / "reps.csv")
    assert (r.wave.value_counts() == 20).all()


def test_training_gap_is_positive_and_closes():
    h = head()
    assert h.training_gap_low > 0
    assert (h.wave_a_signed_week12 - h.wave_b_signed_week12) < (h.wave_a_signed_week6 - h.wave_b_signed_week6)


def test_signed_share_never_falls():
    a = pd.read_csv(RES / "adoption_by_week.csv").pivot(index="week", columns="wave", values="share_signed")
    assert (a.diff().fillna(0) >= 0).all().all()


def test_proof_point_check_flags_stale_and_unsourced():
    p = check_proof_points.main()
    assert p.loc[p.source.str.strip() == "", "status"].str.startswith("no source").all()
    assert (p.status.str.startswith("stale")).sum() >= 1


def test_training_trigger_flags_only_untrained_reps():
    t = pd.read_csv(RES / "training_trigger_summary.csv", index_col=0)["value"]
    assert t.trained_reps_flagged == 0
    assert t.untrained_reps_flagged >= 10
    w = pd.read_csv(RES / "weekly_tracker.csv")
    assert (w.worked + w.not_worked == w.open_merchants).all()
