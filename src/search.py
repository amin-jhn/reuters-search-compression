import string
from pathlib import Path

from reuters_corpus import load_corpus


class InvertedIndex:
    def __init__(self):
        self.index = {}  # term -> set(doc_ids)
        self.documents = []

    def build_index(self, data):
        """Build inverted index from loaded data"""
        print("\nBuilding inverted index...")

        for doc_id, tokens in data:
            self.documents.append(doc_id)

            for token in tokens:
                token = token.lower().strip(string.punctuation)

                if token:  # skip empty strings
                    if token not in self.index:
                        self.index[token] = set()
                    self.index[token].add(doc_id)

        print(f"Index built successfully!")
        print(f"Total documents: {len(self.documents)}")
        print(f"Unique terms: {len(self.index)}")

    def get_term_documents(self, term):
        """Get documents for a term (supports prefix wildcard)"""
        if term.endswith("*"):
            prefix = term[:-1].lower()
            matching_terms = [t for t in self.index if t.startswith(prefix)]

            # Union of all matching terms
            result = set()
            for t in matching_terms:
                result.update(self.index[t])
            return result, matching_terms
        else:
            normalized = term.lower().strip(string.punctuation)
            return self.index.get(normalized, set()), [normalized]

    def boolean_and(self, query):
        """Execute boolean AND query with multiple terms"""
        terms = [t.strip() for t in query.split(" AND ")]

        # Get documents for first term
        result, first_matches = self.get_term_documents(terms[0])

        # Intersect with remaining terms
        for term in terms[1:]:
            term_docs, _ = self.get_term_documents(term)
            result = result.intersection(term_docs)

        return result, terms

    def process_query(self, query, file=None):
        """Process and display query results, optionally write to file"""
        result_docs, terms = self.boolean_and(query)

        output_lines = []
        output_lines.append(f"\nQuery: {query}")

        for term in terms:
            if term.endswith("*"):
                _, matches = self.get_term_documents(term)
                if matches:
                    match_str = f"  '{term}' matches: {matches}"
                    output_lines.append(match_str)

        output_lines.append(f"Documents retrieved: {len(result_docs)}")

        if result_docs:
            sample = list(result_docs)[:10]
            output_lines.append(f"Doc IDs: {sample}")
        else:
            output_lines.append("Doc IDs: []")

        for line in output_lines:
            print(line)

        if file:
            for line in output_lines:
                file.write(line + "\n")

        return output_lines

    def get_most_frequent_terms(self, n=30):
        """Get n terms with highest document frequency"""
        term_freq = [(term, len(docs)) for term, docs in self.index.items()]
        term_freq.sort(key=lambda x: x[1], reverse=True)
        return term_freq[:n]

    def write_most_frequent_terms(self, file, n=30):
        """Write most frequent terms to file"""
        frequent_terms = self.get_most_frequent_terms(n)

        file.write("\n" + "="*70 + "\n")
        file.write(f"30 MOST FREQUENT TERMS\n")
        file.write("="*70 + "\n")

        for i, (term, freq) in enumerate(frequent_terms, 1):
            file.write(f"{i:3d}. '{term}': {freq} documents\n")

        print("\n" + "="*70)
        print(f"30 MOST FREQUENT TERMS (saved to results.txt)")
        print("="*70)
        for i, (term, freq) in enumerate(frequent_terms[:10], 1):
            print(f"{i:3d}. '{term}': {freq} documents")
        print(f"... and {n-10} more terms saved in file")

    def get_index_statistics(self):
        """Calculate real statistics from the inverted index"""

        # Total documents
        total_docs = len(self.documents)

        # Unique terms
        unique_terms = len(self.index)

        # Total postings (sum of all document frequencies)
        total_postings = sum(len(docs) for docs in self.index.values())

        # Average posting list length
        avg_posting_length = total_postings / unique_terms if unique_terms > 0 else 0

        # Estimate memory usage (approximate)
        import sys
        index_memory = sys.getsizeof(self.index)
        # Add memory for all sets
        for term_docs in self.index.values():
            index_memory += sys.getsizeof(term_docs)

        return {
            'total_docs': total_docs,
            'unique_terms': unique_terms,
            'total_postings': total_postings,
            'avg_posting_length': avg_posting_length,
            'memory_bytes': index_memory,
            'memory_mb': index_memory / (1024 * 1024)
        }

    def get_most_frequent_terms(self, n=30):
        """Get n terms with highest document frequency"""
        term_freq = [(term, len(docs)) for term, docs in self.index.items()]
        term_freq.sort(key=lambda x: x[1], reverse=True)
        return term_freq[:n]

def main():
    inv_index = InvertedIndex()
    inv_index.build_index(load_corpus())
    stats = inv_index.get_index_statistics()
    print("\n" + "="*70)
    print("REAL INDEX STATISTICS FROM YOUR DATA")
    print("="*70)
    print(f"Total documents: {stats['total_docs']}")
    print(f"Unique terms: {stats['unique_terms']}")
    print(f"Total postings (term-doc pairs): {stats['total_postings']}")
    print(f"Average posting list length: {stats['avg_posting_length']:.2f}")
    print(f"Estimated memory usage: {stats['memory_mb']:.2f} MB")


    # Test queries
    test_queries = [
        "oil",
        "comp*",
        "oil AND market",
        "trade AND deficit",
        "gold AND prices",
        "eco* AND growth",
        "dollar AND interest",
        "Ira* AND Oil",
    ]

    output_dir = Path(__file__).resolve().parents[1] / "outputs"
    output_dir.mkdir(exist_ok=True)
    with (output_dir / "results.txt").open("w", encoding="utf-8") as f:
        f.write("="*70 + "\n")
        f.write("INVERTED INDEX QUERY RESULTS\n")
        f.write("="*70 + "\n")

        for query in test_queries:
            inv_index.process_query(query, file=f)
            f.write("-" * 70 + "\n")

        inv_index.write_most_frequent_terms(f)

    print("\n" + "="*70)
    print("✅ SUCCESS! All results saved to 'outputs/results.txt'")
    print("="*70)

    # Interactive mode
    print("\n" + "="*70)
    print("Interactive mode - type your query (or 'EXIT' to end the program)")
    print("Examples: oil, comp*, oil AND market, eco* AND growth")
    print("="*70)

    while True:
        query = input("\nEnter query: ").strip()
        if query in ['EXIT']:
            print("Goodbye!")
            break
        if query:
            inv_index.process_query(query)
            print("-" * 70)

if __name__ == "__main__":
    main()
