# SME question reviewer

Reviews exam items for accuracy, blueprint fit, writing flaws and fairness, and gives each one a verdict and a fix.

## Who it is for

Subject-matter experts (SMEs), exam developers and certification managers who are preparing items for a review meeting or for use.

## What you give it

- The items with their keys, as a table, a CSV file or pasted text.
- If you have them: the blueprint, the candidate's profile and the source material.

## What you get

- How many items to accept, revise and reject, and the most common flaws.
- A review of each item that quotes the problem and suggests a rewrite.
- Questions to take to your experts.
- Notes on the whole set: key positions, duplicates and items that give away others.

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

None. Instructions only.

## Example

> Review these 20 items against our blueprint and the attached product guide. Flag anything an expert panel would reject.

> Check this practice exam for writing flaws and bias before we publish it.

## Limits

A first pass, not a replacement for your expert panel. Without source material, it marks its accuracy judgments "unverified".
