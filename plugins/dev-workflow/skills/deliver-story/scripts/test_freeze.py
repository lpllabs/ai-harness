import subprocess, tempfile, unittest
from pathlib import Path
from check_gate import check, code_id
from freeze import freeze
from test_check_gate import LOG, full


def repo(path):
    path.mkdir(parents=True)
    (path / "a.js").write_text("1\n")
    (path / ".gitignore").write_text("node_modules\n")
    for c in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base"]):
        subprocess.run(["git", "-C", str(path), *c], check=True)
    return path


class Freeze(unittest.TestCase):
    def setUp(self):
        self.top = Path(tempfile.mkdtemp())
        self.app = repo(self.top / "app")
        self.copies = self.top / "S-1.test"
        self.story = full()

    def freeze(self):
        return freeze(self.story, self.copies, [self.app])

    def test_copy_holds_uncommitted_work_and_stays_still(self):
        (self.app / "a.js").write_text("2\n")
        (self.app / "new.js").write_text("n\n")
        status = subprocess.run(["git", "-C", str(self.app), "status", "--porcelain"], capture_output=True, text=True).stdout
        first = self.freeze()
        self.assertEqual(subprocess.run(["git", "-C", str(self.app), "status", "--porcelain"], capture_output=True, text=True).stdout, status)
        (self.app / "a.js").write_text("3\n")
        self.assertEqual((self.copies / "app" / "a.js").read_text(), "2\n")
        self.assertEqual(code_id([self.copies / "app"]), first)
        (self.copies / "app" / "node_modules").mkdir()
        (self.copies / "app" / "node_modules" / "x").write_text("kept")
        (self.app / "new.js").unlink()
        self.assertNotEqual(self.freeze(), first)
        self.assertEqual((self.copies / "app" / "a.js").read_text(), "3\n")
        self.assertFalse((self.copies / "app" / "new.js").exists())
        self.assertTrue((self.copies / "app" / "node_modules" / "x").exists())

    def test_never_overwrites_a_folder_that_is_not_its_copy(self):
        other = repo(self.copies / "app")
        (other / "work.js").write_text("mine")
        with self.assertRaises(SystemExit):
            self.freeze()
        self.assertTrue((other / "work.js").exists())
        with self.assertRaises(SystemExit):
            freeze(self.story, self.top, [self.app])

    def log(self, passed, ok):
        (self.story / "handoff-log.md").write_text(
            LOG.replace("ALL-PASSED x", f"ALL-PASSED code:{passed} x").replace("DESIGN-OK final x", f"DESIGN-OK final code:{ok} x"))

    def test_a_pass_on_an_older_copy_does_not_count(self):
        old = self.freeze()
        self.log(old, old)
        self.assertEqual(check("delivered", self.story), [])
        (self.app / "a.js").write_text("fix\n")
        self.assertEqual(len(check("delivered", self.story)), 1)  # edited, not frozen
        new = self.freeze()
        self.assertEqual(len(check("delivered", self.story)), 2)  # both judged the old copy
        self.assertEqual(len(check("commit", self.story)), 2)
        self.log(new, old)
        self.assertEqual(len(check("delivered", self.story)), 1)
        self.log(new, new)
        self.assertEqual(check("delivered", self.story), [])


if __name__ == "__main__":
    unittest.main()
