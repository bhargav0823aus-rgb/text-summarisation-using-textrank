import numpy as np
import pytest

from shortener.evaluate import best_possible
from shortener.rouge import longest_shared, prepare, rouge, rouge_n
from shortener.text import split_sentences
from shortener.textrank import rank, similarity, summarise

STORY = ["A storm hit the coast on Friday.", "The storm cut power to homes along the coast.", "My aunt likes tea.",
         "Crews restored power to most homes by Sunday after the storm.", "Bananas are yellow."]


def test_rank_solves_its_own_equation():
    votes = np.array([[0, 2, 1.0], [2, 0, 0], [1, 0, 0]])
    s = rank(votes)
    flow = votes / votes.sum(1, keepdims=True)
    assert s == pytest.approx(0.05 + 0.85 * s @ flow, abs=1e-6) and s.sum() == pytest.approx(1) and s.argmax() == 0


def test_equal_votes_give_equal_scores():
    assert rank(np.ones((4, 4))) == pytest.approx([0.25] * 4)
    assert rank(np.zeros((3, 3))) == pytest.approx([1 / 3] * 3)  # nobody is similar to anybody


def test_picks_the_sentences_that_belong_together():
    assert summarise(STORY, 3) == [0, 1, 3]


def test_a_head_start_moves_the_choice_forward():
    assert summarise(["Alpha beta.", "Gamma delta.", "Epsilon zeta.", "Eta theta."], 1, early=2) == [0]


def test_similarity_by_hand():
    s = similarity(["storm hit coast", "storm cut power coast"])
    assert s[0, 1] == s[1, 0] == pytest.approx(2 / (np.log(3) + np.log(4))) and s[0, 0] == 0


def test_rouge_by_hand():
    a, b = "the cat sat".split(), "the cat ate the fish".split()
    assert rouge_n(a, b, 1) == pytest.approx(2 * 2 / (3 + 5))  # the, cat
    assert rouge_n(a, b, 2) == pytest.approx(2 * 1 / (2 + 4))  # "the cat"
    assert longest_shared("a b c d e".split(), "a x c e".split()) == 3
    assert rouge("Police rescued two people", "Police rescue two people") == pytest.approx((1, 1, 1))
    assert rouge("nothing", "in common") == (0, 0, 0)


def test_the_ceiling_is_never_below_the_first_sentences():
    ref = "Crews restored power by Sunday. A storm hit the coast."
    best = best_possible(STORY, ref)
    score = lambda ids: sum(rouge_n(prepare(" ".join(STORY[i] for i in ids)), prepare(ref), n) for n in (1, 2))
    assert score(best) >= score([0, 1, 2]) and set(best) == {0, 3}


def test_sentences():
    assert split_sentences('Dr. Lee spoke to J. Smith. "It works," she said. Did it cost 3.5 dollars? Yes!') == [
        "Dr. Lee spoke to J. Smith.", '"It works," she said.', "Did it cost 3.5 dollars?", "Yes!"]
