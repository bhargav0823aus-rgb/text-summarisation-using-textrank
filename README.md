# The Short Version

Can a program pick the three most important sentences in a news story, without understanding a word of it?

**TextRank** tries, with a neat idea: let the sentences vote. Each sentence votes for the ones that share words with it, and votes from important sentences count for more. It is the same idea that Google first used to rank web pages.

This project builds TextRank from scratch, and also builds **ROUGE**, the usual way to score summaries. Then it gives an honest answer about how well it works.

## A worked example

Seven sentences from a story I made up. Thicker lines mean more words in common, and bigger circles mean more votes. The green ones are picked.

![Sentences voting for each other](images/votes.png)

The storm sentences all back each other up. The two about the concert only vote for each other, so they never get enough support to win.

## How the code works

### 1. Who votes for whom?

[textrank.py](src/shortener/textrank.py) counts the words two sentences share, then divides by their lengths. Otherwise long sentences would win just by being long.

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

Each box is a file. Orange boxes are the ones you run, and arrows show which file uses which. **[Read the full guide](docs/CODE_MAP.md)** for what each of the 27 functions, classes and methods does, why it is there, and what uses it.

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

## Credits

- Mihalcea and Tarau, *TextRank: Bringing Order into Texts* (2004)
- Lin, *ROUGE: A Package for Automatic Evaluation of Summaries* (2004)
- See, Liu and Manning, *Get To The Point* (2017), for the published first-three-sentences score
- [CNN/DailyMail](https://huggingface.co/datasets/abisee/cnn_dailymail) test set
