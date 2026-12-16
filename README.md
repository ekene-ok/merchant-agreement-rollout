# How do you get 2,400 merchants onto a new agreement, and know the training worked?

**In one line:** reps trained first got 25% of their merchants signed by week 6, against 13% for reps trained four weeks later. By week 12, the biggest block was merchants who never replied.

Tallyway is a made-up pay-over-time company. It is moving its 2,400 existing merchants to a new agreement with new pricing, optional 0% promotions and new dispute terms. Some merchants pay less and some pay more. This project is the kit a sales enablement lead would build for the rollout. It includes a field brief, talk tracks, objection handling, a plain-language guide to the agreement and a readiness checklist. It also measures whether the kit worked. The data is made up.

## What I found

- **Training made a real difference.** The 40 reps were split at random into two groups, trained four weeks apart. By week 6, the first group had 25% of merchants signed, against 13% for the second. The gap shrank once the second group was trained
- **Most unsigned volume came from silence.** At week 12, merchants who never replied held 40% of the unsigned volume. Merchants worried about dispute terms held another 32%, though there were only 48 of them, because they are large
- **Pricing changes speed.** Small merchants whose fee went down signed 93% of the time by week 12. Those whose fee went up signed 83% of the time
- **A simple weekly check spots who needs training.** A tracker of which merchants each rep worked that week flagged 12 of the 20 reps not yet trained, starting in week 4, and none of the 20 trained reps. It also shows why merchants stall: silence grew from 29% of stalled merchants in week 2 to 39% by week 12
- **Some sales claims were out of date.** Of 8 claims reps use with merchants, 3 were past their review date and 1 had no source. They come out of field material until someone checks them

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/01_adoption_by_wave_dark.png">
  <img alt="Merchants of reps trained in week 1 signed faster: 25% by week 6, against 13%" src="charts/01_adoption_by_wave.png">
</picture>

**How to read it:** each line is one group of reps. The coloured line was trained in week 1, and the grey line in week 5. The space between them is what the training added.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/02_unsigned_volume_by_concern_dark.png">
  <img alt="Merchants who never replied hold the most unsigned volume: 40%" src="charts/02_unsigned_volume_by_concern.png">
</picture>

**How to read it:** each bar is the yearly sales volume of merchants still not signed at week 12, grouped by their main concern.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/04_training_trigger_dark.png">
  <img alt="A weekly check flagged 12 of 20 untrained reps and no trained reps" src="charts/04_training_trigger.png">
</picture>

**How to read it:** a rep is flagged when the share of their merchants who have opened the agreement sits 10 or more points behind the team two weeks running. Every flag landed on a rep who had not been trained yet.

## What I'd do

1. **Train every rep before agreements go out,** since waiting four weeks cost about 12 points of signed merchants at week 6
2. **Treat silence as the top problem.** Set a 10-day follow-up rule, and bring in executive sponsors after two unanswered follow-ups
3. **Give the largest merchants a Legal call early,** before their own lawyers slow things down
4. **Review the worked list every Monday.** When a rep is flagged two weeks running, book training or coaching that week, and pick the topic from the top reason merchants are stalling

## Why it matters

The merchants still unsigned at week 12 sell about $775M a year through Tallyway. Every week they stay on the old agreement delays the new pricing and the new promotions.

## Words used here

- **Merchant agreement:** the contract between Tallyway and a store that offers its payment option
- **Volume (GMV):** the total value of orders a merchant processes through Tallyway in a year
- **Enablement:** the training and material that help sales and client teams do their jobs
- **Proof point:** a number reps quote to merchants, like "28% higher order value"

<details>
<summary><b>The full analysis: method, detail and how to run it</b> (for technical readers)</summary>

### The enablement kit

| File | What it is |
|---|---|
| [docs/field_brief.md](docs/field_brief.md) | One page for reps: what's changing, why, what to do, what good looks like |
| [docs/talk_tracks.md](docs/talk_tracks.md) | Talk tracks for merchants whose fee falls or rises, and for new merchants, plus what not to say |
| [docs/objection_handling.md](docs/objection_handling.md) | Concerns ordered by unsigned volume, with responses and when to escalate |
| [docs/agreement_faq.md](docs/agreement_faq.md) | Each agreement section in plain language, with what reps can and can't say |
| [docs/readiness_checklist.md](docs/readiness_checklist.md) | What a rep completes before calls, and a five-question check |
| [docs/measurement_plan.md](docs/measurement_plan.md) | The measures, their sources, and the weekly field feedback loop |
| [docs/proof_points.csv](docs/proof_points.csv) | Every claim reps use, with source, owner and last review date |

### Method

