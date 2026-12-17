"""What the page calls: run the checker and return JSON.

Runs in the browser under Pyodide; archeck/ and data/ are unpacked next to
this file from checker.zip (see hf/build_space.py).
"""
import json

from archeck import engine
from archeck.text import line_col

LABELS = {"fix": "safe fix", "error": "error", "warn": "warning", "info": "note"}
RANK = {"error": 0, "fix": 1, "warn": 2, "info": 3}


def pieces(text, findings):
    """The text as [piece, kind or None] pairs. Where findings overlap, the
    most severe one is shown; the table lists them all."""
    chosen, end = [], -1
    for f in sorted(findings, key=lambda f: (f.start, RANK[f.severity])):
        if f.start >= end and f.end > f.start:
            chosen.append(f)
            end = f.end
    out, at = [], 0
    for f in chosen:
        if f.start > at:
            out.append([text[at:f.start], None])
        out.append([text[f.start:f.end], f.severity])
        at = f.end
    if at < len(text):
        out.append([text[at:], None])
    return out


def run(text, digits="auto"):
    findings = engine.check(text, digits=digits)
    rows = []
    for f in findings:
        line, col = line_col(text, f.start)
        rows.append({"at": "%d:%d" % (line, col), "severity": f.severity, "kind": LABELS[f.severity],
                     "rule": f.rule, "text": text[f.start:f.end],
                     "suggestion": f.suggestion or "", "message": f.message})
    return json.dumps({"pieces": pieces(text, findings), "rows": rows,
                       "fixed": engine.fix_text(text, digits=digits)}, ensure_ascii=False)
