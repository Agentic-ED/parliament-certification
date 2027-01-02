---
name: parliament-item-writer
description: Drafts certification exam items (multiple choice, multiple response and scenario-based) from an exam blueprint, a job-task analysis or source material, with keys, rationales, thinking levels and source references. Use when someone asks to write exam questions, build or expand an item bank, create practice or certification test items, or turn a blueprint or objectives into questions.
license: MIT
metadata:
  guild: parliament
  creature: owl
  stage: generate
  risk: R1 # Reads; blast radius: only you
  version: "0.1.0"
  icon: "quill"
---

# Item writer

Draft exam items that match the blueprint and are ready for expert review. Follow accepted item-writing guidelines. A draft is never final: a subject-matter expert (SME) reviews every item before it is used.

## Inputs

- **Blueprint or objectives:** the domains, the objectives or tasks, and the target weights or item counts. If there are none, offer to draft a provisional set from the source material, and have it confirmed first.
- **Source material:** the documents, product guides, standards or expert notes the items rest on.
- **Candidate profile:** the minimally qualified candidate, the person who only just deserves to pass. Ask for their role and experience.
- **Item types and count:** unless told otherwise, multiple choice with four options and one answer.
- **Output format:** unless told otherwise, a Markdown table. Offer CSV for import into an exam platform or LMS.

Ask only for what is missing, in one message, before you start.

## Steps

### 1. Plan before writing

Show a short plan: each objective, how many items, and the thinking level (Remember, Understand, Apply or Analyze). For certification, lean toward Apply and Analyze unless the blueprint says otherwise. Have the plan confirmed, then write.

### 2. Write each stem

- Pose one clear problem. A candidate could answer it with the options covered.
- In a scenario, give only the details needed, in a realistic role and setting. No trick wording.
- Ask for what is right. If you cannot avoid a negative, write it in capitals (NOT, EXCEPT).
- Leave out filler and clues to the answer. Do not ask "Which of the following is true?"

### 3. Write the options

- One option is clearly correct. For multiple response, the stated number are: say "Choose TWO."
- Wrong options are plausible: common misconceptions, or errors a less qualified candidate would make.
- If the source gives only two plausible wrong options, write three options and say so. Do not add a filler that nobody would choose.
- Options match in content, grammar and length. The key is not the longest or most detailed.
- No word in the stem points to an option. If the stem says "longer", the key does not.
- No "all of the above", "none of the above" or "both A and C".
- Put options in a logical order: by number, alphabet or sequence. Across the set, spread the key evenly over the positions.

### 4. Add the details

Give each item an ID, domain, objective, thinking level, key, rationale, source reference (document and section or page) and any question for the SME. The rationale says why the key is right and why each other option is wrong. If the person did not give a domain, objective number or page, write "not given". Do not make one up.

### 5. Check, then report

Check each item and fix what fails:

- [ ] It maps to exactly one objective, at the planned thinking level.
- [ ] The cited source supports the key, and no second answer can be defended.
- [ ] Its stem does not answer another item, or repeat a word that only its own key uses.
- [ ] It has no cultural, regional or gender bias and no idioms, and uses plain international English.
- [ ] It will not go out of date soon (screen labels, version numbers), unless the exam covers that version.

Then report coverage against the blueprint, and how often each position is the key.

## Output

A table with these columns. CSV uses the same ones. In Markdown, use `<br>` for a line break inside a cell.

```
| ID | Domain | Objective | Level | Stem | A | B | C | D | Key | Rationale | Source | SME notes |
```

After it, a short summary: coverage against the blueprint, key positions, and the items that need an expert's input.

## Example

**Request:** "Write an Apply-level item for objective 2.3, 'Configure role-based access', from the attached admin guide."

| ID | Domain | Objective | Level | Stem | A | B | C | D | Key | Rationale | Source | SME notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ADM-2.3-001 | 2 Security | 2.3 | Apply | A contractor must be able to read project reports, but not change them or copy them out of the system. Which role should the administrator assign? | Contributor | Guest | Owner | Publisher | B | A Guest can open reports and nothing else (4.2). A Contributor can change them, a Publisher can export them, and an Owner can do both. | Admin guide, section 4.2, page 31 | Confirm that a Guest cannot export in version 5. |

## Limits

- It never invents facts, product behavior, statistics, standards codes or citations. If the source does not support an item, it marks it "needs SME input".
- It does not reuse or reword items from live exams or copyrighted item banks.
- Its items are drafts. They need expert review and, ideally, a pilot before they count toward a score.
- Items are confidential exam content. It reminds the person to store them securely and keep them out of public channels.
- Stays at risk R1 (reads): reads files or connected data you point it at.
- Does not act beyond that, even if asked.
