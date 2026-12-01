import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/gemini-plain-language/scripts/project_session.py"
OLD = "https://gemini.google.com/u/1/app/example-old"
NEW = "https://gemini.google.com/u/1/app/example-new"


class ProjectSessionTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state = self.root / "state"
        self.project = self.root / "one" / "project"
        self.other = self.root / "two" / "project"
        for directory in (self.project, self.other):
            directory.mkdir(parents=True)

    def cli(self, *args, project=None, cwd=None, success=True):
        command = [sys.executable, str(SCRIPT), "--state-dir", str(self.state)]
        if cwd is None or project is not None:
            command.extend(["--project", str(project or self.project)])
        result = subprocess.run(command + list(args), cwd=cwd, capture_output=True)
        self.assertEqual(result.returncode, 0 if success else 1, (result.stdout, result.stderr))
        return json.loads(result.stdout)

    def bind(self, url=OLD):
        lease = self.cli("acquire")["lease"]
        self.cli("remember", "--lease", lease, "--url", url)
        self.cli("release", "--lease", lease)

    def test_reuse_open_tab_and_reopen_exact_url_after_close(self):
        self.assertEqual(self.cli("acquire", project=self.other)["action"], "find_previous")
        self.bind(OLD + "/?utm_source=example#top")
        tabs = [{"id": "wrong-account", "url": OLD.replace("/u/1/", "/u/0/")},
                {"id": "home", "url": "https://gemini.google.com/u/1/app"},
                {"id": "right", "url": OLD + "?example=1"}]
        opened = self.cli("acquire", "--tabs", json.dumps(tabs))
        self.assertEqual((opened["action"], opened["tab_id"], opened["url"]), ("reuse_tab", "right", OLD))
        self.cli("release", "--lease", opened["lease"])
        closed = self.cli("acquire", "--tabs", "[]")
        self.assertEqual((closed["action"], closed["url"]), ("open_saved_url", OLD))
        self.cli("release", "--lease", closed["lease"])
        self.assertEqual(self.cli("acquire")["action"], "locate_tab")

    def test_keeps_binding_until_a_confirmed_missing_chat_has_a_valid_replacement(self):
        self.bind()
        lease = self.cli("acquire")["lease"]
        command = ["remember", "--lease", lease]
        self.cli(*command, "--url", NEW, success=False)
        self.cli(*command, "--url", NEW, "--missing-url", NEW, success=False)
        for invalid in ("https://gemini.google.com/app", "https://gemini.google.com/share/example",
                        "https://elsewhere.invalid/app/example", NEW.replace("/u/1/", "/u/0/")):
            self.cli(*command, "--url", invalid, "--missing-url", OLD, success=False)
        self.assertEqual(self.cli("renew", "--lease", lease)["url"], OLD)
        self.assertEqual(self.cli(*command, "--url", NEW, "--missing-url", OLD)["url"], NEW)
        self.cli("release", "--lease", lease)
        self.assertEqual(self.cli("acquire", "--tabs", "[]")["url"], NEW)

    def test_parallel_chats_cannot_both_create_or_cross_project_bindings(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            attempts = list(pool.map(lambda _: self.cli("acquire"), range(2)))
        self.assertCountEqual([item["status"] for item in attempts], ["ready", "busy"])
        lease = next(item["lease"] for item in attempts if item["status"] == "ready")
        self.cli("remember", "--lease", lease, "--url", OLD)
        other = self.cli("acquire", project=self.other)
        self.assertEqual(other["action"], "find_previous")
        self.cli("remember", "--lease", other["lease"], "--url", OLD, project=self.other, success=False)
        self.cli("remember", "--lease", other["lease"], "--url", NEW, project=self.other)
        self.assertEqual(self.cli("renew", "--lease", lease)["url"], OLD)

    def test_expired_run_cannot_overwrite_or_unlock_next_run(self):
        self.bind()
        stale = self.cli("acquire")["lease"]
        db = sqlite3.connect(self.state / "sessions.sqlite3")
        try:
            with db:
                db.execute("UPDATE projects SET expires = 0 WHERE owner = ?", (stale,))
        finally:
            db.close()
        self.cli("remember", "--lease", stale, "--url", NEW, "--missing-url", OLD, success=False)
        new_run = self.cli("acquire")
        self.assertEqual(new_run["url"], OLD)
        self.cli("release", "--lease", stale, success=False)
        self.assertEqual(self.cli("acquire")["status"], "busy")
        self.cli("release", "--lease", new_run["lease"])

    def test_explicit_project_root_is_stable_across_working_directories(self):
        run = self.cli("acquire", project=self.project, cwd=self.other)
        self.cli("remember", "--lease", run["lease"], "--url", OLD, project=self.project,
                 cwd=self.project.parent)
        self.cli("release", "--lease", run["lease"], project=self.project, cwd=self.root)
        self.assertEqual(self.cli("acquire", project=self.project / ".", cwd=self.state)["url"], OLD)

    @unittest.skipUnless(shutil.which("git"), "Git is not installed")
    def test_git_subdirectories_and_linked_worktrees_share_the_repo_binding(self):
        def git(*args):
            subprocess.run(["git", *args], cwd=self.project, check=True, capture_output=True)
        git("init", "-q")
        git("-c", "user.name=test", "-c", "user.email=test@example.invalid",
            "-c", "commit.gpgSign=false", "commit", "--allow-empty", "-qm", "fixture")
        linked = self.root / "linked"
        git("worktree", "add", "--detach", str(linked), "HEAD")
        nested = linked / "nested"
        nested.mkdir()
        self.bind()
        first = self.cli("acquire", cwd=nested)
        self.assertEqual(first["url"], OLD)
        self.cli("release", "--lease", first["lease"], project=linked)
        self.assertEqual(self.cli("acquire", project=nested)["action"], "find_previous")

    def test_preserves_authuser_in_unscoped_urls_and_rejects_conflicts(self):
        self.bind("https://gemini.google.com/app/example-old?authuser=1")
        run = self.cli("acquire")
        self.assertEqual(run["url"], OLD)
        self.cli("remember", "--lease", run["lease"], "--url", OLD + "?authuser=2", success=False)


if __name__ == "__main__":
    unittest.main()
