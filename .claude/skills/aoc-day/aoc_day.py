#!/usr/bin/env python3
"""Set up an Advent of Code day from its puzzle page on adventofcode.com.

    python3 .claude/skills/aoc-day/aoc_day.py [DAY] [--year YEAR] [--html FILE] [--stdout]

Writes or refreshes:
  README/NN.md      the puzzle as Markdown (regenerated on every run)
  README.md         the "- [NN - Title](./README/NN.md)" link
Creates only if missing (never overwrites):
  examples/NN.txt   the first example block in Part One
  inputs/NN.txt     your puzzle input (needs the session cookie)
  DayNN.cs          the solution stub
  Program.cs        the DayNN entry in the days array

DAY defaults to today's puzzle (puzzles unlock at midnight US Eastern).
The session cookie is read from $AOC_SESSION, then ~/.config/aocd/token.
Without it the page has Part One only, no answers, and no input download.
Rerun after solving Part One to pick up Part Two and the answer.

--html converts a saved page and skips the input download.
--stdout prints the README Markdown and writes nothing.
--ci is for the scheduled workflow: fail unless logged in, and skip the
     input download (inputs are gitignored, so CI has no use for it).
"""

import argparse
import datetime
import os
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

DEFAULT_YEAR = 2026
REPO_ROOT = Path(__file__).resolve().parents[3]
TOKEN_FILE = Path.home() / ".config" / "aocd" / "token"
BASE_URL = "https://adventofcode.com"
VOID_TAGS = {"br", "hr", "img", "input", "meta", "link", "wbr"}
BLOCK_TAGS = {"p", "pre", "ul", "ol", "blockquote", "div", "h1", "h2", "h3", "h4", "h5", "h6", "hr", "table"}
BOM = "﻿"

STUB = """\
public class Day{nn}(string name, string input, string example, string r1 = "", string r2 = "") : Day(name, input, example, r1, r2)
{{
    protected override string SolvePartOne()
    {{
        var result = 0;
        var input = Input.Input_MultiLineTextArray;

        return result.ToString();
    }}

    protected override string SolvePartTwo()
    {{
        var result = 0;
        var input = Input.Input_MultiLineTextArray;

        return result.ToString();
    }}
}}
"""


# ---------------------------------------------------------------- parsing

class Node:
    def __init__(self, tag, attrs=()):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []

    def classes(self):
        return (self.attrs.get("class") or "").split()

    def text(self):
        return "".join(c if isinstance(c, str) else c.text() for c in self.children)


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def find(node, tag):
    if isinstance(node, str):
        return None
    if node.tag == tag:
        return node
    for child in node.children:
        hit = find(child, tag)
        if hit is not None:
            return hit
    return None


def parse_main(html):
    builder = TreeBuilder()
    builder.feed(html)
    main = find(builder.root, "main")
    if main is None:
        sys.exit("No <main> element in the page; is this an AoC puzzle page?")
    return main


def articles(main):
    return [c for c in main.children
            if isinstance(c, Node) and c.tag == "article" and "day-desc" in c.classes()]


# ---------------------------------------------------------------- inline

def wrap(inner, marker):
    core = inner.strip()
    if not core:
        return inner
    lead = inner[: len(inner) - len(inner.lstrip())]
    trail = inner[len(inner.rstrip()):]
    return f"{lead}{marker}{core}{marker}{trail}"


def code_span(text):
    text = text.replace("\n", " ")
    ticks = "`"
    while ticks in text:
        ticks += "`"
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{ticks}{pad}{text}{pad}{ticks}"


