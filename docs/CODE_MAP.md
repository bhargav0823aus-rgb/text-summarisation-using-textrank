# Code map: Text Summarisation Using TextRank

Every file, class, method and function in this project: what it does, and why it is there.

![Code map](code-map.png)


## Files

| File | What it is for | Uses |
|---|---|---|
| [text.py](../src/shortener/text.py) | Splits an article into sentences and words. | nothing else here |
| [textrank.py](../src/shortener/textrank.py) | Lets the sentences vote for each other. | [text.py](#textpy) |
| [rouge.py](../src/shortener/rouge.py) | Scores a summary against one written by a person. | [stemmer.py](#stemmerpy), [text.py](#textpy) |
| [stemmer.py](../src/shortener/stemmer.py) | The Porter stemmer: cuts word endings in five steps of rules. | nothing else here |
| [evaluate.py](../src/shortener/evaluate.py) | Summarises thousands of articles and scores the results. | [rouge.py](#rougepy), [text.py](#textpy), [textrank.py](#textrankpy) |
| [plots.py](../src/shortener/plots.py) | Draws the votes and the results. | [textrank.py](#textrankpy) |
| [download.py](../download.py) | Fetches the public data this project uses. | nothing else here |

## text.py

Splits an article into sentences and words.

This is a small version of the usual cleaning: cut into sentences, make everything lower case, and leave out very common words. News articles are full of titles and initials, so the list `NEVER_ENDS` has entries such as *Sgt* and *Gov*.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`split_sentences()`](../src/shortener/text.py#L9) | Cuts text after . ! and ?, but not after "Dr." or initials<br>*Takes* `text` | TextRank works with whole sentences | `one` in evaluate.py |
| [`words()`](../src/shortener/text.py#L20) | Lists the words and numbers of a text in lower case<br>*Takes* `text` | ROUGE compares these lists | `key_words`, `prepare` in rouge.py |
| [`key_words()`](../src/shortener/text.py#L24) | The same, without very common words<br>*Takes* `text` | Sharing the word "the" does not make two sentences similar | `similarity` in textrank.py |

## textrank.py

Lets the sentences vote for each other.

The three functions are the three steps of the method. `similarity` makes a table that says how strongly each pair of sentences is connected. `rank` lets the votes flow through this table. `summarise` picks the winners and puts them back into their original order, so that the summary can be read.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`similarity()`](../src/shortener/textrank.py#L14) | Measures how many words each pair of sentences shares<br>*Takes* `sentences` | Decides who votes for whom | `summarise`, `votes` in plots.py |
| [`rank()`](../src/shortener/textrank.py#L26) | Lets the votes flow until the scores settle<br>*Takes* `votes`, `keep=0.85`, `favour=None`, `rounds=100`, `tolerance=1e-08` | The same idea as Google's PageRank | `summarise`, `votes` in plots.py |
| [`summarise()`](../src/shortener/textrank.py#L45) | Picks the best sentences and keeps them in order<br>*Takes* `sentences`, `n=3`, `early=0.0` | The function you normally use | `one` in evaluate.py, `votes` in plots.py |

## rouge.py

Scores a summary against one written by a person.

All three scores compare two lists of words. `longest_shared` is the same idea as an edit distance: a table is filled in row by row, but only the last row is kept, because nothing older is needed.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`prepare()`](../src/shortener/rouge.py#L14) | Cuts every word of four letters or more down to its stem<br>*Takes* `text` | "Rescued" and "rescue" should count as the same word | `best_possible` in evaluate.py, `rouge` |
| [`f1()`](../src/shortener/rouge.py#L19) | Balances how much was covered and how much was needed<br>*Takes* `shared`, `a`, `b` | All three scores use it | `rouge_n`, `rouge` |
| [`rouge_n()`](../src/shortener/rouge.py#L23) | Counts shared words (n = 1) or word pairs (n = 2)<br>*Takes* `a`, `b`, `n` | Gives the scores called ROUGE-1 and ROUGE-2 | `best_possible` in evaluate.py, `rouge` |
| [`longest_shared()`](../src/shortener/rouge.py#L28) | Finds the longest run of shared words in the same order, with gaps allowed<br>*Takes* `a`, `b` | ROUGE-L is built on this length | `rouge` |
| [`rouge()`](../src/shortener/rouge.py#L38) | Returns all three scores<br>*Takes* `summary`, `reference` | The function you normally use | `one` in evaluate.py |

## stemmer.py

The Porter stemmer: cuts word endings in five steps of rules.

The first five functions each answer one small question about a word, such as "does it contain a vowel?". The rules are built from these questions. `stem_steps` then runs the rules in Porter's order and keeps the word after every step, which makes mistakes easy to find.

The lists `STEP2`, `STEP3` and `STEP4` are the rules themselves. They follow the version that Porter published later as code. It differs from his paper in a few small places, such as `bli` in place of `abli`, and an extra rule for `logi`.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`is_consonant()`](../src/shortener/stemmer.py#L8) | Says whether one letter acts as a consonant<br>*Takes* `w`, `i` | The rules depend on it, and y can be either (yes, sky) | `ends_cvc`, `ends_double`, `has_vowel`, `measure` |
| [`measure()`](../src/shortener/stemmer.py#L14) | Counts how often vowels are followed by consonants<br>*Takes* `stem` | Tells the rules whether enough word is left to cut safely | `_replace`, `stem_steps` |
| [`has_vowel()`](../src/shortener/stemmer.py#L19) | Checks that a stem contains a vowel<br>*Takes* `stem` | Stops sing from being cut to s | `stem_steps` |
| [`ends_double()`](../src/shortener/stemmer.py#L23) | Checks for a doubled consonant at the end<br>*Takes* `w` | Turns hopping into hop, not hopp | `stem_steps` |
| [`ends_cvc()`](../src/shortener/stemmer.py#L27) | Checks for consonant, vowel, consonant at the end<br>*Takes* `w` | Decides when to put an e back, as in filing to file | `stem_steps` |
| [`_replace()`](../src/shortener/stemmer.py#L41) | Swaps the longest matching ending for a shorter one<br>*Takes* `w`, `rules` | Steps 2 and 3 are both long lists of such swaps | `stem_steps` |
| [`stem_steps()`](../src/shortener/stemmer.py#L49) | Runs all the steps and keeps the word after each one<br>*Takes* `word` | Lets you watch a word shrink | `stem` |
| [`stem()`](../src/shortener/stemmer.py#L112) | Returns only the final stem<br>*Takes* `word` | The function that everything else calls | `has_vowel`, `measure`, `prepare` in rouge.py |

## evaluate.py

Summarises thousands of articles and scores the results.

Each article is handled on its own, so the work is shared between three processes. The head start is chosen on 1,500 articles, and the final scores come from 5,000 others.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`best_possible()`](../src/shortener/evaluate.py#L21) | Picks sentences by looking at the answer<br>*Takes* `sentences`, `reference`, `n=3` | Shows how high any method could score | `one` |
| [`one()`](../src/shortener/evaluate.py#L36) | Runs every method on one article<br>*Takes* `job` | Many articles can then run in parallel | `run` |
| [`run()`](../src/shortener/evaluate.py#L48) | Shares the articles between several processes<br>*Takes* `rows`, `early`, `workers=3` | Keeps the waiting time short | `main` |
| [`summary()`](../src/shortener/evaluate.py#L53) | Averages the scores of one method<br>*Takes* `results`, `name` | Used for the results table | `main` |
| [`main()`](../src/shortener/evaluate.py#L61) | Tunes the head start, then scores every method | Produces the numbers in the README | you, from the command line |

## plots.py

Draws the votes and the results.

The picture of the voting sentences uses a story that I made up, because real articles are too long to draw.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`votes()`](../src/shortener/plots.py#L21) | Draws the sentences of a short story voting for each other<br>*Takes* `path` | Makes the idea visible | `main` |
| [`main()`](../src/shortener/plots.py#L47) | Draws the votes, the scores and where the picks come from | Produces the pictures in the README | you, from the command line |

## download.py

Fetches the public data this project uses.

Each entry in `FILES` holds an address and a size limit in megabytes. A file that is already there is skipped. If a download turns out larger than its limit, the program stops, because then something other than the expected file is arriving.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`main()`](../download.py#L12) | Downloads each file once, and stops if a file is larger than expected | The data belongs to others, so it is fetched from them and not stored here | you, from the command line |

## Tests

Each test checks one promise that the code makes.

**[test_shortener.py](../tests/test_shortener.py)**

- Rank solves its own equation
- Equal votes give equal scores
- Picks the sentences that belong together
- A head start moves the choice forward
- Similarity by hand
- Rouge by hand
- The ceiling is never below the first sentences
- Sentences
