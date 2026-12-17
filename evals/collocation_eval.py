#!/usr/bin/env python3
"""Score the pairing prompts: did each answer use the pairing found in print?

Usage: python3 evals/collocation_eval.py [--outputs evals/outputs]
Reads prompts-collocation.tsv and outputs/<mode>/<id>.txt (written by
generate.py --prompts prompts-collocation.tsv). For each mode it counts the
answers that contain the expected pairing word (expect), the answers that
contain the wrong one (avoid), and the answers the checker's collocation rule
flags. expect and avoid are regular expressions, matched without diacritics.
"""
import argparse
import os
import re
import sys

import _common as c

sys.path.insert(0, os.path.join(c.SKILL_DIR, "scripts"))
from archeck.engine import check  # noqa: E402

_DIAC = re.compile("[ً-ٰٟ]")


def score(prompts, out_dir):
    """(answered, with expect, with avoid, flagged, ids that used avoid)."""
    answered = good = bad = flagged = 0
    slips = []
    for p in prompts:
        path = os.path.join(out_dir, p["id"] + ".txt")
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            text = f.read()
        plain = _DIAC.sub("", text)
        answered += 1
        good += bool(re.search(p["expect"], plain))
        if re.search(p["avoid"], plain):
            bad += 1
            slips.append(p["id"])
        flagged += any(f.rule == "collocation" for f in check(text))
    return answered, good, bad, flagged, slips


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--outputs", default=os.path.join(c.HERE, "outputs"))
    a = ap.parse_args(argv)
    prompts = c.read_tsv(os.path.join(c.HERE, "prompts-collocation.tsv"))
    print("%-10s %8s %8s %8s %8s  %s" % ("mode", "answered", "expected", "wrong", "flagged",
                                       "wrong in"))
    for mode in ("baseline", "skill"):
        answered, good, bad, flagged, slips = score(prompts, os.path.join(a.outputs, mode))
        print("%-10s %8d %8d %8d %8d  %s" % (mode, answered, good, bad, flagged,
                                           " ".join(slips)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