def inline(node):
    if isinstance(node, str):
        # Collapse whitespace; stop GitHub from reading "<word" in prose as an HTML tag.
        return re.sub(r"<(?=[A-Za-z/!?])", "&lt;", re.sub(r"\s+", " ", node))
    inner = "".join(inline(c) for c in node.children)
    tag = node.tag
    if tag in ("em", "i"):
        return wrap(inner, "*")
    if tag in ("strong", "b"):
        return wrap(inner, "**")
    if tag == "code":
        # AoC highlights important values as <code><em>x</em></code>.
        real = [c for c in node.children if not (isinstance(c, str) and not c.strip())]
        highlighted = len(real) == 1 and isinstance(real[0], Node) and real[0].tag == "em"
        span = code_span(node.text())
        return f"*{span}*" if highlighted else span
    if tag == "a":
        href = node.attrs.get("href")
        if not href or not inner.strip():
            return inner
        return f"[{inner.strip()}]({urljoin(BASE_URL + '/', href)})"
    if tag == "br":
        return "<br>"
    return inner


# ---------------------------------------------------------------- blocks

def render_list(node, indent=""):
    lines, n = [], 0
    for li in node.children:
        if isinstance(li, str) or li.tag != "li":
            continue
        n += 1
        marker = f"{n}." if node.tag == "ol" else "-"
        text, nested = [], []
        for c in li.children:
            if isinstance(c, Node) and c.tag in ("ul", "ol"):
                nested.append(render_list(c, indent + " " * (len(marker) + 1)))
            elif isinstance(c, Node) and c.tag == "p":
                text.append(" " + inline(c) + " ")
            else:
                text.append(inline(c))
        lines.append(f"{indent}{marker} " + re.sub(r" +", " ", "".join(text)).strip())
        lines.extend(nested)
    return "\n".join(lines)


def block(node):
    tag = node.tag
    if tag == "p":
        text = inline(node).strip()
        return [text] if text else []
    if tag == "pre":
        body = node.text().rstrip("\n")
        fence = "```"
        while fence in body:
            fence += "`"
        return [f"{fence}\n{body}\n{fence}"]
    if tag in ("ul", "ol"):
        return [render_list(node)]
    if tag == "blockquote":
        quoted = "\n\n".join(blocks(node)).split("\n")
        return ["\n".join(f"> {l}" if l else ">" for l in quoted)]
    if tag == "hr":
        return ["---"]
    if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
        return [f"### {inline(node).strip()}"]
    return blocks(node)


def blocks(node):
    out, pending = [], []

    def flush():
        text = "".join(pending).strip()
        if text:
            out.append(text)
        pending.clear()

    for c in node.children:
        if isinstance(c, Node) and c.tag in BLOCK_TAGS:
            flush()
            out.extend(block(c))
        else:
            pending.append(inline(c))
    flush()
    return out


# ---------------------------------------------------------------- page

def convert(main):
    """Return (markdown, title, parts, answers) for a puzzle page's <main>."""
    out, title, parts, answers = [], "", 0, 0
    for c in main.children:
        if isinstance(c, str):
            continue
        if c.tag == "article" and "day-desc" in c.classes():
            parts += 1
            h2 = next((x for x in c.children if isinstance(x, Node) and x.tag == "h2"), None)
            heading = inline(h2).strip() if h2 is not None else ""
            body_node = Node("div")
            body_node.children = [x for x in c.children if x is not h2]
            body = blocks(body_node)
            if parts == 1:
                title = heading
                # Day 1 opens with the event-wide intro; Part One starts after it.
                split = next((i + 1 for i, b in enumerate(body)
                              if b.startswith("Collect stars by solving puzzles")), 0)
                out.append(f"# {heading}")
                out.extend(body[:split])
                out.append("## --- Part One ---")
                out.extend(body[split:])
            else:
                out.append(f"## {heading}")
                out.extend(body)
        elif c.tag == "p":
            text = re.sub(r"\s+", " ", c.text()).strip()
            if text.startswith("Your puzzle answer was"):
                answers += 1
                out.append(f"<!-- {text.replace('--', '- -')} -->")
            elif "day-success" in c.classes():
                out.append(text)

    if not parts:
        sys.exit("No puzzle text found on the page.")
    return "\n\n".join(out) + "\n", title, parts, answers


