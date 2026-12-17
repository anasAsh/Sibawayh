#!/usr/bin/env python3
"""Pack the checker for the Hugging Face Space.

The Space (hf/sibawayh-space) is a static page that runs the checker in the
browser with Pyodide and, for a signed-in visitor, has an open model write
with the skill. Git keeps only the page. Built here from the skill, so the
Space always runs the same code and rules as the skill:
  checker.zip   the checker and its word lists
  skill.md      SKILL.md and the references given to the model

Usage: python3 hf/build_space.py [OUT]
"""
import os
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SKILL = os.path.join(ROOT, "skills", "sibawayeh")
SCRIPTS = os.path.join(SKILL, "scripts")
# The model cannot open files, so it gets the references that cover the
# self-review checklist. The rest are left out to keep each request small.
REFERENCES = ("grammar.md", "common-errors.md")


def skill_text():
    with open(os.path.join(SKILL, "SKILL.md"), encoding="utf-8") as f:
        text = f.read()
    parts = [text.split("---", 2)[2].strip()]  # without the front matter
    for name in REFERENCES:
        with open(os.path.join(SKILL, "references", name), encoding="utf-8") as f:
            parts.append("# File: references/%s\n\n%s" % (name, f.read().strip()))
    return "\n\n---\n\n".join(parts) + "\n"


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "sibawayh-space")
    with zipfile.ZipFile(os.path.join(out, "checker.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for name in ("archeck", "data"):
            for folder, _, files in sorted(os.walk(os.path.join(SCRIPTS, name))):
                for f in sorted(files):
                    if "__pycache__" in folder or f.endswith(".pyc"):
                        continue
                    path = os.path.join(folder, f)
                    z.write(path, os.path.relpath(path, SCRIPTS))
    with open(os.path.join(out, "skill.md"), "w", encoding="utf-8") as f:
        f.write(skill_text())
    shutil.copy(os.path.join(ROOT, "LICENSE"), os.path.join(out, "LICENSE"))
    print("wrote checker.zip, skill.md and LICENSE to %s" % out)


if __name__ == "__main__":
    main()
