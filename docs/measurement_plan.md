# How the rollout is measured

Attendance and content views show who showed up, not whether anything changed in the field. These measures track what merchants actually do.

| Measure | Why | Source | When |
|---|---|---|---|
| Share of merchants on the new agreement, by rep and week | The outcome that matters | CRM agreement status | Weekly |
| Share of annual merchant volume (GMV) on the new agreement | A few large merchants can matter more than many small ones | CRM plus billing | Weekly |
| Gap between reps trained early and later | Shows whether the training itself works, since reps were split into waves at random | Rollout tracker | Week 6 |
| Unsigned volume by main concern | Shows which part of the kit needs work next | CRM notes, tagged weekly | Weekly |
| Merchants with no reply for 10+ business days | The biggest single source of unsigned volume | CRM activity | Weekly |
| Proof points marked stale or unsourced | Keeps field material accurate | `src/check_proof_points.py` | Before each update to the kit |

## Field feedback loop

Reps log questions the kit doesn't answer in the feedback form. Each Friday, enablement groups them, updates the FAQ or objection table, and notes the change in the kit's change log. Repeated questions about the same clause go to Legal for a plain-language answer.