def first_example(main):
    """Text of the first <pre> block in Part One, which is almost always the example input."""
    arts = articles(main)
    pre = find(arts[0], "pre") if arts else None
    if pre is None:
        return None
    text = pre.text()
    return text if text.endswith("\n") else text + "\n"


# ---------------------------------------------------------------- network

def read_session():
    session = os.environ.get("AOC_SESSION", "").strip()
    if not session and TOKEN_FILE.exists():
        session = TOKEN_FILE.read_text().strip()
    return session


def get(url, session):
    headers = {"User-Agent": os.environ.get("AOC_USER_AGENT", "aoc-day/1.0")}
    if session:
        headers["Cookie"] = f"session={session}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read().decode("utf-8")


def fetch_page(year, day, session, strict=False):
    url = f"{BASE_URL}/{year}/day/{day}"
    if not session:
        print(f"warning: no session cookie ($AOC_SESSION or {TOKEN_FILE}); "
              "only Part One is public, and answers and the input can't be fetched.", file=sys.stderr)
    try:
        html = get(url, session)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            sys.exit(f"Day {day} isn't unlocked yet ({url}).")
        sys.exit(f"{url}: HTTP {e.code}")
    except urllib.error.URLError as e:
        sys.exit(f"{url}: {e.reason}")
    if session and "please identify yourself" in html:
        if strict:
            sys.exit("The session cookie was rejected (expired?); refresh the AOC_SESSION secret.")
        print("warning: the session cookie was rejected (expired?); got the logged-out page.",
              file=sys.stderr)
    return html


# ---------------------------------------------------------------- files

def rel(path):
    return path.relative_to(REPO_ROOT).as_posix()


def report(path, status):
    print(f"{rel(path):<18} {status}")


def create_once(path, content, how="created"):
    if path.exists():
        report(path, "exists, left alone")
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    report(path, how)
    return True


def write_readme(day, markdown, parts, answers):
    path = REPO_ROOT / "README" / f"{day:02d}.md"
    path.parent.mkdir(exist_ok=True)
    before = path.read_text(encoding="utf-8") if path.exists() else None
    if before != markdown:
        path.write_text(markdown, encoding="utf-8")
    status = "unchanged" if before == markdown else ("updated" if before else "created")
    part_names = "Part One" if parts == 1 else "Parts One and Two"
    report(path, f"{status} ({part_names}, {answers} answer(s))")


def update_index(day, name):
    path = REPO_ROOT / "README.md"
    original = path.read_text(encoding="utf-8")
    lines = original.splitlines()
    entry = f"- [{day:02d} - {name}](./README/{day:02d}.md)"
    pattern = re.compile(r"^- \[(\d+) - .*\]\(\./README/\d+\.md\)\s*$")
    entries = [(i, int(m.group(1))) for i, l in enumerate(lines) if (m := pattern.match(l))]

    existing = next((i for i, d in entries if d == day), None)
    if existing is not None:
        lines[existing] = entry
    else:
        before = [i for i, d in entries if d < day]
        if before:
            pos = before[-1] + 1
        elif entries:
            pos = entries[0][0]
        else:
            if lines and lines[-1].strip():
                lines.append("")
            pos = len(lines)
        lines.insert(pos, entry)

    updated = "\n".join(lines) + ("\n" if original.endswith("\n") or not original else "")
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        report(path, f"linked day {day:02d}")
    else:
        report(path, "unchanged")


def write_input(year, day, session):
    path = REPO_ROOT / "inputs" / f"{day:02d}.txt"
    if path.exists():
        report(path, "exists, left alone")
        return
    if not session:
        report(path, "skipped (no session cookie)")
        return
    url = f"{BASE_URL}/{year}/day/{day}/input"
    try:
        data = get(url, session)
    except (urllib.error.HTTPError, urllib.error.URLError) as e:
        report(path, f"download failed ({getattr(e, 'code', None) or e.reason})")
        return
    path.parent.mkdir(exist_ok=True)
    path.write_text(data, encoding="utf-8")
    report(path, f"downloaded ({len(data.splitlines())} lines)")


