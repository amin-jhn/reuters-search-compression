# Reuters Search and Index Compression

Two phases of an information retrieval project on the NLTK Reuters news corpus. The first builds an inverted index with Boolean AND and prefix wildcard queries. The second measures how token normalization and lossy vocabulary pruning affect vocabulary size, index bytes, and postings.

## Run

Use Python 3.11 or 3.12. From the repository root, install the dependencies and build the local tokenized corpus.

~~~sh
python -m pip install -r requirements.txt
python -m nltk.downloader reuters punkt punkt_tab stopwords wordnet
python src/reuters_corpus.py
python src/search.py
~~~

Try `oil AND market` or `eco* AND growth` at the prompt. Enter `EXIT` to leave the search session. The script writes the example queries to `outputs/results.txt`. The corpus builder generates `data/data.pkl`. Use that generated file or the original trusted course pickle.

Open the notebooks with `jupyter lab`.

| Phase | Entry point | Archived results |
| --- | --- | --- |
| Search | [Search CLI](src/search.py), [posting-list variant](src/search_posting_lists.py), [exploration notebook](notebooks/01-boolean-and-prefix-search.ipynb) | [Query results](results/query-results.txt), [course report](reports/01-search.fa.pdf) |
| Preprocessing and compression | [Experiment notebook](notebooks/02-preprocessing-compression.ipynb) | [Comparison table](results/compression-comparison.txt), [index sizes](results/absolute_sizes.png), [course report](reports/02-compression.fa.pdf) |

In the archived experiment the baseline vocabulary contained 63,313 terms. Removing punctuation and numbers reduced the measured index size by 22.9%. Keeping the 20,000 most frequent terms reduced the vocabulary by 68.4%.

![Index size and vocabulary comparison](results/vocab_vs_size.png)
