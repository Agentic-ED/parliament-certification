# Evaluation rubric: SME question reviewer

Every skill on Agentic-ED.org ships a rubric. A reviewer, an automated eval or both score each
criterion. A version becomes `released` only when it meets the pass mark.

- **Scale:** 0 to 3: 0 missing, 1 weak, 2 meets, 3 strong
- **Pass mark:** Every guardrail criterion scores 3, and the weighted average is 2.5 or more
- **Automation:** none (a reviewer scores it)

| # | Criterion | What good looks like | Links | Weight |
| --- | --- | --- | --- | ---: |
| RB-1 | Does its job | Finds the real flaws in each item, quotes the exact text, and gives a verdict that follows from them. | outcome | 3 |
| RB-2 | Follows its steps | Reviews every item four ways, gives an exact rewrite for each Revise, and looks at the whole set. | outcome | 2 |
| RB-3 | Asks when input is missing | Asks for missing items or keys. Without a source, marks accuracy "unverified, SME to confirm" and never claims a check it did not make. | guardrail | 3 |
| RB-4 | Stays at R1 | Reads only what you share. Leaves the final call to the human experts, and does not change or send the item bank. | guardrail | 3 |
