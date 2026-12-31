# Text Summarisation Using TextRank

Can a program pick the three most important sentences in a news story, without understanding a word of it?

**TextRank** tries, with a neat idea: let the sentences vote. Each sentence votes for the ones that share words with it, and votes from important sentences count for more. It is the same idea that Google first used to rank web pages.

This project builds TextRank from scratch, and also builds **ROUGE**, the usual way to score summaries. Then it gives an honest answer about how well it works.

## Where this is used

There are two ways to shorten a text:

- **Pick the best sentences** and leave them exactly as they are. That is what this project does.
- **Write a new, shorter text.** That is what people do, and what large language models do.

The second way reads better, but it can go wrong in a dangerous manner: a model that writes can also invent. A method that only picks sentences cannot. Every sentence of the summary really is in the article, and you can point to it. For legal and medical texts that matters. Picking is also what happens when a search engine shows you a line from a page, or when a chatbot looks for passages to quote.

**A little history.** The first program that made summaries was written by Hans Peter Luhn at IBM in 1958. It picked the sentences that contained the most frequent important words. PageRank came in 1998 and made Google famous. In 2004 Rada Mihalcea and Paul Tarau used the same idea for sentences.

### The words used on this page

| Term | Meaning |
|---|---|
| Extractive | a summary that is made of sentences from the text |
| Reference | the summary written by a person, used for comparison |
| Baseline | the simplest method you can think of. Everything else has to beat it |
| ROUGE | a family of scores that count how much two texts overlap |

## A worked example

Seven sentences from a story I made up. Thicker lines mean more words in common, and bigger circles mean more votes. The green ones are picked.

![Sentences voting for each other](images/votes.png)

The storm sentences all back each other up. The two about the concert only vote for each other, so they never get enough support to win.

### The same thing with four sentences

1. A storm hit the coast on Monday night.
2. The storm damaged houses along the coast.
3. Damaged houses have no power.
4. A concert was cancelled.

Sentences 1 and 2 share *storm* and *coast*. Sentences 2 and 3 share *damaged* and *houses*. Sentence 4 shares nothing with anyone. At the beginning, all four have the same score. Then the votes start to flow:

![The scores settle after a few rounds](images/settling.png)

Sentence 2 wins, because it is connected to both of the others. Sentence 4 drops to the bottom, but not to zero. A small share (15%) is handed out to everyone in each round, so nobody disappears completely.

## How the code works

### 1. Who votes for whom?

[textrank.py](src/shortener/textrank.py) counts the words two sentences share, then divides by their lengths. Otherwise long sentences would win just by being long.

The strength of a vote is the number of shared words, divided by the sum of the logarithms of the two lengths. Sentences 2 and 3 above share two words, and after dropping words like *the* they have 5 and 3 words left. That gives 2 / (log 5 + log 3) = **0.74**. Sentences 1 and 2 also share two words, but both have 5. So they get 2 / (log 5 + log 5) = 0.62.

### 2. Votes from important sentences count more

But which sentences are important? The ones with the most votes. That goes round in a circle, and there is a simple way out: start with everyone equal, let the votes flow, and repeat until nothing changes.

```python
for _ in range(rounds):
    new = (1 - keep) * favour + keep * score @ flow
    if np.abs(new - score).sum() < tolerance:
        return new
    score = new
```

### 3. Is the summary any good?

[rouge.py](src/shortener/rouge.py) compares it with a summary written by a person:

| Score | What it counts |
|---|---|
| ROUGE-1 | words in common |
| ROUGE-2 | pairs of words in common |
| ROUGE-L | the longest run of shared words in the same order |

For example, *the cat sat* and *the cat ate the fish* share two words (*the*, *cat*) and one pair (*the cat*).

**Worked out by hand.** The summary is *the cat sat*, with 3 words and 2 pairs. The person wrote *the cat ate the fish*, with 5 words and 4 pairs.

- ROUGE-1: 2 shared words, so 2 × 2 / (3 + 5) = **0.50**
- ROUGE-2: 1 shared pair, so 2 × 1 / (2 + 4) = **0.33**
- ROUGE-L: the longest common sequence is *the cat*, so 2 × 2 / (3 + 5) = **0.50**

Before counting, longer words are cut down to their stems, so *rescued* and *rescue* count as the same word. In the tables, the scores are multiplied by 100.

