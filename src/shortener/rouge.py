"""ROUGE: how much does a summary overlap with one written by a person?

ROUGE-1 counts shared words, ROUGE-2 counts shared word pairs, and ROUGE-L looks for the longest run of shared
words in the same order (gaps are allowed).
"""
from collections import Counter

from .stemmer import stem
from .text import words

_known = {}


def prepare(text):
    """Stems, so that "rescued" matches "rescue"."""
    return [_known.setdefault(w, stem(w)) if len(w) > 3 else w for w in words(text)]


def f1(shared, a, b):
    return 2 * shared / (a + b) if shared else 0.0


def rouge_n(a, b, n):
    x, y = (Counter(zip(*(t[i:] for i in range(n)))) for t in (a, b))
    return f1(sum((x & y).values()), sum(x.values()), sum(y.values()))


def longest_shared(a, b):
    """Length of the longest shared sequence, keeping one row of the table at a time."""
    row = [0] * (len(b) + 1)
    for x in a:
        above = 0
        for j, y in enumerate(b, 1):
            above, row[j] = row[j], above + 1 if x == y else max(row[j], row[j - 1])
    return row[-1]


def rouge(summary, reference):
    a, b = prepare(summary), prepare(reference)
    return rouge_n(a, b, 1), rouge_n(a, b, 2), f1(longest_shared(a, b), len(a), len(b))