1. `src/generate_data.py` builds 2,400 merchants and 40 reps. Reps are split at random into wave A (trained week 1) and wave B (trained week 5). Each week an unsigned merchant may move one stage: sent, reviewed, questions or legal review, signed. Planted effects: training speeds every stage, a fee increase slows the later stages, enterprise merchants spend longer in legal review, and merchants who don't respond move slowest
2. `sql/` (DuckDB) works out adoption by week and wave, stalls by stage and concern, signing by fee change, and each rep's progress at week 8
3. `src/run_analysis.py` measures the gap between waves at week 6, with a 2,000-sample bootstrap that resamples whole reps, since one rep's merchants move together
4. `src/check_proof_points.py` flags any claim past its refresh period or without a source, on the rollout start date
5. `sql/06_weekly_tracker.sql` builds the weekly worked list, and `src/training_trigger.py` applies the early-warning rule

### Weekly worked list and training trigger

Each Monday, every rep's open merchants (sent but not signed) fall into two groups: **worked** (moved at least one stage that week) and **not worked**, with the most common concern among the not-worked ones as the reason. That is `results/weekly_tracker.csv`, one row per rep per week:

| Column | Meaning |
|---|---|
| open_merchants | merchants sent the agreement and not yet signed at the start of the week |
| worked / not_worked | of those, how many moved a stage that week, and how many did not |
| share_worked | worked as a share of open merchants |
| top_reason_not_worked | the most common main concern among merchants that did not move |

**Rep rule:** flag a rep when the share of their merchants who have at least opened the agreement is 10 or more points below the team median two weeks running. Two weeks, so one slow week doesn't trigger training. Opened is used instead of signed because it moves first: signing lags by weeks, so a rule on signed share flagged nobody until week 5.

| Measure | Result |
|---|---|
| Reps not trained until week 5 flagged | 12 of 20 |
| Reps trained in week 1 flagged | 0 of 20 |
| Flagged reps by week | 6 in week 4, 11 in week 5, 4 in week 6, none after |
| No response, share of stalled merchants | 29% in week 2, 39% in week 12 |

Flags stop after week 6, about a week after the second wave's training, as their merchants caught up. In a live rollout the flag would book the training instead of waiting for a fixed date. The topic rule (`results/stalled_by_concern_by_week.csv`) says what to train on: by the end, silence is the largest reason merchants stall, so follow-up practice matters more than more pricing detail.

### Results

| Measure | Result |
|---|---|
| Signed by week 6, wave A against wave B | 24.9% against 13.3% |
| Gap at week 6 | 11.6 points (95% interval 8.1 to 15.0) |
| Signed by week 12, wave A against wave B | 87.2% against 84.0% |
| Signed by week 12, all merchants | 85.6% |
| Unsigned volume at week 12 | $775M a year |

| Main concern | Unsigned merchants | Unsigned volume | Share of unsigned volume | Signed by week 12 |
|---|---|---|---|---|
| No response | 137 | $310M | 40% | 78% |
| Dispute terms | 48 | $246M | 32% | 90% |
| Fee goes up | 122 | $110M | 14% | 86% |
| Cost of funding promotions | 38 | $108M | 14% | 91% |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/03_small_merchants_by_fee_change_dark.png">
  <img alt="Small merchants whose fee goes up signed less often" src="charts/03_small_merchants_by_fee_change.png">
</picture>

Proof-point review on 11 January 2027 (`results/proof_point_review.csv`): 4 claims OK, 3 stale (promotion take-up, legal review time, repeat purchase rate) and 1 with no source (merchant satisfaction).

### What would change the answer

- **Training effect size:** it is planted here. With real data, the random split by rep is what makes the gap a fair estimate of the training's effect
- **Concern tags:** real CRM notes are messy. Tagging each stalled merchant with one main concern each week takes discipline from reps and managers
- **Rep quality:** a few strong or weak reps can sway a wave. The bootstrap resamples whole reps to account for that

### How to run it

```bash
pip install -r requirements.txt
python src/run_analysis.py     # data, queries, training gap, proof-point review, headline numbers
python src/training_trigger.py # weekly worked list and early-warning rule
python src/make_charts.py      # charts; CHART_THEME=dark for dark versions
pytest -q tests                # 5 tests
```

### Repo contents

- `docs/` the enablement kit and proof-point register
- `src/` data, analysis, proof-point check, training trigger, charts
- `sql/` adoption, stalls, concerns, fee changes, rep progress, weekly worked list
- `results/` every table the README quotes
- `tests/` balance of the rep split, the training gap, adoption over time, the proof-point check, the training trigger

### Limitations

- Made-up company, merchants and agreement terms; real agreements and pricing are more complex
- Twelve weeks only; it doesn't show whether merchants who signed late are less satisfied later
- The kit is written for one rollout; a real team would adapt it per market and language

### Tools used

Python, pandas, DuckDB SQL, matplotlib, pytest

</details>
