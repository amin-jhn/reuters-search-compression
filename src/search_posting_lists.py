def interactive_search(inverted_index):
    """
    Single interactive search function that handles:
    - Single term: oil
    - Single prefix: comp*
    - Boolean AND: oil AND market
    - Prefix with AND: eco* AND growth
    - Multiple AND: oil AND market AND trade
    - Any combination of terms and prefixes with AND
    """

    print("\n" + "=" * 80)
    print("🔍 SMART SEARCH ENGINE")
    print("=" * 80)

    print("\n📖 SUPPORTED QUERY FORMATS:")
    print("   • Single term:          oil")
    print("   • Prefix wildcard:      comp*")
    print("   • Boolean AND:          oil AND market")
    print("   • Prefix + AND:         eco* AND growth")
    print("   • Multiple AND:         oil AND market AND trade")
    print("   • Complex:              comp* AND oil AND market*")

    def get_term_docs(term):
        """Get documents for a single term or prefix"""
        term = term.lower().strip()

        # Check if it's a prefix search (ends with *)
        if term.endswith('*'):
            prefix = term.rstrip('*')
            matching_docs = set()
            matching_terms = []

            # Find all terms starting with prefix
            for t, docs in inverted_index.items():
                if t.startswith(prefix):
                    matching_terms.append(t)
                    matching_docs.update(docs)

            return matching_docs, matching_terms

        # Regular term search
        else:
            docs = inverted_index.get(term, [])
            return set(docs), [term] if docs else []

    while True:
        print("\n" + "-" * 80)
        query = input("💡 Enter your search query (or 'menu' to exit): ").strip()

        if query.lower() == 'menu':
            break
        elif not query:
            print("⚠️  Please enter a query!")
            continue

        # Parse query - split by AND (case insensitive)
        query_lower = query.lower()
        parts = [p.strip() for p in query_lower.split(' and ')]

        # Remove empty parts
        parts = [p for p in parts if p]

        if not parts:
            print("❌ Invalid query format!")
            print("   Use 'AND' between terms (e.g., 'oil AND market')")
            continue

        # Process first term
        all_docs, all_matched_terms = get_term_docs(parts[0])

        # Process remaining terms with AND
        for part in parts[1:]:
            current_docs, current_terms = get_term_docs(part)
            all_docs = all_docs & current_docs
            all_matched_terms.extend(current_terms)

            # Early stop if no documents left
            if not all_docs:
                break

        # Display results in the requested simple format
        print("\n" + "-" * 80)
        print(f"Query: {query}")
        print(f"Documents retrieved: {len(all_docs)}")

        if all_docs:
            all_docs_list = sorted(all_docs)
            print(f"Doc IDs: {all_docs_list[:10]}")
        else:
            print("Doc IDs: []")

        print("-" * 80)


# ========== COMPLETE WORKING CODE ==========
if __name__ == "__main__":
    import string
    from collections import defaultdict

    from reuters_corpus import load_corpus

    data = load_corpus()

    # Build inverted index
    print("\n📚 Building inverted index...")
    inverted_index = defaultdict(set)

    for doc_id, tokens in data:
        for token in tokens:
            term = token.lower().strip(string.punctuation)
            if term and not term.isdigit():
                inverted_index[term].add(doc_id)

    inverted_index = {term: sorted(docs) for term, docs in inverted_index.items()}
    print(f"✓ Inverted index built with {len(inverted_index):,} unique terms")

    # Run interactive search
    interactive_search(inverted_index)
