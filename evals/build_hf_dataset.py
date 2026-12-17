#!/usr/bin/env python3
"""Build the Hugging Face dataset files from one judged run.

RUN is a folder under evals/results/ with baseline/ and skill/ answers.
The scores and quoted errors are read from docs/results/results.csv and
docs/results/marks.csv, which build_results_page.py writes for the same run,
so run that first. Writes pairs.jsonl, judgings.jsonl, marks.jsonl and
triggers.jsonl to OUT (default hf/sibawayh-eval/). The dataset card
(README.md in OUT) is written by hand and is not touched.

Usage: python3 evals/build_hf_dataset.py evals/results/2026-11-25 [OUT]
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

CATS = ["grammar", "spelling", "translationese", "register", "formatting"]
MODES = ["baseline", "skill"]


def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("%s: %d rows" % (os.path.relpath(path, ROOT), len(rows)))


def judgings(scores):
    rows = []
    for s in scores:
        r = {"id": s["id"], "task_type": s["task_type"],
             "judging": int(s["judging"]), "answer": s["answer"],
             "words": int(s["words"])}
        for c in CATS:
            r[c] = int(s[c])
        r["errors"] = sum(r[c] for c in CATS)
        # The judge counts over-corrections only in the answer with the skill.
        r["over_corrections"] = int(s["over_corrections"]) if s["over_corrections"] else None
        r["preferred"] = s["preferred"]
        rows.append(r)
    return rows


def pairs(run, prompts, jrows):
    by = {}
    for j in jrows:
        by.setdefault((j["id"], j["answer"]), []).append(j)
    rows = []
    for p in prompts:
        r = {"id": p["id"], "task_type": p["task_type"],
             # Ids 01-10 of each task were used while the skill was developed.
             "used_in_development": int(p["id"].rsplit("-", 1)[1]) <= 10,
             "prompt": p["prompt"]}
        for m in MODES:
            with open(os.path.join(run, m, p["id"] + ".txt"), encoding="utf-8") as f:
                r[m + "_answer"] = f.read()
        for m in MODES:
            js = sorted(by[(p["id"], m)], key=lambda j: j["judging"])
            r[m + "_words"] = js[0]["words"]
            r[m + "_errors"] = [j["errors"] for j in js]
            if m == "baseline":
                r["preferred"] = [j["preferred"] for j in js]
        rows.append(r)
    return rows


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 2
    run = argv[0]
    out = argv[1] if len(argv) > 1 else os.path.join(ROOT, "hf", "sibawayh-eval")
    os.makedirs(out, exist_ok=True)

    prompts = read_tsv(os.path.join(HERE, "prompts.tsv"))
    jrows = judgings(read_csv(os.path.join(ROOT, "docs", "results", "results.csv")))
    prows = pairs(run, prompts, jrows)
    write_jsonl(os.path.join(out, "pairs.jsonl"), prows)
    write_jsonl(os.path.join(out, "judgings.jsonl"), jrows)
    write_jsonl(os.path.join(out, "marks.jsonl"),
                read_csv(os.path.join(ROOT, "docs", "results", "marks.csv")))
    write_jsonl(os.path.join(out, "triggers.jsonl"),
                read_tsv(os.path.join(HERE, "triggers.tsv")))

    for m in MODES:
        words = sum(r[m + "_words"] for r in prows)
        per100 = [100.0 * sum(r[m + "_errors"][i] for r in prows) / words for i in range(3)]
        print("%s: %d words, errors per 100 words %s" %
              (m, words, ", ".join("%.2f" % x for x in per100)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
