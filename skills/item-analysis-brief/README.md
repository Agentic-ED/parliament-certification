# Item analysis brief

Checks how an exam and its items perform, and recommends which items to keep, revise or retire.

## Who it is for

Certification managers, psychometricians and exam developers who are looking at pilot results or a live exam.

## What you give it

- The exam form with its keys, and the domain and thinking level of each item if you have them.
- The blueprint with its target weights.
- If you have results: a CSV file with a row for each candidate (an ID, then an answer for each item) and a key file with the columns `item_id`, `key`, `domain` and `level`.

## What you get

- A summary: ready or not, and the biggest risks.
- Coverage against the blueprint, thinking levels and key balance.
- Item statistics computed by the script, with a recommendation for each flagged item.

## Video

_Recorded at the weekly skills.md Workshop. Link goes here._

## Install

Copy this folder into your assistant's skills directory.

| Assistant | Where it goes |
| --- | --- |
| Claude | Customize > Skills > upload the zip, or `~/.claude/skills/` |
| ChatGPT | Plugins > Skills > upload the zip |
| Gemini | Settings > Skills > upload the zip |
| GitHub Copilot | `.github/skills/` in your repo |
| Grok | `~/.grok/skills/` |
| Other tools that read Agent Skills | Often `.agents/skills/` in your project, or `~/.agents/skills/` |

## Dependencies

- Python 3.9 or later, nothing else to install, for `scripts/item_stats.py`

## Example

> Here are the pilot results for our Associate exam (240 candidates) and the blueprint. Which items should we fix before launch?

> Compare this 60-item form with our blueprint. We have no results yet.

## Run the analysis yourself

From this folder, with the made-up sample data:

```bash
python3 scripts/item_stats.py evals/files/responses.csv evals/files/key.csv --cut 70%
```

Add `-h` to see every option. To test the script after a change: `python3 -m unittest discover tests`.

## Limits

It uses classical statistics and common rules of thumb. Below about 100 candidates, the numbers are signals only. It never sets a cut score.
