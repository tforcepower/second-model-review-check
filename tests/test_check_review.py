import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_review as c  # noqa: E402

PACKET = os.path.join(ROOT, "examples", "packet")


def run(name):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = c.main([PACKET, os.path.join(ROOT, "examples", "answers", name + ".txt")])
    return code, out.getvalue()


class Examples(unittest.TestCase):
    def test_complete_is_usable(self):
        self.assertEqual(run("complete")[0], 0)

    def test_blocking_is_usable_as_blocking(self):
        code, text = run("blocking")
        self.assertEqual(code, 0)
        self.assertIn("BLOCKING", text)

    def test_the_bad_ones_are_not(self):
        for name, word in (("cut-off", "cut off"), ("two-answers", "more than once"), ("another-version", "hash"),
                           ("one-file-of-three", "NOT USABLE AS A PASS"), ("text-before", "one JSON object"),
                           ("server-message", "one JSON object"), ("pass-with-a-finding", "there are findings"),
                           ("silent-about-a-file", "says nothing about REQUEST.txt")):
            code, text = run(name)
            self.assertEqual(code, 1, name)
            self.assertIn(word, text, name)


class Cache(unittest.TestCase):
    """The tests of the packet were run once: the computer left its own files in it."""

    def setUp(self):
        self.place = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.place)
        self.packet = os.path.join(self.place, "packet")
        shutil.copytree(PACKET, self.packet, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".DS_Store"))

    def put(self, name):
        path = os.path.join(self.packet, *name.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write("x")

    def check(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = c.main([self.packet, os.path.join(ROOT, "examples", "answers", "complete.txt")])
        return code, out.getvalue()

    def test_files_of_the_computer_do_not_spoil_a_good_answer(self):
        names = ("reports/__pycache__/export.cpython-314.pyc", ".pytest_cache/v/cache/nodeids", "tests/.DS_Store")
        for name in names:
            self.put(name)
        code, text = self.check()
        self.assertEqual(code, 0, text)
        for name in names:
            self.assertIn(name, text.splitlines()[0])

    def test_any_other_extra_file_does(self):
        for name in ("reports/extra.py", "reports/__pycache__/extra.py", ".hidden", "reports/export.pyc"):
            self.setUp()
            self.put(name)
            code, text = self.check()
            self.assertEqual(code, 1, name)
            self.assertIn("says nothing about " + name, text)


class Planted(unittest.TestCase):
    def test_one_line_differs_and_the_tests_cannot_see_it(self):
        def lines(where):
            with open(os.path.join(ROOT, "examples", where, "reports", "export.py"), encoding="utf-8") as f:
                return f.read().splitlines()
        a, b = lines("packet"), lines("planted")
        self.assertEqual(len(a), len(b))
        self.assertEqual(sum(x != y for x, y in zip(a, b)), 1)


class Rules(unittest.TestCase):
    def setUp(self):
        self.files = c.packet(PACKET)
        self.good = dict(verdict="PASS", findings=[], files_read=dict(self.files), files_not_read=[])

    def bad(self, raw=None, **change):
        raw = raw if raw is not None else json.dumps(dict(self.good, **change)) + c.END
        return c.problems(self.files, raw)[0]

    def test_control(self):
        self.assertEqual(self.bad(), [])

    def test_each_rule_alone(self):
        self.assertTrue(self.bad(raw=json.dumps(self.good) + c.END + " and more"))
        self.assertTrue(self.bad(raw="PASS " + c.END))
        self.assertTrue(self.bad(raw='{"verdict": "BLOCKING", ' + json.dumps(self.good)[1:] + c.END))
        self.assertTrue(self.bad(verdict="LOOKS GOOD"))
        self.assertTrue(self.bad(findings=[{"id": "F1"}]))
        self.assertTrue(self.bad(verdict="BLOCKING"))
        self.assertTrue(self.bad(files_read={}))
        self.assertTrue(self.bad(files_read=dict(self.files, other="x")))
        self.assertTrue(self.bad(files_read=["reports/export.py"]))


if __name__ == "__main__":
    unittest.main()
