from collections import Counter
from hashlib import sha256
from itertools import islice
from statistics import mean, median

from datasets import load_dataset

DATASET_ID = "onyx-dot-app/EnterpriseRAG-Bench"
REVISION = "69916e31c68aa5963c00248fd7f0bc12d04fd235"

DOCUMENT_LIMIT = 1000


def load_configuration(config_name: str):
    return load_dataset(
        DATASET_ID,
        name=config_name,
        split="test",
        revision=REVISION,
        streaming=True,
    )


def print_counter(title: str, counter: Counter) -> None:
    print(f"\n{title}:")

    for key, count in counter.most_common():
        print(f"  {key}: {count}")


def analyze_documents() -> set[str]:
    dataset = load_configuration("documents")

    source_counts = Counter()
    missing_values = Counter()
    document_ids = Counter()
    content_hashes = Counter()

    document_lengths = []
    total_documents = 0

    fields = [
        "doc_id",
        "source_type",
        "title",
        "content",
    ]

    for document in islice(dataset, DOCUMENT_LIMIT):
        total_documents += 1

        for field in fields:
            value = document.get(field)

            if value is None or (isinstance(value, str) and not value.strip()):
                missing_values[field] += 1

        doc_id = document.get("doc_id")
        source_type = document.get("source_type")
        content = document.get("content")

        source_counts[source_type or "UNKNOWN"] += 1

        if doc_id:
            document_ids[doc_id] += 1

        if content and content.strip():
            document_lengths.append(len(content))

            content_hash = sha256(content.encode("utf-8")).hexdigest()

            content_hashes[content_hash] += 1

    duplicate_ids = sum(count - 1 for count in document_ids.values() if count > 1)

    duplicate_content = sum(count - 1 for count in content_hashes.values() if count > 1)

    print("\n=== DOCUMENT ANALYSIS ===")
    print(f"Documents inspected: {total_documents}")
    print(f"Unique document IDs: {len(document_ids)}")
    print(f"Duplicate IDs: {duplicate_ids}")
    print(f"Duplicate content records: {duplicate_content}")

    print_counter("Source distribution", source_counts)
    print_counter("Missing or empty fields", missing_values)

    if document_lengths:
        print("\nDocument length statistics (characters):")
        print(f"Minimum: {min(document_lengths)}")
        print(f"Maximum: {max(document_lengths)}")
        print(f"Mean: {mean(document_lengths):.2f}")
        print(f"Median: {median(document_lengths)}")

    return set(document_ids)


def analyze_questions(sample_document_ids: set[str]) -> None:
    dataset = load_configuration("questions")

    question_types = Counter()
    source_types = Counter()
    question_ids = Counter()
    expected_document_ids = set()

    total_questions = 0
    questions_without_references = 0
    reference_counts = []

    for question in dataset:
        total_questions += 1

        question_id = question.get("question_id")
        if question_id:
            question_ids[question_id] += 1

        question_types[question.get("question_type") or "UNKNOWN"] += 1

        source_types.update(question.get("source_types") or [])

        references = question.get("expected_doc_ids") or []

        expected_document_ids.update(references)
        reference_counts.append(len(references))

        if not references:
            questions_without_references += 1

    duplicate_question_ids = sum(
        count - 1 for count in question_ids.values() if count > 1
    )

    matched_ids = expected_document_ids & sample_document_ids

    print("\n=== QUESTION ANALYSIS ===")
    print(f"Total questions: {total_questions}")
    print(f"Unique question IDs: {len(question_ids)}")
    print(f"Duplicate question IDs: {duplicate_question_ids}")

    print(f"Questions without document references: {questions_without_references}")

    print(f"Unique expected document IDs: {len(expected_document_ids)}")

    print(f"Expected IDs found in document sample: {len(matched_ids)}")

    if reference_counts:
        print(f"Average expected documents per question: {mean(reference_counts):.2f}")

    print_counter(
        "Question type distribution",
        question_types,
    )

    print_counter(
        "Question source distribution",
        source_types,
    )


def main() -> None:
    print(f"Dataset: {DATASET_ID}")
    print(f"Revision: {REVISION}")

    document_ids = analyze_documents()
    analyze_questions(document_ids)


if __name__ == "__main__":
    main()
