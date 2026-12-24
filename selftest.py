#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""poster-vector-trace-kit self-test (no Illustrator required).

1. every python script compiles
2. SKILL.md has valid frontmatter (name / description)
3. both references exist and are non-empty
4. the three scripts referenced in SKILL.md exist
5. no personal paths / identity strings leaked in
"""
import os
import py_compile
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
FORBIDDEN = ["时间轮回", "许志源", "湖南软件", "C:/Users/", "C:\\Users\\", "E:/ai", "F:/.dsh", ".workbuddy"]
REFS = ["workflow.md", "illustrator-trace-notes.md"]
SCRIPTS = ["ai_trace_geometry.py", "erase_boxes.py", "render_svg_preview.py"]

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

failures = []


def check(name, fn):
    try:
        fn()
    except Exception as exc:  # noqa: BLE001
        failures.append(name)
        print("  FAIL  %s" % name)
        print("        %s" % exc)
    else:
        print("  PASS  %s" % name)


def require(cond, msg):
    if not cond:
        raise AssertionError(msg)


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def t_compile():
    d = os.path.join(ROOT, "scripts")
    for f in sorted(os.listdir(d)):
        if f.endswith(".py"):
            py_compile.compile(os.path.join(d, f), doraise=True)


def t_frontmatter():
    text = read("SKILL.md")
    require(text.startswith("---"), "SKILL.md missing frontmatter")
    head = text.split("---", 2)[1]
    for key in ("name:", "description:"):
        require(key in head, "frontmatter missing %s" % key)
    require("name: poster-vector-trace-kit" in head, "unexpected skill name")


def t_refs():
    for r in REFS:
        p = os.path.join(ROOT, "references", r)
        require(os.path.exists(p) and os.path.getsize(p) > 200, "missing or empty reference: %s" % r)


def t_scripts():
    for s in SCRIPTS:
        p = os.path.join(ROOT, "scripts", s)
        require(os.path.exists(p) and os.path.getsize(p) > 200, "missing script: %s" % s)
    skill = read("SKILL.md")
    for s in SCRIPTS:
        require(s in skill, "SKILL.md does not mention %s" % s)


def t_key_route():
    skill = read("SKILL.md")
    for token in ("技术绘图", "expandTracing", "技术", "描摹"):
        require(token in skill or token in read("references/illustrator-trace-notes.md"),
                "route doc missing key token: %s" % token)


def t_no_leaks():
    hits = []
    for dirpath, _dirs, files in os.walk(ROOT):
        if ".git" in dirpath:
            continue
        for f in files:
            if f == os.path.basename(__file__) or f == "LICENSE":
                continue
            p = os.path.join(dirpath, f)
            try:
                text = open(p, encoding="utf-8").read()
            except UnicodeDecodeError:
                continue
            for bad in FORBIDDEN:
                if bad in text:
                    hits.append("%s <- %s" % (os.path.relpath(p, ROOT), bad))
    require(not hits, "leaks: " + "; ".join(hits))


def main():
    print("poster-vector-trace-kit self-test")
    print()
    check("python scripts compile", t_compile)
    check("SKILL.md frontmatter", t_frontmatter)
    check("two references present", t_refs)
    check("three scripts present", t_scripts)
    check("traces route documented", t_key_route)
    check("no personal paths", t_no_leaks)
    print()
    if failures:
        print("FAILED %d check(s): %s" % (len(failures), ", ".join(failures)))
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())