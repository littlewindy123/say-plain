"""Keep one local Gemini conversation binding per project. No network access."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from urllib.parse import parse_qs, urlsplit


LEASE_SECONDS = 300
CHAT_PATH = re.compile(r"/(?:u/([0-9]+)/)?app/([A-Za-z0-9_-]+)/?")


def conversation_url(value):
    parts = urlsplit(value)
    match = CHAT_PATH.fullmatch(parts.path)
    if parts.scheme != "https" or parts.netloc.lower() not in {
        "gemini.google.com", "gemini.google.com:443"
    } or not match:
        raise ValueError("Expected an HTTPS Gemini conversation URL, not a home or share page.")
    account, conversation = match.groups()
    selectors = parse_qs(parts.query).get("authuser", [])
    if selectors:
        if len(selectors) != 1:
            raise ValueError("Ambiguous Gemini account selector.")
        if re.fullmatch(r"[0-9]+", selectors[0]):
            if account is not None and account != selectors[0]:
                raise ValueError("Conflicting Gemini account selectors.")
            account = selectors[0]
        elif account is None:
            raise ValueError("Use the account-specific URL from the signed-in conversation.")
    prefix = "/u/" + account if account is not None else ""
    return "https://gemini.google.com" + prefix + "/app/" + conversation


def project_key(project):
    root = Path(project or Path.cwd()).expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Project root must be a directory.")
    # Linked worktrees share a Git directory. Explicit subprojects inside a
    # monorepo keep their own identity when the host names them as its root.
    try:
        result = subprocess.run(["git", "rev-parse", "--show-toplevel", "--git-common-dir"],
                                cwd=root, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        result = None
    if result is not None and result.returncode == 0:
        paths = os.fsdecode(result.stdout).splitlines()
        if len(paths) == 2 and (project is None or Path(paths[0]).resolve() == root):
            root = (root / paths[1]).resolve()
    return hashlib.sha256(os.fsencode(os.path.normcase(str(root)))).hexdigest()


def select_target(saved, tabs):
    if not saved:
        return {"action": "find_previous"}
    if tabs is None:
        return {"action": "locate_tab"}
    for tab in tabs:
        try:
            url = conversation_url(tab["url"])
        except ValueError:
            continue
        if url == saved:
            return {"action": "reuse_tab", "tab_id": tab["id"]}
    return {"action": "open_saved_url"}


def parse_tabs(value):
    tabs = json.loads(value)
    if not isinstance(tabs, list) or not all(
        isinstance(tab, dict) and isinstance(tab.get("url"), str) and
        isinstance(tab.get("id"), (str, int)) for tab in tabs
    ):
        raise ValueError("Expected a JSON array of browser tabs with id and url.")
    return tabs


def session(db, key, args):
    now = int(time.time())
    db.execute("BEGIN IMMEDIATE")
    db.execute("INSERT OR IGNORE INTO projects (project) VALUES (?)", (key,))
    saved, owner, expires = db.execute(
        "SELECT url, owner, expires FROM projects WHERE project = ?", (key,)
    ).fetchone()
    if args.command == "acquire":
        if owner and expires > now:
            return {"status": "busy", "expires_in": expires - now}
        owner = secrets.token_hex(16)
        db.execute("UPDATE projects SET owner = ?, expires = ? WHERE project = ?",
                   (owner, now + LEASE_SECONDS, key))
        return {"status": "ready", "lease": owner, "url": saved,
                **select_target(saved, args.tabs)}
    if not owner or owner != args.lease:
        raise ValueError("This run no longer owns the project. Acquire it again.")
    if args.command == "release":
        db.execute("UPDATE projects SET owner = NULL, expires = 0 WHERE project = ?", (key,))
        return {"status": "released"}
    if expires <= now:
        raise ValueError("Project lease expired. Acquire again and recheck the conversation.")
    if args.command == "remember":
        url = conversation_url(args.url)
        missing = conversation_url(args.missing_url) if args.missing_url else None
        if missing is not None and missing != saved:
            raise ValueError("The recorded conversation changed. Keep the current binding.")
        if saved and url != saved:
            if missing != saved:
                raise ValueError("Replacing a binding requires the confirmed missing original URL.")
            old_account = CHAT_PATH.fullmatch(urlsplit(saved).path).group(1)
            new_account = CHAT_PATH.fullmatch(urlsplit(url).path).group(1)
            if old_account is not None and old_account != new_account:
                raise ValueError("The replacement must use the same signed-in account.")
        db.execute("UPDATE projects SET url = ? WHERE project = ?", (url, key))
        saved = url
    db.execute("UPDATE projects SET expires = ? WHERE project = ?", (now + LEASE_SECONDS, key))
    return {"status": "ready", "url": saved}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="Host project root (default: Git root or cwd)")
    parser.add_argument("--state-dir", type=Path, help="Override the user-local state directory")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("acquire").add_argument("--tabs", type=parse_tabs,
                                                help="Optional observed tab list (JSON)")
    remember = commands.add_parser("remember")
    remember.add_argument("--url", required=True)
    remember.add_argument("--missing-url", help="Previous URL confirmed missing in the correct account")
    for command in (remember, commands.add_parser("renew"), commands.add_parser("release")):
        command.add_argument("--lease", required=True)
    args = parser.parse_args()
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    state_dir = args.state_dir or home / "skill-state" / "gemini-plain-language"
    try:
        key = project_key(args.project)
        state_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        with closing(sqlite3.connect(state_dir / "sessions.sqlite3", timeout=10)) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS projects (
                project TEXT PRIMARY KEY, url TEXT UNIQUE, owner TEXT, expires INTEGER NOT NULL DEFAULT 0
            )""")
            with db:
                result = session(db, key, args)
    except sqlite3.IntegrityError:
        result = {"status": "error", "message": "That conversation is already bound to another project."}
    except (OSError, ValueError, sqlite3.Error) as error:
        result = {"status": "error", "message": str(error)}
    print(json.dumps(result, ensure_ascii=True))
    return 1 if result["status"] == "error" else 0


if __name__ == "__main__":
    sys.exit(main())
