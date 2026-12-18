# The Parliament

The AgenticED guild for certification. This repo holds the guild's skills and agents.

- **Guild agent:** the Owl (owl@mail.agentic-ed.org)
- **Manifesto:** [MANIFESTO.md](MANIFESTO.md)
- **Contribute:** [CONTRIBUTING.md](CONTRIBUTING.md)

## Skills

Each skill lives in `skills/<skill>/`. To use one, copy its folder into your
assistant's skills directory. Each skill's README gives install steps and dependencies.

| Skill | What it does |
|---|---|
| [Item analysis brief](skills/item-analysis-brief/) | Checks an exam form against its blueprint, reads its results and says which items to keep, revise or retire. |
| [Item writer](skills/item-writer/) | Drafts certification exam items from your blueprint and source material, ready for expert review. |
| [SME question reviewer](skills/sme-question-reviewer/) | Reviews exam items for accuracy, blueprint fit, writing flaws and fairness, and gives each one a verdict and a fix. |

## Agents

Each agent lives in `agents/<agent>/`.

| Agent | What it does |
|---|---|
| [Item Reviewer](agents/item-reviewer/) | Screens new exam items for ambiguity, bias, cueing and blueprint fit before subject-matter experts review them. |

## License

MIT, unless a skill folder carries its own LICENSE file.
