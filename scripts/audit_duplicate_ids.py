import json
from collections import Counter
from hashlib import sha256

from analyze_dataset import load_configuration


def generate_fingerprint(document: dict) -> str:
    """Generate a deterministic fingerprint of a document."""

    serialized = json.dumps(
        document,
        sort_keys=True,
        ensure_ascii=False,
    )

    return sha256(serialized.encode("utf-8")).hexdigest()


def main() -> None:
    documents = load_configuration("documents")
    questions = load_configuration("questions")

    expected_ids = {
        doc_id
        for question in questions
        for doc_id in question.get("expected_doc_ids", [])
    }

    seen_documents: dict[str, str] = {}
    duplicate_counts = Counter()

    total_documents = 0

    for document in documents:
        total_documents += 1

        doc_id = document["doc_id"]
        fingerprint = generate_fingerprint(document)

        if doc_id in seen_documents:
            original_fingerprint = seen_documents[doc_id]

            duplicate_type = (
                "exact_duplicate"
                if fingerprint == original_fingerprint
                else "conflicting_duplicate"
            )

            duplicate_counts[duplicate_type] += 1

            print("\n=== DUPLICATE DETECTED ===")
            print(f"Document ID: {doc_id}")
            print(f"Source: {document['source_type']}")
            print(f"Title: {document['title']}")
            print(f"Duplicate type: {duplicate_type}")
            print(f"Original fingerprint: {original_fingerprint}")
            print(f"Current fingerprint: {fingerprint}")
            print(f"Referenced by evaluation questions: {doc_id in expected_ids}")

        else:
            seen_documents[doc_id] = fingerprint

        if total_documents % 50000 == 0:
            print(f"Documents scanned: {total_documents}")

    print("\n=== DUPLICATE AUDIT SUMMARY ===")
    print(f"Total documents: {total_documents}")
    print(f"Unique document IDs: {len(seen_documents)}")
    print(f"Exact duplicate occurrences: {duplicate_counts['exact_duplicate']}")
    print(
        "Conflicting duplicate occurrences: "
        f"{duplicate_counts['conflicting_duplicate']}"
    )


if __name__ == "__main__":
    main()
