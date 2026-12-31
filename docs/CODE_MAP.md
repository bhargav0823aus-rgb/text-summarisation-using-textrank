# Code map: The Short Version

Every file, class, method and function in this project: what it does, and why it is there.

![Code map](code-map.png)

Each box is a file. Orange boxes are the ones you run. An arrow from A to B means that A uses something from B.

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

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`split_sentences()`](../src/shortener/text.py#L9) | Cuts text after . ! and ?, but not after "Dr." or initials | TextRank works with whole sentences | `one` in evaluate.py |
| [`words()`](../src/shortener/text.py#L20) | Lists the words and numbers of a text in lower case | ROUGE compares these lists | `key_words`, `prepare` in rouge.py |
| [`key_words()`](../src/shortener/text.py#L24) | The same, without very common words | Sharing the word "the" does not make two sentences similar | `similarity` in textrank.py |

## textrank.py

Lets the sentences vote for each other.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`similarity()`](../src/shortener/textrank.py#L14) | Measures how many words each pair of sentences shares | Decides who votes for whom | `summarise`, `votes` in plots.py |
| [`rank()`](../src/shortener/textrank.py#L26) | Lets the votes flow until the scores settle | The same idea as Google's PageRank | `summarise`, `votes` in plots.py |
| [`summarise()`](../src/shortener/textrank.py#L45) | Picks the best sentences and keeps them in order | The function you normally use | `one` in evaluate.py, `votes` in plots.py |

## rouge.py

Scores a summary against one written by a person.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`prepare()`](../src/shortener/rouge.py#L14) | Cuts every word of four letters or more down to its stem | "Rescued" and "rescue" should count as the same word | `best_possible` in evaluate.py, `rouge` |
| [`f1()`](../src/shortener/rouge.py#L19) | Balances how much was covered and how much was needed | All three scores use it | `rouge_n`, `rouge` |
| [`rouge_n()`](../src/shortener/rouge.py#L23) | Counts shared words (n = 1) or word pairs (n = 2) | Gives the scores called ROUGE-1 and ROUGE-2 | `best_possible` in evaluate.py, `rouge` |
| [`longest_shared()`](../src/shortener/rouge.py#L28) | Finds the longest run of shared words in the same order, with gaps allowed | ROUGE-L is built on this length | `rouge` |
| [`rouge()`](../src/shortener/rouge.py#L38) | Returns all three scores | The function you normally use | `one` in evaluate.py |

## stemmer.py

The Porter stemmer: cuts word endings in five steps of rules.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`is_consonant()`](../src/shortener/stemmer.py#L8) | Says whether one letter acts as a consonant | The rules depend on it, and y can be either (yes, sky) | `ends_cvc`, `ends_double`, `has_vowel`, `measure` |
| [`measure()`](../src/shortener/stemmer.py#L14) | Counts how often vowels are followed by consonants | Tells the rules whether enough word is left to cut safely | `_replace`, `stem_steps` |
| [`has_vowel()`](../src/shortener/stemmer.py#L19) | Checks that a stem contains a vowel | Stops sing from being cut to s | `stem_steps` |
| [`ends_double()`](../src/shortener/stemmer.py#L23) | Checks for a doubled consonant at the end | Turns hopping into hop, not hopp | `stem_steps` |
| [`ends_cvc()`](../src/shortener/stemmer.py#L27) | Checks for consonant, vowel, consonant at the end | Decides when to put an e back, as in filing to file | `stem_steps` |
| [`_replace()`](../src/shortener/stemmer.py#L41) | Swaps the longest matching ending for a shorter one | Steps 2 and 3 are both long lists of such swaps | `stem_steps` |
| [`stem_steps()`](../src/shortener/stemmer.py#L49) | Runs all the steps and keeps the word after each one | Lets you watch a word shrink | `stem` |
| [`stem()`](../src/shortener/stemmer.py#L112) | Returns only the final stem | The function that everything else calls | `has_vowel`, `measure`, `prepare` in rouge.py |

## evaluate.py

Summarises thousands of articles and scores the results.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`best_possible()`](../src/shortener/evaluate.py#L21) | Picks sentences by looking at the answer | Shows how high any method could score | `one` |
| [`one()`](../src/shortener/evaluate.py#L36) | Runs every method on one article | Many articles can then run in parallel | `run` |
| [`run()`](../src/shortener/evaluate.py#L48) | Shares the articles between several processes | Keeps the waiting time short | `main` |
| [`summary()`](../src/shortener/evaluate.py#L53) | Averages the scores of one method | Used for the results table | `main` |
| [`main()`](../src/shortener/evaluate.py#L61) | Tunes the head start, then scores every method | Produces the numbers in the README | you, from the command line |

## plots.py

Draws the votes and the results.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`votes()`](../src/shortener/plots.py#L21) | Draws the sentences of a short story voting for each other | Makes the idea visible | `main` |
| [`main()`](../src/shortener/plots.py#L47) | Draws the votes, the scores and where the picks come from | Produces the pictures in the README | you, from the command line |

## download.py

Fetches the public data this project uses.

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