def register_day(day, name):
    """Add `new DayNN(...)` to the days array in Program.cs, in day order."""
    path = REPO_ROOT / "Program.cs"
    raw = path.read_text(encoding="utf-8")
    bom = BOM if raw.startswith(BOM) else ""
    lines = raw[len(bom):].split("\n")

    entry_re = re.compile(r"^(\s*)new Day(\d+)\(")
    entries = [(i, int(m.group(2)), m.group(1)) for i, l in enumerate(lines) if (m := entry_re.match(l))]
    if any(d == day for _, d, _ in entries):
        report(path, f"Day{day:02d} already registered")
        return

    indent = entries[0][2] if entries else "    "
    nn = f"{day:02d}"
    label = f'"Day {nn}: {name}",'
    # Pad the name so the file names line up with the existing entries.
    line = f'{indent}new Day{nn}({label.ljust(28)} "{nn}.txt", "{nn}.txt",     "", ""),'

    before = [i for i, d, _ in entries if d < day]
    if before:
        pos = before[-1] + 1
    elif entries:
        pos = entries[0][0]
    else:
        start = next((i for i, l in enumerate(lines) if re.search(r"\bdays\s*=\s*new\s+IDay\[\]", l)), None)
        close = next((i for i in range(start or 0, len(lines)) if lines[i].strip() == "};"), None)
        if start is None or close is None:
            report(path, "couldn't find the days array; add the entry by hand")
            return
        pos = close
    lines.insert(pos, line)
    path.write_text(bom + "\n".join(lines), encoding="utf-8")
    report(path, f"registered Day{nn}")


# ---------------------------------------------------------------- main

def default_day(year):
    now = datetime.datetime.now(ZoneInfo("America/New_York"))
    if now.year == year and now.month == 12 and 1 <= now.day <= 12:
        return now.day
    sys.exit("No puzzle unlocked today; pass the day number.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("day", nargs="?", type=int, help="puzzle day (default: today's)")
    ap.add_argument("--year", type=int, default=DEFAULT_YEAR)
    ap.add_argument("--html", type=Path, help="convert a saved page instead of downloading it")
    ap.add_argument("--stdout", action="store_true", help="print the README Markdown and write nothing")
    ap.add_argument("--ci", action="store_true", help="fail unless logged in; skip the input download")
    args = ap.parse_args()

    html = args.html.read_text(encoding="utf-8") if args.html else None
    day = args.day
    if day is None and html is not None:
        m = re.search(r"--- Day (\d+):", html)
        day = int(m.group(1)) if m else None
    if day is None:
        day = default_day(args.year)

    session = read_session()
    if args.ci and not session:
        sys.exit("--ci needs the AOC_SESSION secret.")
    if html is None:
        html = fetch_page(args.year, day, session, strict=args.ci)

    main_node = parse_main(html)
    markdown, title, parts, answers = convert(main_node)
    if args.stdout:
        sys.stdout.write(markdown)
        return

    m = re.search(r"Day\s+\d+:\s*(.*?)\s*-*\s*$", title)
    name = m.group(1) if m else title.strip("- ")
    nn = f"{day:02d}"

    write_readme(day, markdown, parts, answers)
    update_index(day, name)

    example = first_example(main_node)
    if example is None:
        report(REPO_ROOT / "examples" / f"{nn}.txt", "no example block found; add it by hand")
    else:
        create_once(REPO_ROOT / "examples" / f"{nn}.txt", example, "created from the first example block")

    if args.html or args.ci:
        report(REPO_ROOT / "inputs" / f"{nn}.txt", f"skipped ({'--html' if args.html else '--ci'})")
    else:
        write_input(args.year, day, session)

    create_once(REPO_ROOT / f"Day{nn}.cs", STUB.format(nn=nn))
    register_day(day, name)


if __name__ == "__main__":
    main()
