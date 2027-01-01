"""Checks that an automatic run has not broken the repo. Run: python3 -m unittest discover -s tests"""
import csv, glob, json, os, py_compile, re, tempfile, unittest
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.reader(f)
        head = next(r)
        return head, list(r)


class Repo(unittest.TestCase):
    def test_python_compiles(self):
        with tempfile.TemporaryDirectory() as d:
            for i, p in enumerate(glob.glob(".github/scripts/*.py") + glob.glob("lantern/*.py") + glob.glob("tools/*.py") + glob.glob("shorts/*.py")):
                py_compile.compile(p, cfile=os.path.join(d, f"{i}.pyc"), doraise=True)

    def test_json_files(self):
        for p in glob.glob("plans/*.json") + glob.glob("crosspost/*.json") + glob.glob("ytupload/*.json") + ["strategy/strategy.json"]:
            with self.subTest(p), open(p, encoding="utf-8") as f:
                json.load(f)

    def test_csv_rows_have_all_columns(self):
        for p in glob.glob("data/*.csv") + glob.glob("lantern/data/*.csv"):
            head, body = rows(p)
            for n, row in enumerate(body, 2):
                with self.subTest(f"{p} line {n}"):
                    self.assertEqual(len(row), len(head))

    def test_no_video_logged_twice(self):
        for p in ["data/log.csv", "lantern/data/log.csv"]:
            head, body = rows(p)
            ids = [r[head.index("video_id")] for r in body]
            self.assertEqual(len(ids), len(set(ids)), p)

    def test_no_secrets_committed(self):
        bad = re.compile(r"(ghp_[A-Za-z0-9]{30}|github_pat_[A-Za-z0-9_]{30}|EAA[A-Za-z0-9]{60}|GOCSPX-[A-Za-z0-9_-]{20}|1//0[A-Za-z0-9_-]{40})")
        for p in glob.glob("**/*", recursive=True) + glob.glob(".github/**/*", recursive=True):
            if os.path.isfile(p) and p.endswith((".py", ".json", ".yml", ".md", ".csv", ".txt", ".env")):
                with self.subTest(p), open(p, encoding="utf-8", errors="ignore") as f:
                    self.assertIsNone(bad.search(f.read()))


if __name__ == "__main__":
    unittest.main()
