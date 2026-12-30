# Organizational readiness: Item Reviewer

Who to talk to before anyone builds this where you work. Agentic-ED.org cannot approve anything for your employer.
This is not legal advice or a security review.

This file lists the conversations only. Who owns each decision where you work, what was decided and any notes
stay inside your organization. They are never written in a public blueprint.

## Questions to answer first

- Does it use sensitive or personal data?
- Does it affect employees or customers?
- Does it act outside the team?
- Does it connect to company systems?
- Where would it run?
- Does it remember things between sessions?

## Conversations to hold

| Talk to | Decision or question | When it applies |
| --- | --- | --- |
| Process owner | What is in scope, and how do we measure success? | Every agent |
| Information security | Which systems may it read, and with what credentials? | It connects to company systems |
| IT and enterprise architecture | Which tools and identity are approved here? | It connects to company systems, or needs a place to run |
| Data governance and privacy | Which data may it use, and how long is it kept? | It uses sensitive or personal data, or remembers between sessions |
| Legal and compliance | Which laws, contracts or policies cover what it does? | It affects employees or customers, or acts outside the team |
| HR and people operations | How does it change the work or the records of employees? | It affects employees |
| AI governance and model risk | Which models are allowed, and who reviews how it behaves? | Every agent, where this function exists |
| Operations and support | Who watches it, and how is it rolled back? | It runs on a schedule or without someone watching |
| Accessibility and procurement | Can everyone use what it makes, and what must be bought or agreed first? | It makes things people read, or needs a paid tool |

Functions, not departments: your organization decides who actually decides.
