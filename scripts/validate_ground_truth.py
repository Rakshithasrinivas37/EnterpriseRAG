from collections import Counter

from analyze_dataset import load_configuration


def main() -> None:
    questions = load_configuration("questions")

    expected_ids: set[str] = set()
    questions_without_references = Counter()
    total_questions = 0

    for question in questions:
        total_questions += 1

        references = question.get("expected_doc_ids") or []

        expected_ids.update(references)

        if not references:
            questions_without_references[question.get("question_type", "UNKNOWN")] += 1

    print(f"Total questions: {total_questions}")
    print(f"Unique expected document IDs: {len(expected_ids)}")

    print("\nQuestions without document references:")

    for category, count in questions_without_references.most_common():
        print(f"  {category}: {count}")

    documents = load_configuration("documents").select_columns(
        ["doc_id", "source_type"]
    )

    matched_ids: set[str] = set()
    document_ids: set[str] = set()
    source_counts = Counter()

    total_documents = 0
    duplicate_ids = 0
    missing_document_ids = 0

    for document in documents:
        total_documents += 1

        doc_id = document.get("doc_id")
        source_type = document.get("source_type")

        source_counts[source_type or "UNKNOWN"] += 1

        if not doc_id or not doc_id.strip():
            missing_document_ids += 1

        else:
            if doc_id in document_ids:
                duplicate_ids += 1

            document_ids.add(doc_id)

            if doc_id in expected_ids:
                matched_ids.add(doc_id)

        if total_documents % 50000 == 0:
            print(f"Documents scanned: {total_documents}")

    missing_ids = expected_ids - matched_ids

    print("\n=== GROUND-TRUTH VALIDATION ===")

    print(f"Total documents: {total_documents}")
    print(f"Unique document IDs: {len(document_ids)}")
    print(f"Duplicate document IDs: {duplicate_ids}")
    print(f"Missing document IDs: {missing_document_ids}")

    print(f"Expected IDs: {len(expected_ids)}")
    print(f"Matched IDs: {len(matched_ids)}")
    print(f"Unmatched IDs: {len(missing_ids)}")

    if expected_ids:
        coverage = len(matched_ids) / len(expected_ids) * 100
        print(f"Ground-truth coverage: {coverage:.2f}%")

    print("\nFull corpus source distribution:")

    for source, count in source_counts.most_common():
        print(f"  {source}: {count}")

    if missing_ids:
        print("\nMissing expected document IDs:")

        for doc_id in sorted(missing_ids):
            print(f"  {doc_id}")

    if not missing_ids and expected_ids:
        print("\nAll expected document IDs verified.")


if __name__ == "__main__":
    main()
