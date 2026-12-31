"""TextRank: sentences vote for the sentences they resemble.

A sentence is important if important sentences are similar to it. That sounds circular, and it is. It is the same idea
as Google's PageRank for web pages, and the same trick solves it: give everyone an equal score, let the votes flow, and
repeat until nothing changes.
"""
import math

import numpy as np

from .text import key_words


def similarity(sentences):
    """Shared words, divided by the sentence lengths so that long sentences do not win just by being long."""
    sets = [set(key_words(s)) for s in sentences]
    n = len(sets)
    table = np.zeros((n, n))
    for i in range(n):
        for j in range(i):
            if len(sets[i]) > 1 and len(sets[j]) > 1:
                table[i, j] = table[j, i] = len(sets[i] & sets[j]) / (math.log(len(sets[i])) + math.log(len(sets[j])))
    return table


def rank(votes, keep=0.85, favour=None, rounds=100, tolerance=1e-8):
    """The votes flow until the scores settle.

    keep: at each step this share of the score follows the votes. The rest is handed out again, which stops
    the score from getting stuck in one corner. favour says who gets that share (everyone equally if None).
    """
    n = len(votes)
    favour = np.ones(n) / n if favour is None else favour / favour.sum()
    out = votes.sum(1, keepdims=True)
    flow = np.where(out > 0, votes / np.where(out > 0, out, 1), 1 / n)  # a sentence like no other votes for everyone
    score = np.ones(n) / n
    for _ in range(rounds):
        new = (1 - keep) * favour + keep * score @ flow
        if np.abs(new - score).sum() < tolerance:
            return new
        score = new
    return score


def summarise(sentences, n=3, early=0.0):
    """Pick the n best sentences, in their original order. early > 0 gives sentences near the start a head start."""
    if len(sentences) <= n:
        return list(range(len(sentences)))
    favour = 1 / (1 + np.arange(len(sentences))) ** early
    score = rank(similarity(sentences), favour=favour)
    return sorted(np.argsort(-score, kind="stable")[:n].tolist())
