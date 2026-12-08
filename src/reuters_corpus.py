"""Build the tokenized Reuters corpus used by both project phases."""

import pickle
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "data.pkl"


def load_corpus():
    with DATA_PATH.open("rb") as stream:
        return pickle.load(stream)


def main():
    from nltk.corpus import reuters
    from nltk.tokenize import word_tokenize

    documents = [(doc_id, word_tokenize(reuters.raw(doc_id))) for doc_id in reuters.fileids()]
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with DATA_PATH.open("wb") as stream:
        pickle.dump(documents, stream)
    print(f"Saved {len(documents):,} documents to {DATA_PATH}")


if __name__ == "__main__":
    main()
