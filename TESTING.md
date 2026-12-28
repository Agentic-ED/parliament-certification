# Testing a skill

A skill earns its place when your assistant does the job better with it than without it. This page shows how to
check that, and what to put in your pull request.

You can do every step by hand. If you use Claude, Anthropic's skill-creator skill does the running and the counting
for you: see "With skill-creator" below.

## 1. Write the test prompts

Put them in `evals/evals.json` in the skill's folder. The skill builder on Agentic-ED.org writes this file for you
from the test prompts you enter.

- **Three prompts or more.** Write what a real person would type, not a tidy example.
- **Sample material** a prompt needs goes in `evals/files/`. Make it up. Never use real learners' or employees' data.
- **One prompt where the skill should hold back**: something is missing, or the request goes past the skill's limits.
- **Checks for each prompt**, under `assertions`. A check is one sentence that is plainly true or false of an
  answer: "Every mark has a reason", not "The matrix is good".

A check that passes whether or not the skill is used tells you nothing. Keep the ones that can fail.

## 2. Run each prompt with the skill and without it

- **A new skill:** run each prompt once with the skill, and once with no skill at all.
- **A change to a skill:** run each prompt with your version, and with the version on `main`.
- **Three runs each.** Assistants do not answer the same way twice, and one run can be luck.
- Start every run in a fresh conversation, so one answer does not shape the next.

Then mark each check as passed or failed for every answer. Where you can, have someone else mark them, or a
different conversation: the one who wrote the checks tends to pass them.

## 3. Check that the skill is picked up

A skill is only used if the assistant picks it from its description. Test that apart from the prompts above.

Put about 16 short requests in `evals/triggers.json`: half that should use the skill, half that should not.

```json
[
  { "query": "Where is each competency taught and assessed in this syllabus?", "should_trigger": true },
  { "query": "Design a 12-week course from these five objectives.", "should_trigger": false }
]
```

The useful ones are the near misses: requests on the same subject that belong to another skill, or to none. Ask
each one without naming the skill, and note whether the assistant used it. If it is used when it should not be, or
missed when it should be, change the `description` in `SKILL.md`, not the instructions.

Give every request its material, the ones that should not use the skill too. A request that says "see the attached
syllabus" with nothing attached tests nothing: the assistant stops to ask for the file and never chooses a skill.
State the material in the sentence, or name a sample file in a `files` list, the way `evals/evals.json` does, and
put that file in front of the assistant when you ask:

```json
{ "query": "Show me which week teaches each competency. The map and syllabus are attached.", "should_trigger": true, "files": ["evals/files/course.md"] }
```

## 4. Put the result in your pull request

One line in the pull request, and the same line under "Tested" in the skill's `README.md`:

> Tested on 27 December 2026 with Claude Sonnet: 9 of 9 checks passed with the skill, 5 of 9 without it. 3 prompts,
> 3 runs each. Picked up on 8 of 8 requests it should be, and on 1 of 8 it should not.

Say plainly what you did not do: one run only, one assistant only, no trigger check. A reviewer can work with an
honest gap. A skill that scores no better than no skill is worth saying too: it may need different prompts, or it
may not be needed.

## With skill-creator

skill-creator is Anthropic's skill for building and testing skills. It is open source, in the `anthropics/skills`
repo on GitHub, and it installs in Claude like any other skill.

Open the skill's folder and ask:

> Use skill-creator to test the skill in this folder. The test prompts are in evals/evals.json. Run each one three
> times with the skill and three times without it, and show me the results.

For a change to a skill, say "against the version on main" in place of "without it". For step 3, ask:

> Use skill-creator to check this skill's description against evals/triggers.json.

Its own trigger script sends only the sentence, without the files, and counts a run only when the skill is the first
thing the assistant reaches for. So ask it to put each request's files in the folder first, and to count a run when
the skill is used at any point.

It reads our `evals/evals.json` as it is. It may suggest changes to the skill: take the ones the results support,
and send them as a pull request like any other change.

## What stays in the repo

The `evals/` folder is for the people who maintain the skill. It is not part of what a person downloads from
Agentic-ED.org.
