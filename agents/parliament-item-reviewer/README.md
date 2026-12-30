# Item Reviewer

Screens new exam items for ambiguity, bias, cueing and blueprint fit before subject-matter experts review them.

This folder is an agent blueprint from The Parliament on Agentic-ED.org: design files a person can read and review.
Nothing in it installs or runs anything.

## What is in this folder

- `agent-blueprint.yaml`: the agent, in ontology terms
- `IDENTITY.md`: the agent's instructions
- `README.md`: what is in the folder, and how to use it
- `organizational-readiness.md`: who to talk to, and why
- `evaluation-plan.md`: guardrails, approval points and the rubric
- `evals/rubric.md`: the rubric a reviewer scores
- `evals/cases.yaml`: optional test prompts
- `evals/files/`: made-up sample items for the test prompts
- `architecture.md`: optional technical design
- `local-experimentation.md`: optional, for macOS, Linux or Windows
- `CHANGELOG.md`: what changed, newest first
- `LICENSE`: the MIT license

## How to use it

1. Read `IDENTITY.md`. It says what the agent is for, what it uses and where it stops.
2. Hold the conversations in `organizational-readiness.md` where you work, before anyone builds it. Your organization decides; Agentic-ED.org cannot approve anything for it.
3. Build it on the platform you choose. `agent-blueprint.yaml` names the skills and subagents it needs.
4. Score what you built against `evals/rubric.md`. `evaluation-plan.md` lists the guardrails and where a person approves.

## Target platform

Not chosen yet.

A target platform is the tool this design is meant to be built with. It is never a lock-in: you can build this design anywhere.
For some target platforms Agentic-ED.org has a guide and a starter project. They are made on request and are never part of this folder: see agentic-ed.org/platforms.

## License

MIT. Use it, change it and share it.
