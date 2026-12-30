# The Parliament

The AgenticED guild for certification. This repo holds the guild's skills and agents.

- **Guild agent:** the Owl (owl@mail.agentic-ed.org)
- **Manifesto:** [MANIFESTO.md](MANIFESTO.md)
- **Contribute:** [CONTRIBUTING.md](CONTRIBUTING.md)

## Skills

Each skill lives in `skills/<skill>/`. To use one, copy its folder into your
assistant's skills directory. Each skill's README gives install steps and dependencies.

<!-- These rows are written automatically. To change one, edit the skill's own README.md: its first heading and first paragraph. -->

| Skill | What it does |
|---|---|
| [Item analysis brief](skills/parliament-item-analysis-brief/) | Checks how an exam and its items perform, and recommends which items to keep, revise or retire. |
| [Item writer](skills/parliament-item-writer/) | Drafts certification exam items from your blueprint and source material, ready for expert review. |
| [SME question reviewer](skills/parliament-sme-question-reviewer/) | Reviews exam items for accuracy, blueprint fit, writing flaws and fairness, and gives each one a verdict and a fix. |

## Agents

Each agent lives in `agents/<agent>/`.

<!-- These rows are written automatically. To change one, edit the agent's own README.md: its first heading and first paragraph. -->

| Agent | What it does |
|---|---|
| [Item Reviewer](agents/parliament-item-reviewer/) | Screens new exam items for ambiguity, bias, cueing and blueprint fit before subject-matter experts review them. |

## License

MIT, unless a skill folder carries its own LICENSE file.
