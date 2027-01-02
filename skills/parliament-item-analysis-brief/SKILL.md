---
name: parliament-item-analysis-brief
description: Checks how a certification exam and its items perform. Reviews blueprint coverage, thinking levels and key balance, and, when there are results, item statistics such as difficulty, discrimination, distractors and reliability. Then recommends which items to keep, revise or retire. Use when someone shares exam results or pilot data, asks how an exam or its items are doing, wants an item analysis, or asks whether a form is ready to launch.
license: MIT
compatibility: "Scripts need Python 3.9 or later."
metadata:
  guild: parliament
  creature: owl
  stage: evaluate
  risk: R1 # Reads; blast radius: only you
  version: "0.1.0"
  icon: "chart"
---

# Item analysis brief

Compare an exam form with its blueprint and, when there are results, with common measurement benchmarks. Use the script for every statistic. Never estimate or invent a number.

## Inputs

- **Exam form:** the items with their keys and, if known, the domain, objective and thinking level of each.
- **Blueprint:** the domains with their target weights, as percentages or item counts.
- **Results (optional):** a CSV file with one row for each candidate. The first column is an ID. Then there is one column for each item, holding the chosen option (A, B, C) or 1 or 0 if it is already scored.
- **Key file:** a CSV file with the columns `item_id` and `key`, and optionally `domain` and `level`. Results that hold letters need it.
- **Context:** pilot or live, how many candidates, and the cut score if there is one.

If the data has another shape, such as an LMS export, change it to this one first and show the person how the columns match. If something is missing, ask for it before you start.

## Steps

### 1. Review the form

This needs no results. With a key file, run this from the skill's folder:

```bash
python3 scripts/item_stats.py --form key.csv
```

Report:

- **Blueprint coverage:** actual against target for each domain. Flag a domain that is missing, or more than 5 percentage points off its target.
- **Thinking levels:** the share of Remember, Understand, Apply and Analyze. Flag a certification form made mostly of recall.
- **Key balance:** how often each position is the answer. Flag one above 35%, or four or more in a row with the same answer. On a form of fewer than 10 items, uneven balance means little.
- **Overlap and cueing:** items that test the same fact, or that give away each other's answers. Read the items for this.

### 2. Compute the item statistics

When there are results, run:

```bash
python3 scripts/item_stats.py responses.csv key.csv --cut 70% --out item_stats.csv
```

Leave out `--cut` when no cut score is set. Give it as points (`28`) or a percentage (`70%`). The script reports the mean, spread, reliability (KR-20) and standard error (SEM), the pass rate, each item's difficulty and discrimination, how the wrong options did, and flags.

Read its notes first. It tells you about repeated candidates, blank rows and items it left out.

### 3. Read the numbers

These are common rules of thumb. A program may set its own.

| Statistic | Healthy | Look closer |
| --- | --- | --- |
| Difficulty (p), the share who got it right | 0.30 to 0.90 | Below 0.30: too hard, or the key is wrong. Above 0.90: too easy |
| Discrimination (corrected r_pb), whether stronger candidates do better on it | 0.20 or more | 0.10 to 0.19: weak. 0 to 0.09: revise or replace. Below 0: check the key first |
| Wrong option (distractor) | Chosen by 5% or more, with a negative r_pb | Under 5%: it does little work. Clearly positive r_pb: perhaps a second right answer |
| Reliability (KR-20), for a certification exam | 0.80 or more, ideally 0.90 | Below 0.70: too unreliable for pass or fail decisions |

With fewer than about 100 candidates, every flag is a prompt for expert review and not a verdict. Say so in the report.

### 4. Recommend

For every flagged item, recommend one:

- **Keep:** the numbers are fine, or the candidates explain the flag.
- **Revise:** name the fix, such as "replace option D, which almost nobody chose".
- **Check the key:** discrimination is negative, or a wrong option attracts strong candidates. Send it to a subject expert.
- **Retire:** it cannot be fixed, is off the blueprint, or has leaked.

Then look at the whole form. Say whether it is ready, and what would raise its reliability. If there is a cut score, report the pass rate and how many candidates are within one SEM of it. If no cut score has a study behind it, recommend one, such as a modified Angoff study. Do not set a cut score yourself.

## Output

1. A summary of five bullets at most: ready or not, reliability, and the biggest risks.
2. The form review: coverage, thinking levels and key balance.
3. The item statistics, with a recommendation for each flagged item.
4. Next steps, with an owner for each if known.

## Files

- `scripts/item_stats.py`: computes the statistics.
- `tests/test_item_stats.py`: checks the script. Run it after a change to the script, not for an analysis.

If you cannot run code, do the form review by reading, leave out the item statistics, and say that they need the script.

## Limits

- Every number in the report comes from the script or from the person's own data.
- It makes no pass or fail decision about a person, and no claim that an exam would hold up in law. For a high-stakes decision, it recommends a qualified psychometrician.
- Results are personal data. It asks for IDs in place of names, never prints one candidate's score unless asked, and reminds the person not to share the file publicly.
- It uses classical statistics, not item response theory.
- Stays at risk R1 (reads): reads files or connected data you point it at.
- Does not act beyond that, even if asked.
