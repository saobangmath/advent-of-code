#!/usr/bin/env python3
"""Advent of Code helper: login (via GitHub in browser), fetch input, submit answers.

Setup once:
  python submit.py login

Usage:
  python submit.py login
  python submit.py input 2026 3
  python submit.py answer 2026 3 1 42
  python submit.py answer 2026 3 2 --run 2026/d3/main.py
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

try:
    import requests
except ImportError:
    print("Install deps: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)

ROOT = Path(__file__).resolve().parent
SESSION_FILE = ROOT / ".aoc_session"
USER_AGENT = "github.com/andytran/advent-of-code submit.py by contact via github"
GITHUB_LOGIN = "https://adventofcode.com/auth/github"


def save_session(token: str) -> None:
    SESSION_FILE.write_text(token.strip() + "\n")
    print(f"Saved session → {SESSION_FILE}")


def session_token() -> str:
    token = os.environ.get("AOC_SESSION", "").strip()
    if token:
        return token
    for path in (SESSION_FILE, Path.home() / ".config" / "aoc" / "session"):
        if path.is_file() and (token := path.read_text().strip()):
            return token
    print("Missing session. Run: python submit.py login", file=sys.stderr)
    sys.exit(1)


def headers() -> dict[str, str]:
    return {
        "Cookie": f"session={session_token()}",
        "User-Agent": USER_AGENT,
    }


def cookie_from_browsers() -> str | None:
    try:
        import browser_cookie3
    except ImportError:
        print("Install browser-cookie3: pip install browser-cookie3", file=sys.stderr)
        return None

    loaders = []
    for name in ("chrome", "chromium", "firefox", "safari", "edge"):
        fn = getattr(browser_cookie3, name, None)
        if fn:
            loaders.append((name, fn))

    for name, loader in loaders:
        try:
            jar = loader(domain_name="adventofcode.com")
        except Exception as e:
            print(f"  skip {name}: {e}")
            continue
        for c in jar:
            if c.name == "session" and c.value:
                print(f"Found AoC session cookie in {name}")
                return c.value
    return None


def verify_session(token: str) -> bool:
    r = requests.get(
        "https://adventofcode.com/2026",
        headers={"Cookie": f"session={token}", "User-Agent": USER_AGENT},
        timeout=30,
    )
    return "Log Out" in r.text or "log out" in r.text.lower()


def cmd_login(_: argparse.Namespace) -> None:
    """Open GitHub OAuth in your browser, then pull the AoC session cookie."""
    print("Opening Advent of Code → GitHub login in your browser...")
    print("Complete the GitHub OAuth there (2FA if prompted).")
    webbrowser.open(GITHUB_LOGIN)

    print("\nWaiting for login, then reading cookie from your browser...")
    print("(Re-run `python submit.py login` anytime after you're logged in.)\n")

    for attempt in range(1, 5):
        token = cookie_from_browsers()
        print(token)
        if token and verify_session(token):
            save_session(token)
            print("Login OK.")
            return
        if attempt == 1:
            print("No valid cookie yet — finish GitHub login in the browser.")
        time.sleep(2)
        print(f"  retry {attempt}/30...")

    print(
        "Timed out. After logging in at adventofcode.com, run:\n"
        "  python submit.py login",
        file=sys.stderr,
    )
    sys.exit(1)


def fetch_input(year: int, day: int, out: Path | None = None) -> Path:
    url = f"https://adventofcode.com/{year}/day/{day}/input"
    r = requests.get(url, headers=headers(), timeout=30)
    if r.status_code != 200:
        print(f"Failed to fetch input ({r.status_code}): {r.text[:200]}", file=sys.stderr)
        sys.exit(1)
    if "Please don't repeatedly request" in r.text:
        print("AoC asked not to request yet — puzzle may not be unlocked.", file=sys.stderr)
        sys.exit(1)
    dest = out or ROOT / str(year) / f"d{day}" / "input.txt"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(r.text)
    print(f"Wrote {dest} ({len(r.text)} bytes)")
    return dest


def parse_verdict(html: str) -> str:
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()

    if "That's the right answer" in text:
        return "CORRECT"
    if "Did you already complete it" in text or "You don't seem to be solving the right level" in text:
        return "ALREADY DONE / WRONG LEVEL"
    if "You gave an answer too recently" in text:
        m = re.search(r"You have ([^.]+)\.? left to wait", text)
        wait = m.group(1) if m else "a bit"
        return f"RATE LIMITED — wait {wait}"
    if "not the right answer" in text:
        hint = ""
        if "too low" in text:
            hint = " (too low)"
        elif "too high" in text:
            hint = " (too high)"
        m = re.search(r"[Ww]ait ([^.]+)\.? before trying again", text)
        wait = f" — wait {m.group(1)}" if m else ""
        return f"WRONG{hint}{wait}"
    if "identify yourself" in text.lower():
        return "BAD SESSION COOKIE"
    return f"UNKNOWN — {text[:240]}"


def submit(year: int, day: int, part: int, answer: str, confirm: bool = True) -> str:
    if confirm:
        try:
            input(f"Submit {year} day {day} part {part} = {answer!r}? [Enter/Ctrl-C] ")
        except KeyboardInterrupt:
            print("\nAborted.")
            sys.exit(1)

    url = f"https://adventofcode.com/{year}/day/{day}/answer"
    r = requests.post(
        url,
        headers=headers(),
        data={"level": str(part), "answer": str(answer)},
        timeout=30,
    )
    verdict = parse_verdict(r.text)
    print(verdict)
    return verdict


def run_solution(script: Path, part: int | None = None) -> str:
    """Run script, or call part1()/part2() if part is set (no need to edit main)."""
    script = script.resolve()
    if part is not None:
        import importlib.util

        fn_name = f"part{part}"
        spec = importlib.util.spec_from_file_location("aoc_day", script)
        if spec is None or spec.loader is None:
            print(f"Cannot import {script}", file=sys.stderr)
            sys.exit(1)
        mod = importlib.util.module_from_spec(spec)
        # so open('input.txt') inside the solution resolves correctly
        sys.path.insert(0, str(script.parent))
        old_cwd = Path.cwd()
        try:
            os.chdir(script.parent)
            spec.loader.exec_module(mod)
            fn = getattr(mod, fn_name, None)
            if fn is None or not callable(fn):
                print(f"{script} has no callable {fn_name}()", file=sys.stderr)
                sys.exit(1)
            result = fn()
        finally:
            os.chdir(old_cwd)
            if sys.path and sys.path[0] == str(script.parent):
                sys.path.pop(0)
        if result is None:
            print(f"{fn_name}() returned None", file=sys.stderr)
            sys.exit(1)
        return str(result).strip()

    proc = subprocess.run(
        [sys.executable, str(script)],
        cwd=script.parent,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        print(proc.stderr or proc.stdout, file=sys.stderr)
        sys.exit(proc.returncode)
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    if not lines:
        print("Solution printed nothing.", file=sys.stderr)
        sys.exit(1)
    return lines[-1]


def cmd_input(args: argparse.Namespace) -> None:
    fetch_input(args.year, args.day)


def cmd_answer(args: argparse.Namespace) -> None:
    answer = args.answer
    if args.run:
        answer = run_solution(args.run.resolve(), part=args.part)
        print(f"Got answer from {args.run} part{args.part}(): {answer}")
    if answer is None:
        print("Provide answer or --run SCRIPT", file=sys.stderr)
        sys.exit(2)
    submit(args.year, args.day, args.part, answer, confirm=not args.yes)


def main() -> None:
    p = argparse.ArgumentParser(description="Advent of Code helper")
    sub = p.add_subparsers(dest="cmd", required=True)

    login_p = sub.add_parser("login", help="Log in via GitHub in browser; save session cookie")
    login_p.set_defaults(func=cmd_login)

    input_p = sub.add_parser("input", help="Download puzzle input")
    input_p.add_argument("year", type=int)
    input_p.add_argument("day", type=int)
    input_p.set_defaults(func=cmd_input)

    ans_p = sub.add_parser("answer", help="Submit an answer")
    ans_p.add_argument("year", type=int)
    ans_p.add_argument("day", type=int)
    ans_p.add_argument("part", type=int, choices=(1, 2))
    ans_p.add_argument("answer", nargs="?", help="Answer to submit")
    ans_p.add_argument("--run", type=Path, help="Run a .py solution; use last printed line")
    ans_p.add_argument("-y", "--yes", action="store_true", help="Skip confirmation")
    ans_p.set_defaults(func=cmd_answer)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
