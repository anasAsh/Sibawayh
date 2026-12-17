#!/usr/bin/env python3
"""Check the hand-made collocation table against clean Arabic text (Arabic
Wikipedia featured articles), and list the text's own most common two-word
collocations as candidates to read.

A collocation here is a pair of adjacent content words that occurs far more
often than its two words would by chance (log-likelihood, G²) and in many
different articles, so a pair that one article repeats does not qualify.
Words are compared without diacritics and without a leading ال (and و/ف/ب/ل/ك
before that ال), so الأمطار الغزيرة and أمطار غزيرة count together.

Usage: python3 evals/build_collocations.py --verify DIR [DIR ...]
       python3 evals/build_collocations.py [--top 500] [--min 8] [--files 10]
                                           DIR [DIR ...]
--verify prints, for every row of collocations.tsv, how often the wrong and
the right pairing occur in the text, and exits 1 if a wrong pairing occurs.
Without it the candidates go to stdout as TSV. Nothing is written to the
skill: on encyclopedic text the top of the list is names, dates and terms
(الولايات المتحدة، القرن العشرين), so it is raw material, not data to ship.
"""
import argparse
import math
import os
import re
import sys
from collections import Counter, defaultdict

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
from corpus_check import files  # noqa: E402

_DIAC = re.compile("[ً-ٰٟـ]")
_WORD = re.compile("[ء-ي]+")
# A run of words with nothing but spaces between them: a pair never spans
# punctuation, a digit or a Latin word.
_RUN = re.compile("[ء-ي]+(?:[ \t]+[ء-ي]+)+")
_ARTICLE = re.compile("^(?:[وف]?(?:[بك]?ال|لل))(?=[ء-ي]{3})")

# Particles, pronouns, prepositions, auxiliaries and other words that pair
# with everything. A pair containing one of them is grammar, not a collocation.
_STOP = frozenset("""
في من إلى الى على عن مع بين حتى منذ خلال عند لدى نحو حول دون بدون ضد عبر قبل بعد
تحت فوق أمام خلف وراء ضمن حسب مثل غير سوى كل بعض أي أحد إحدى جميع كافة معظم أغلب
عدة عدد نفس ذات أن إن أنه إنه أنها إنها أنهم بأن لأن كأن لكن لكنه لكنها أو أم ثم
بل لا لم لن ما ماذا متى أين كيف هل قد لقد سوف إذ إذا لو لولا إلا كما كذلك أيضا
هو هي هم هن هما أنا نحن أنت هذا هذه ذلك تلك هؤلاء أولئك الذي التي الذين اللذين
اللتين اللذان اللتان كان كانت كانوا يكون تكون ليس ليست أصبح أصبحت صار ظل بدأ
بدأت تم يتم قام قامت وهو وهي وكان وكانت وقد ولم ولا وفي ومن وعلى وإلى وأن وما
فإن فقد فقط حيث حين بينما عندما لما كلما مما عما فيما فيه فيها منه منها به بها
له لها لهم عليه عليها إليه إليها عنه عنها معه معها لدي أكثر أقل أول أخرى آخر
الآخر الأخرى أحدى هناك هنا الآن اليوم أمس جدا تقريبا حوالي يمكن يجب ينبغي ذا
ذو ذي ذات أبو أبي ابن بن بنت عبد آل أم التى او اى الى فى
""".split())


def _norm(word):
    return _ARTICLE.sub("", word)


def _runs(path):
    with open(path, encoding="utf-8") as f:
        text = _DIAC.sub("", f.read())
    for m in _RUN.finditer(text):
        yield [_norm(w) for w in m.group().split()]


def count(paths):
    """Word counts, pair counts and the number of files each pair occurs in."""
    words, pairs, spread = Counter(), Counter(), defaultdict(set)
    for n, path in enumerate(files(paths)):
        for run in _runs(path):
            words.update(run)
            for a, b in zip(run, run[1:]):
                pairs[a, b] += 1
                spread[a, b].add(n)
    return words, pairs, {k: len(v) for k, v in spread.items()}


def _g2(k11, k1_, k_1, n):
    """Log-likelihood ratio of a pair seen k11 times, its words k1_ and k_1."""
    k12, k21 = k1_ - k11, k_1 - k11
    k22 = n - k11 - k12 - k21
    total = 0.0
    for obs, row, col in ((k11, k1_, k_1), (k12, k1_, n - k_1),
                          (k21, n - k1_, k_1), (k22, n - k1_, n - k_1)):
        if obs > 0:
            total += obs * math.log(obs * n / (row * col))
    return 2 * total


def collocations(words, pairs, spread, top, min_count, min_files):
    n = sum(pairs.values())
    first, second = Counter(), Counter()
    for (a, b), k in pairs.items():
        first[a] += k
        second[b] += k
    rows = []
    for (a, b), k in pairs.items():
        if k < min_count or spread[a, b] < min_files:
            continue
        if a in _STOP or b in _STOP or len(a) < 3 or len(b) < 3 or a == b:
            continue
        # Only pairs seen more often than chance; G² alone is two-sided.
        if k * n <= first[a] * second[b]:
            continue
        rows.append((_g2(k, first[a], second[b], n), a, b, k, spread[a, b]))
    rows.sort(key=lambda r: (-r[0], r[1], r[2]))
    return rows[:top]


def write(rows, out=sys.stdout):
    out.write("first\tsecond\tcount\tfiles\tscore\n")
    for score, a, b, k, nfiles in rows:
        out.write("%s\t%s\t%d\t%d\t%d\n" % (a, b, k, nfiles, round(score)))


def verify(pairs):
    """Print corpus counts for each wrong and right pairing in collocations.tsv."""
    sys.path.insert(0, os.path.join(os.path.dirname(_HERE), "skills", "sibawayeh", "scripts"))
    from archeck.data import load_tsv  # noqa: E402

    def seen(phrase):
        ws = [_norm(w) for w in _WORD.findall(_DIAC.sub("", phrase))]
        if len(ws) < 2:
            return None
        return min(pairs[a, b] for a, b in zip(ws, ws[1:]))

    bad = 0
    for row in load_tsv("collocations.tsv"):
        wrong, right = seen(row["wrong"]), seen(row["right"])
        flag = ""
        if wrong:
            flag = "  <-- the wrong pairing occurs in clean text"
            bad += 1
        print("%s\t%s\t%s\t%s%s" % (row["wrong"], wrong, row["right"], right, flag))
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--top", type=int, default=500)
    ap.add_argument("--min", type=int, default=8, help="minimum pair count")
    ap.add_argument("--files", type=int, default=10, help="minimum number of files")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    words, pairs, spread = count(args.paths)
    if args.verify:
        return 1 if verify(pairs) else 0
    write(collocations(words, pairs, spread, args.top, args.min, args.files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
