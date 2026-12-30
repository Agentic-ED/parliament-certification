#!/usr/bin/env python3
"""Classical item analysis for an exam form. Python 3.9 or later, no packages to install.

With results
  python3 item_stats.py responses.csv [key.csv] [--cut 28 or --cut 70%] [--out items.csv]

With no results yet (key balance, topics and thinking levels only)
  python3 item_stats.py --form key.csv

responses.csv  One row per candidate: an ID, then one column per item. A cell holds the chosen option
               (A, B, C ...) or 1/0 if the item is already scored. Blank means no answer, scored 0.
key.csv        Columns item_id and key, and optionally domain and level. Needed when answers are letters.
               For "choose two" items write the letters together, such as AC. The order does not matter.

It prints a Markdown report. It never prints a single candidate's score.
The flags are common rules of thumb. A program may set its own.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import statistics as st
import sys
from collections import Counter, defaultdict

HARD, EASY = 0.30, 0.90
WEAK = 0.20
RARELY_CHOSEN = 0.05
KEY_SHARE = 0.35
KEY_RUN = 4
SMALL_SAMPLE = 100


def stop(message: str):
    sys.exit(f"Error: {message}")


def clean(value: str) -> str:
    """An answer in one form: capitals, and the letters of a "choose two" answer in order (CA, "A, C" -> AC)."""
    value = value.strip().upper()
    letters = re.sub(r"[\s,;/|+&]", "", value)
    if re.fullmatch(r"[A-J]+", letters) and len(set(letters)) == len(letters):
        return "".join(sorted(letters))
    return value


def chosen(value: str) -> set[str]:
    """The options in an answer: {"A", "C"} for AC, and the whole text for an answer such as TRUE."""
    if not value:
        return set()
    return set(value) if re.fullmatch(r"[A-J]+", value) else {value}


def pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) < 2:
        return None
    sx, sy = st.pstdev(x), st.pstdev(y)
    if sx == 0 or sy == 0:
        return None
    mx, my = st.fmean(x), st.fmean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (len(x) * sx * sy)


def read_rows(path: str) -> list[list[str]]:
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            return [r for r in csv.reader(f) if any(c.strip() for c in r)]
    except FileNotFoundError:
        stop(f"there is no file at {path}.")
    except UnicodeDecodeError:
        stop(f"{path} is not a UTF-8 text file. Save it as CSV (UTF-8) and try again.")


def load_key(path: str) -> dict[str, dict[str, str]]:
    rows = read_rows(path)
    if not rows:
        stop(f"{path} is empty.")
    names = [c.strip().lower() for c in rows[0]]
    missing = [c for c in ("item_id", "key") if c not in names]
    if missing:
        stop(f"{path} needs the columns item_id and key. Missing: {', '.join(missing)}.")
    out: dict[str, dict[str, str]] = {}
    for r in rows[1:]:
        cells = dict(zip(names, (c.strip() for c in r)))
        item = cells.get("item_id", "")
        if not item:
            continue
        if item in out:
            stop(f"{path} lists item {item} twice.")
        out[item] = {"key": clean(cells.get("key", "")), "domain": cells.get("domain", ""), "level": cells.get("level", "")}
    if not out:
        stop(f"{path} has no items in it.")
    return out


def load(responses_path: str, key_path: str | None):
    """Everything the analysis needs, with each item scored 1 or 0, and notes for the reader."""
    notes: list[str] = []
    rows = read_rows(responses_path)
    if not rows:
        stop(f"{responses_path} is empty.")
    items = [c.strip() for c in rows[0][1:]]
    data = rows[1:]
    if not items or not all(items):
        stop(f"{responses_path} needs a header row: a candidate ID, then an ID for every item.")
    twice = [i for i, n in Counter(items).items() if n > 1]
    if twice:
        stop(f"{responses_path} has more than one column for: {', '.join(twice)}.")
    if not data:
        stop(f"{responses_path} has no candidates in it.")

    repeated = sum(n - 1 for n in Counter(r[0].strip() for r in data if r[0].strip()).values())
    if repeated:
        notes.append(f"{repeated} rows repeat a candidate ID. Check for a candidate who is counted twice.")
    blank = sum(1 for r in data if not any(c.strip() for c in r[1:]))
    if blank:
        notes.append(f"{blank} candidates answered nothing. They are counted as scoring 0. Take them out if they did not sit the exam.")

    key = load_key(key_path) if key_path else {}
    absent = [i for i in key if i not in items]
    if absent:
        notes.append(f"These items are in the key and not in the responses, so they are left out: {', '.join(absent)}.")

    raw = {it: [clean(r[i + 1]) if i + 1 < len(r) else "" for r in data] for i, it in enumerate(items)}
    scored: dict[str, list[float]] = {}
    already: set[str] = set()
    for it in items:
        answer = key.get(it, {}).get("key", "")
        # 1/0 cells are scores even when there is a key, unless the key itself is a 1 or a 0.
        if answer not in ("0", "1") and any(raw[it]) and all(v in ("0", "1", "") for v in raw[it]):
            scored[it] = [1.0 if v == "1" else 0.0 for v in raw[it]]
            already.add(it)
        elif answer:
            scored[it] = [1.0 if v == answer else 0.0 for v in raw[it]]
        else:
            stop(f"item {it} has no key, and its answers are not 1 or 0. Add it to the key file.")
    if already and len(already) < len(items):
        notes.append(f"{len(already)} items were already scored 1 or 0, and the rest were scored from the key.")
    return items, raw, key, scored, already, len(data), notes


def analyze(items, raw, key, scored, already, n):
    totals = [sum(scored[it][c] for it in items) for c in range(n)]
    k = len(items)
    letters = [it for it in items if it not in already]
    # The letters used anywhere on the form, so an option nobody chose still shows at 0%.
    form_options = {o for it in letters for v in raw[it] for o in chosen(v) if re.fullmatch(r"[A-J]", o)}
    # Above this, a positive correlation is unlikely to be chance (one-sided, 5%).
    beyond_chance = 1.645 / math.sqrt(n)

    out = []
    for it in items:
        s = scored[it]
        p = st.fmean(s)
        rest = [t - x for t, x in zip(totals, s)]
        rpb = pearson(s, rest)
        flags = []
        if p < HARD:
            flags.append("hard")
        if p > EASY:
            flags.append("easy")
        if rpb is None:
            flags.append("everyone scored the same")
        elif rpb < 0:
            flags.append("negative discrimination, check the key")
        elif rpb < WEAK:
            flags.append("weak discrimination")

        distractors = []
        omitted = sum(1 for v in raw[it] if not v) / n
        if it not in already:
            right = chosen(key[it]["key"])
            seen = {o for v in raw[it] for o in chosen(v)}
            if all(re.fullmatch(r"[A-J]", o) for o in right):
                seen |= form_options
            for o in sorted(seen - right):
                chose = [1.0 if o in chosen(v) else 0.0 for v in raw[it]]
                share = st.fmean(chose)
                r = pearson(chose, rest)
                note = []
                if share < RARELY_CHOSEN:
                    note.append("rarely chosen (under 5%)")
                elif r is not None and r > beyond_chance:
                    note.append("attracts high scorers, possible second key")
                    flags.append(f"option {o} attracts high scorers, possible second key")
                elif r is not None and r > 0:
                    note.append("slightly positive, could be chance")
                distractors.append((o, share, r, ", ".join(note)))
        if omitted >= RARELY_CHOSEN:
            flags.append(f"left blank by {omitted:.0%}")
        info = key.get(it, {})
        out.append({"item": it, "domain": info.get("domain", ""), "key": info.get("key", ""), "p": p, "rpb": rpb,
                    "flags": flags, "distractors": distractors})

    var = st.pvariance(totals)
    sum_pq = sum(r["p"] * (1 - r["p"]) for r in out)
    kr20 = (k / (k - 1)) * (1 - sum_pq / var) if k > 1 and var > 0 else None
    sd = math.sqrt(var)
    # With no reliability to speak of, an error band would mean nothing.
    sem = sd * math.sqrt(1 - kr20) if kr20 is not None and kr20 >= 0 else None
    form = {"candidates": n, "items": k, "mean": st.fmean(totals), "sd": sd, "kr20": kr20, "sem": sem,
            "min": min(totals), "max": max(totals), "totals": totals}
    return form, out


def read_cut(text: str, k: int) -> float:
    match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(%?)\s*", text)
    if not match:
        stop("the cut score is a number of points, such as 28, or a percentage, such as 70%.")
    cut = float(match[1]) * (k / 100 if match[2] else 1)
    if cut > k:
        stop(f"the cut score is {cut:g} points and the form has {k} items. For a percentage, add the % sign.")
    return cut


def cut_report(form, cut: float) -> dict:
    # The small allowance keeps 70% of 40 at 28 whatever the computer's rounding does.
    passed = sum(1 for t in form["totals"] if t >= cut - 1e-9)
    near = sum(1 for t in form["totals"] if abs(t - cut) <= form["sem"]) if form["sem"] is not None else None
    return {"cut": cut, "passed": passed, "rate": passed / form["candidates"], "near": near}


def key_balance(keys: list[str]) -> dict | None:
    """How often each position is the answer, over the single-answer items in form order."""
    single = [k for k in keys if re.fullmatch(r"[A-J]", k)]
    if not single:
        return None
    run = best = 1
    for a, b in zip(single, single[1:]):
        run = run + 1 if a == b else 1
        best = max(best, run)
    return {"counts": Counter(single), "total": len(single), "run": best}


def fmt(x, nd=2):
    return "n/a" if x is None else f"{x:.{nd}f}"


def cell(text) -> str:
    return str(text).replace("|", "\\|")


def print_form(keys: list[str], infos: list[dict[str, str]], mean_p: dict[str, float] | None = None):
    balance = key_balance(keys)
    if balance:
        print("\n## Key balance")
        print("| Answer | Items | % |")
        print("|---|---|---|")
        for o, c in sorted(balance["counts"].items()):
            share = c / balance["total"]
            print(f"| {o} | {c} | {share:.0%}{' (high)' if share > KEY_SHARE and balance['total'] >= 10 else ''} |")
        print(f"\nLongest run of the same answer: {balance['run']}{' (long)' if balance['run'] >= KEY_RUN else ''}.")
        if balance["total"] < 10:
            print("Fewer than 10 single-answer items, so an uneven balance means little.")
    for field, title in (("domain", "Topics (domains)"), ("level", "Thinking levels")):
        groups = defaultdict(list)
        for i, info in enumerate(infos):
            groups[info.get(field) or "(not given)"].append(i)
        if set(groups) == {"(not given)"}:
            continue
        print(f"\n## {title}")
        print(f"| {field.capitalize()} | Items | % of form |" + (" Mean difficulty (p) |" if mean_p else ""))
        print("|---|---|---|" + ("---|" if mean_p else ""))
        for name, idx in sorted(groups.items()):
            extra = f" {fmt(st.fmean(mean_p[i] for i in idx))} |" if mean_p else ""
            print(f"| {cell(name)} | {len(idx)} | {len(idx) / len(infos):.0%} |{extra}")


def report(form, out, key, notes, cut=None):
    print("# Exam item analysis\n")
    print("## Form statistics")
    print(f"- Candidates: {form['candidates']}. Items: {form['items']}.")
    print(f"- Mean score: {fmt(form['mean'])} ({100 * form['mean'] / form['items']:.1f}%). SD: {fmt(form['sd'])}. Range: {form['min']:.0f} to {form['max']:.0f}.")
    print(f"- Reliability (KR-20): {fmt(form['kr20'])}. Standard error of measurement (SEM): {fmt(form['sem'])} points.")
    if cut is not None:
        c = cut_report(form, cut)
        print(f"- Cut score: {c['cut']:g} points. Passed: {c['passed']} of {form['candidates']} ({c['rate']:.0%}).")
        if c["near"] is not None:
            print(f"- Within one SEM of the cut: {c['near']} candidates. Their result could change on another sitting.")
    if form["candidates"] < SMALL_SAMPLE:
        print(f"- Note: only {form['candidates']} candidates. Below about {SMALL_SAMPLE}, treat every flag as a prompt for review, not a verdict.")
    for note in notes:
        print(f"- Note: {note}")

    flagged = [r for r in out if r["flags"]]
    print(f"\n## Flagged items ({len(flagged)} of {len(out)})")
    for r in flagged:
        print(f"- **{r['item']}** (p={fmt(r['p'])}, r_pb={fmt(r['rpb'])}): {'; '.join(r['flags'])}")
    if not flagged:
        print("- None")

    rare = [(r["item"], [o for o, share, _, _ in r["distractors"] if share < RARELY_CHOSEN]) for r in out]
    rare = [f"{item} ({', '.join(options)})" for item, options in rare if options]
    if rare:
        print(f"\nOptions chosen by under 5%: {'; '.join(rare)}.")

    print("\n## All items")
    print("| Item | Domain | Key | Difficulty (p) | Discrimination (corrected r_pb) | Flags |")
    print("|---|---|---|---|---|---|")
    for r in out:
        print(f"| {cell(r['item'])} | {cell(r['domain'])} | {cell(r['key'])} | {fmt(r['p'])} | {fmt(r['rpb'])} | {'; '.join(r['flags'])} |")

    if any(r["distractors"] for r in out):
        print("\n## Wrong options (distractors)")
        print("| Item | Option | Chosen by | r_pb | Note |")
        print("|---|---|---|---|---|")
        for r in out:
            for o, share, d_r, note in r["distractors"]:
                print(f"| {cell(r['item'])} | {cell(o)} | {share:.0%} | {fmt(d_r)} | {note} |")

    if key:
        print_form([r["key"] for r in out], [key.get(r["item"], {}) for r in out], {i: r["p"] for i, r in enumerate(out)})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("responses", nargs="?", help="responses.csv")
    ap.add_argument("key", nargs="?", help="key.csv")
    ap.add_argument("--form", metavar="KEY", help="look at a key file only, with no results")
    ap.add_argument("--cut", help="the pass mark: points (28) or a percentage (70%%)")
    ap.add_argument("--out", help="also write the statistics for each item to this CSV file")
    a = ap.parse_args(argv)
    # An item name this screen cannot show is written as a code, and never stops the report.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")

    if a.form:
        if a.responses or a.cut or a.out:
            ap.error("--form takes a key file and nothing else")
        key = load_key(a.form)
        print(f"# Exam form review\n\nItems: {len(key)}.")
        print_form([i["key"] for i in key.values()], list(key.values()))
        return
    if not a.responses:
        ap.error("give a responses file, or --form with a key file")

    items, raw, key, scored, already, n, notes = load(a.responses, a.key)
    form, out = analyze(items, raw, key, scored, already, n)
    report(form, out, key, notes, read_cut(a.cut, len(items)) if a.cut else None)
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["item", "domain", "key", "p", "corrected_rpb", "flags"])
            for r in out:
                w.writerow([r["item"], r["domain"], r["key"], f"{r['p']:.4f}",
                            "" if r["rpb"] is None else f"{r['rpb']:.4f}", "; ".join(r["flags"])])


if __name__ == "__main__":
    main()