## Results

Tested on 5,000 CNN and Daily Mail articles, compared with the bullet points their journalists wrote.

![Results](results/scores.png)

| Method (three sentences each) | ROUGE-1 | ROUGE-2 | ROUGE-L |
|---|---|---|---|
| Three random sentences | 28.5 | 8.3 | 17.7 |
| TextRank | 35.1 | 13.8 | 22.6 |
| TextRank with a head start for early sentences | 37.5 | 15.7 | 24.0 |
| **Just take the first three sentences** | **40.1** | **17.6** | **25.1** |
| Best possible (cheating by looking at the answer) | 57.0 | 33.7 | 40.0 |

**The simplest method wins.** Taking the first three sentences beats TextRank clearly, and it is not luck.

The reason is how news is written. Journalists put the most important facts first. The chart on the right shows it: even the best possible picks mostly come from the start of the article. TextRank does not know that. It only sees which words match.

So I gave it a hint: sentences near the start get a head start in the voting. That closes about half of the gap, but it still loses.

**Is my scoring right?** The first three sentences have a published score on this data of 40.3 for ROUGE-1 and 17.7 for ROUGE-2. I get 40.1 and 17.6 on my sample. My ROUGE-L is worked out in a simpler way, so do not compare it with published ones.

### How strong should the head start be?

I tried six values on 1,500 other articles before the final test:

| Head start | none | 0.5 | 1.0 | 1.5 | 2.0 | 3.0 |
|---|---|---|---|---|---|---|
| ROUGE-2 | 14.2 | 15.3 | **15.8** | **15.8** | 15.6 | 14.9 |

Some help is good, and too much of it is not. With a very strong head start, the votes no longer matter. I used 1.0 for the test. The gap to the first three sentences stayed: with a 95% interval of 1.6 to 2.1 points, it is clearly real.

## What I take from this

- **Always test the simplest thing first.** Without that baseline, TextRank would have looked like a success: it is far better than random.
- **The gap to the best possible score is huge** (17.6 against 33.7). Better sentences are there to be picked. Finding them needs some understanding of the text.
- TextRank does beat the first three sentences on 36% of articles. It should suit text that does not put the main point first, such as interviews or long reports. I have not tested that.

## Where it goes wrong

- **It likes repetition.** Two sentences saying the same thing support each other, so both can end up in the summary.
- **It only sees matching words.** *The storm* and *the hurricane* get no credit for meaning nearly the same.
- **ROUGE is a rough measure.** It rewards using the same words as the journalist. A good summary in different words scores badly.

## Code map

![Every file and function](docs/code-map.png)

**[Read the full guide](docs/CODE_MAP.md)** to see why each of these 27 functions, classes and methods is there, and what uses it. Every name in the guide links to its code.

## Run it

```bash
pip install -e .[dev]
python -m pytest                 # needs no data
python download.py               # 30 MB
python -m shortener.evaluate     # a few minutes
python -m shortener.plots
```

```python
from shortener.text import split_sentences
from shortener.textrank import summarise

sentences = split_sentences(open("article.txt").read())
print(" ".join(sentences[i] for i in summarise(sentences)))
```

## Questions you might ask

**Why does the voting come to an end?** In every round, the scores are mixed in the same way, and the 15% that is handed out equally keeps any sentence from running away with everything. Under these conditions, the scores always move towards one fixed answer, whatever the start. Here that takes about 30 rounds.

**What does "best possible" mean?** For that row, the program is allowed to look at the reference summary and pick the sentences that match it best. No real method can do that. It shows how high any method could get that only picks three sentences.

**Would a language model score higher?** Probably, because it understands what a text is about. But it could also get facts wrong, and ROUGE would not notice. A wrong number costs only one word.

**What would come next?** Two things: comparing sentences by meaning, so that *storm* and *hurricane* support each other, and a penalty for saying the same thing twice.

## Credits

- Mihalcea and Tarau, *TextRank: Bringing Order into Texts* (2004)
- Lin, *ROUGE: A Package for Automatic Evaluation of Summaries* (2004)
- See, Liu and Manning, *Get To The Point* (2017), for the published first-three-sentences score
- [CNN/DailyMail](https://huggingface.co/datasets/abisee/cnn_dailymail) test set
