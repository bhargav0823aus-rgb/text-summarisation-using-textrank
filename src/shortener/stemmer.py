"""The Porter stemmer (1980): cut word endings with five ordered steps of rules.

Many rules depend on the "measure" m, which counts how often vowels are followed by consonants.
tree has m=0, trouble has m=1, oaten has m=2. A higher m means enough word is left to cut safely.
"""


def is_consonant(w, i):
    if w[i] in "aeiou":
        return False
    return not (w[i] == "y" and i > 0 and is_consonant(w, i - 1))  # y is a vowel after a consonant: "sky"


def measure(stem):
    shape = "".join("c" if is_consonant(stem, i) else "v" for i in range(len(stem)))
    return sum(shape[i:i + 2] == "vc" for i in range(len(shape) - 1))


def has_vowel(stem):
    return any(not is_consonant(stem, i) for i in range(len(stem)))


def ends_double(w):
    return len(w) > 1 and w[-1] == w[-2] and is_consonant(w, len(w) - 1)


def ends_cvc(w):
    """Consonant, vowel, consonant, as in "hop". Tells us to put an e back: hoping -> hope is wrong, filing -> file."""
    n = len(w)
    return n > 2 and is_consonant(w, n - 1) and not is_consonant(w, n - 2) and is_consonant(w, n - 3) and w[-1] not in "wxy"


STEP2 = [("ational", "ate"), ("tional", "tion"), ("enci", "ence"), ("anci", "ance"), ("izer", "ize"), ("bli", "ble"),
         ("alli", "al"), ("entli", "ent"), ("eli", "e"), ("ousli", "ous"), ("ization", "ize"), ("ation", "ate"), ("ator", "ate"),
         ("alism", "al"), ("iveness", "ive"), ("fulness", "ful"), ("ousness", "ous"), ("aliti", "al"), ("iviti", "ive"),
         ("biliti", "ble"), ("logi", "log")]
STEP3 = [("icate", "ic"), ("ative", ""), ("alize", "al"), ("iciti", "ic"), ("ical", "ic"), ("ful", ""), ("ness", "")]
STEP4 = ["al", "ance", "ence", "er", "ic", "able", "ible", "ant", "ement", "ment", "ent", "ou", "ism", "ate", "iti", "ous", "ive", "ize"]


def _replace(w, rules):
    """Use the longest ending that matches, and only if enough word is left."""
    for end, new in sorted(rules, key=lambda r: -len(r[0])):
        if w.endswith(end):
            return w[:-len(end)] + new if measure(w[:-len(end)]) > 0 else w
    return w


def stem_steps(word):
    """Returns the word after each step, so that you can watch it shrink."""
    w = word.lower()
    seen = [("start", w)]
    if len(w) <= 2:
        return seen

    # Step 1a: plurals
    if w.endswith("sses") or w.endswith("ies"):
        w = w[:-2]
    elif w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    seen.append(("1a plurals", w))

    # Step 1b: -ed and -ing
    cut = None
    if w.endswith("eed"):
        if measure(w[:-3]) > 0:
            w = w[:-1]
    elif w.endswith("ed") and has_vowel(w[:-2]):
        cut = w[:-2]
    elif w.endswith("ing") and has_vowel(w[:-3]):
        cut = w[:-3]
    if cut is not None:
        w = cut
        if w.endswith(("at", "bl", "iz")):
            w += "e"
        elif ends_double(w) and w[-1] not in "lsz":
            w = w[:-1]
        elif measure(w) == 1 and ends_cvc(w):
            w += "e"
    seen.append(("1b -ed, -ing", w))

    # Step 1c: final y
    if w.endswith("y") and has_vowel(w[:-1]):
        w = w[:-1] + "i"
    seen.append(("1c y to i", w))

    w = _replace(w, STEP2)
    seen.append(("2 long endings", w))
    w = _replace(w, STEP3)
    seen.append(("3 more endings", w))

    # Step 4: remove an ending completely
    for end in sorted(STEP4 + ["ion"], key=len, reverse=True):
        if w.endswith(end):
            rest = w[:-len(end)]
            if measure(rest) > 1 and (end != "ion" or rest.endswith(("s", "t"))):
                w = rest
            break
    seen.append(("4 remove endings", w))

    # Step 5: tidy up
    if w.endswith("e"):
        m = measure(w[:-1])
        if m > 1 or (m == 1 and not ends_cvc(w[:-1])):
            w = w[:-1]
    if w.endswith("ll") and measure(w) > 1:
        w = w[:-1]
    seen.append(("5 tidy up", w))
    return seen


def stem(word):
    return stem_steps(word)[-1][1]
