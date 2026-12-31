import re

STOP = frozenset("""a about after all also an and any are as at be because been before being but by can could did do does for from had has have he her him his how
i if in into is it its just like more most no not now of on one or other our out over said say says she so some than that the their them then there these they this
to two up was we were what when which who will with would you your""".split())
NEVER_ENDS = {"mr", "mrs", "ms", "dr", "prof", "st", "vs", "gen", "sen", "rep", "gov", "no", "sgt", "lt", "col", "capt", "jr", "sr", "inc", "co", "corp", "ltd"}


def split_sentences(text):
    out, start = [], 0
    for m in re.finditer(r"[.!?]+[\"'”’)]*\s+(?=[\"'“‘(]?[A-Z0-9])", text):
        last = text[start:m.start()].split()[-1:] or [""]
        if m[0].startswith(".") and (last[0].lower().strip("(\"'“") in NEVER_ENDS or re.fullmatch(r"[A-Z](?:\.[A-Z])*", last[0])):
            continue
        out.append(text[start:m.end()].strip())
        start = m.end()
    return [s for s in out + [text[start:].strip()] if s]


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def key_words(text):
    return [w for w in words(text) if w not in STOP]
