"""Tests for scripts/item_stats.py. Run from the skill's folder: python3 -m unittest discover tests"""
import csv
import io
import math
import os
import random
import statistics as st
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "item_stats.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPT.parent))
import item_stats as ia  # noqa: E402


def simulate(n, k, seed):
    """A healthy form: stronger candidates do better on every item, and wrong answers are spread at random."""
    rng = random.Random(seed)
    key = {f"Q{j + 1}": "ABCD"[j % 4] for j in range(k)}
    hard = {q: rng.uniform(-1.5, 0.8) for q in key}
    rows = []
    for i in range(n):
        ability = rng.gauss(0, 1)
        row = [f"c{i}"]
        for q, right in key.items():
            ok = rng.random() < 1 / (1 + math.exp(-1.2 * (ability - hard[q])))
            row.append(right if ok else rng.choice([o for o in "ABCD" if o != right]))
        rows.append(row)
    return key, rows


class ItemStats(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)

    def write(self, name, rows):
        path = self.dir / name
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(rows)
        return str(path)

    def run_on(self, key, rows, key_rows=None):
        responses = self.write("r.csv", [["id", *key], *rows])
        keys = self.write("k.csv", key_rows or [["item_id", "key", "domain"], *[[q, v, "D1"] for q, v in key.items()]])
        items, raw, k, scored, already, n, notes = ia.load(responses, keys)
        form, out = ia.analyze(items, raw, k, scored, already, n)
        return form, out, notes

    def fails(self, *args):
        with self.assertRaises(SystemExit) as caught, redirect_stdout(io.StringIO()):
            ia.main(list(args))
        return str(caught.exception.code)

    def test_statistics_match_a_separate_calculation(self):
        key, rows = simulate(300, 40, 1)
        form, out, _ = self.run_on(key, rows)
        marks = [[int(v == right) for v, right in zip(r[1:], key.values())] for r in rows]
        totals = [sum(m) for m in marks]
        ps = [sum(m[j] for m in marks) / 300 for j in range(40)]
        mean = sum(totals) / 300
        var = sum((t - mean) ** 2 for t in totals) / 300
        kr20 = 40 / 39 * (1 - sum(p * (1 - p) for p in ps) / var)
        self.assertAlmostEqual(form["kr20"], kr20)
        self.assertAlmostEqual(form["sem"], math.sqrt(var * (1 - kr20)))
        for j in (0, 7, 39):
            x, y = [m[j] for m in marks], [t - m[j] for t, m in zip(totals, marks)]
            mx, my = st.fmean(x), st.fmean(y)
            r = sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
            self.assertAlmostEqual(out[j]["rpb"], r)

    def test_scored_answers_give_the_same_result_with_and_without_a_key_file(self):
        key, rows = simulate(60, 10, 2)
        letters = self.run_on(key, rows)[0]
        marked = [[r[0], *[int(v == right) for v, right in zip(r[1:], key.values())]] for r in rows]
        with_key = self.run_on(key, marked)
        self.assertGreater(with_key[0]["mean"], 0)
        self.assertEqual(with_key[0]["totals"], letters["totals"])
        self.assertEqual(with_key[1][0]["domain"], "D1")
        self.assertEqual(with_key[1][0]["distractors"], [])

    def test_a_wrong_key_is_found(self):
        for n in (60, 300):
            key, rows = simulate(n, 40, 3)
            right = key["Q5"]
            key["Q5"] = "B" if right != "B" else "C"
            flags = " ".join(self.run_on(key, rows)[1][4]["flags"])
            self.assertIn("check the key", flags)
            self.assertIn(f"option {right} attracts high scorers", flags)

    def test_a_healthy_form_raises_few_second_key_flags(self):
        for n in (50, 100, 240):
            found = 0
            for seed in range(20):
                out = self.run_on(*simulate(n, 40, 100 + seed))[1]
                found += sum(any("second key" in f for f in r["flags"]) for r in out)
            self.assertLess(found / 20, 1, f"{n} candidates")

    def test_choose_two_answers_count_in_any_order(self):
        rows = [["a", "CA", "A"], ["b", "A, C", "B"], ["c", "AB", "A"], ["d", "a;c", "A"]]
        _, out, _ = self.run_on({"Q1": "AC", "Q2": "A"}, rows)
        self.assertEqual(out[0]["p"], 0.75)
        self.assertEqual([d[:2] for d in out[0]["distractors"]], [("B", 0.25)])

    def test_word_answers_stay_whole(self):
        _, out, _ = self.run_on({"Q1": "True", "Q2": "A"}, [["a", "true", "A"], ["b", "FALSE", "B"]])
        self.assertEqual(out[0]["p"], 0.5)
        self.assertEqual([d[0] for d in out[0]["distractors"]], ["FALSE"])

    def test_pass_rate(self):
        key = {f"Q{i}": "A" for i in range(1, 11)}
        rows = [[str(s), *["A"] * s, *["B"] * (10 - s)] for s in (2, 4, 6, 7, 8, 10)]
        form = self.run_on(key, rows)[0]
        for text in ("7", "70%", "70 %"):
            got = ia.cut_report(form, ia.read_cut(text, 10))
            self.assertEqual((got["cut"], got["passed"], got["rate"]), (7, 3, 0.5))
        self.assertEqual(got["near"], sum(abs(s - 7) <= form["sem"] for s in (2, 4, 6, 7, 8, 10)))

    def test_key_balance_counts_and_runs(self):
        got = ia.key_balance(["A", "B", "B", "B", "B", "AC", "C"])
        self.assertEqual((got["counts"]["B"], got["total"], got["run"]), (4, 6, 4))

    def test_the_form_can_be_read_with_no_results(self):
        path = self.write("k.csv", [["item_id", "key", "domain", "level"], ["Q1", "A", "Safety", "Apply"], ["Q2", "B", "Tools", "Remember"]])
        out = io.StringIO()
        with redirect_stdout(out):
            ia.main(["--form", path])
        for text in ("Key balance", "| Safety | 1 | 50% |", "| Apply | 1 | 50% |"):
            self.assertIn(text, out.getvalue())

    def test_problems_are_explained(self):
        good = self.write("r.csv", [["id", "Q1", "Q2"], ["a", "A", "B"], ["b", "B", "B"]])
        key = self.write("k.csv", [["item_id", "key"], ["Q1", "A"], ["Q2", "B"]])
        empty = self.write("empty.csv", [])
        self.assertIn("is empty", self.fails(empty))
        self.assertIn("there is no file", self.fails(str(self.dir / "none.csv")))
        self.assertIn("no candidates", self.fails(self.write("h.csv", [["id", "Q1"]])))
        self.assertIn("more than one column", self.fails(self.write("d.csv", [["id", "Q1", "Q1"], ["a", "1", "0"]])))
        self.assertIn("Missing: key", self.fails(good, self.write("bad.csv", [["item_id", "answer"], ["Q1", "A"]])))
        self.assertIn("Q2 has no key", self.fails(good, self.write("short.csv", [["item_id", "key"], ["Q1", "A"]])))
        self.assertIn("add the % sign", self.fails(good, key, "--cut", "70"))
        self.assertIn("number of points", self.fails(good, key, "--cut", "most"))

    def test_odd_data_is_noted(self):
        notes = " ".join(self.run_on({"Q1": "A"}, [["a", "A"], ["a", "B"], ["c", ""]], [["item_id", "key"], ["Q1", "A"], ["Q9", "B"]])[2])
        for text in ("repeat a candidate ID", "answered nothing", "Q9"):
            self.assertIn(text, notes)

    def test_the_report_prints_on_an_older_windows_screen(self):
        r = self.write("r.csv", [["id", "Q1", "Frage→一"], ["a", "A", "B"], ["b", "B", "B"]])
        k = self.write("k.csv", [["item_id", "key"], ["Q1", "A"], ["Frage→一", "B"]])
        out = str(self.dir / "o.csv")
        done = subprocess.run([sys.executable, str(SCRIPT), r, k, "--out", out], capture_output=True, env={**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("一", Path(out).read_text(encoding="utf-8"))

    def test_rarely_chosen_options_are_listed(self):
        r = self.write("r.csv", [["id", "Q1", "Q2"], *[[str(i), "AB"[i % 2], "CD"[i % 2]] for i in range(10)]])
        k = self.write("k.csv", [["item_id", "key"], ["Q1", "A"], ["Q2", "C"]])
        out = io.StringIO()
        with redirect_stdout(out):
            ia.main([r, k])
        self.assertIn("Options chosen by under 5%: Q1 (C, D); Q2 (A, B).", out.getvalue())

    def test_no_candidate_is_named(self):
        key, rows = simulate(20, 5, 4)
        r = self.write("r.csv", [["id", *key], *[["candidate-" + x[0], *x[1:]] for x in rows]])
        k = self.write("k.csv", [["item_id", "key"], *key.items()])
        out = io.StringIO()
        with redirect_stdout(out):
            ia.main([r, k, "--cut", "60%"])
        self.assertNotIn("candidate-", out.getvalue())
        self.assertTrue(out.getvalue().isascii())


if __name__ == "__main__":
    unittest.main()
