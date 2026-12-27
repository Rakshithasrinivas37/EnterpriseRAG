import json
from collections import Counter
from pathlib import Path

DATA_DIR = Path("data/processed/enterprise_rag_bench")

DOCUMENT_FIELDS = {
    "doc_id",
    "record_id",
    "source_type",
    "title",
    "content",
}


def load_jsonl(path: Path) -> list[dict]:
    """Load records from a JSON Lines file."""

    with path.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def require(condition: bool, message: str) -> None:
    """Raise an exception when validation fails."""

    if not condition:
        raise ValueError(message)


def validate_records(
    documents: list[dict],
    questions: list[dict],
    quarantined: list[dict],
    manifest: dict,
) -> None:
    """Validate prepared dataset integrity."""

    require(
        len(documents) == manifest["total_documents"],
        "Document count mismatch",
    )

    require(
        len(questions) == manifest["total_questions"],
        "Question count mismatch",
    )

    require(
        len(quarantined) == manifest["quarantined_records"],
        "Quarantined record count mismatch",
    )

    for document in documents:
        require(
            set(document) == DOCUMENT_FIELDS,
            "Invalid document schema",
        )

        require(
            isinstance(document["content"], str) and bool(document["content"].strip()),
            "Empty or invalid document content",
        )

    record_ids = {document["record_id"] for document in documents}

    require(
        len(record_ids) == len(documents),
        "Duplicate internal record IDs",
    )

    question_ids = {question["question_id"] for question in questions}

    require(
        len(question_ids) == len(questions),
        "Duplicate question IDs",
    )

    document_ids = {document["doc_id"] for document in documents}

    expected_ids = {
        doc_id for question in questions for doc_id in question["expected_doc_ids"]
    }

    require(
        expected_ids.issubset(document_ids),
        "Missing ground-truth document IDs",
    )

    require(
        len(expected_ids) == manifest["unique_ground_truth_ids"],
        "Ground-truth ID count mismatch",
    )

    quarantined_ids = {document["doc_id"] for document in quarantined}

    require(
        document_ids.isdisjoint(quarantined_ids),
        "Quarantined documents found in prepared corpus",
    )

    distribution = Counter(document["source_type"] for document in documents)

    require(
        dict(distribution) == manifest["source_distribution"],
        "Source distribution mismatch",
    )

    sampled_documents = [
        document for document in documents if document["doc_id"] not in expected_ids
    ]

    require(
        len(sampled_documents) == manifest["sampled_records"],
        "Sampled document count mismatch",
    )

    require(
        len(documents) - len(sampled_documents) == manifest["ground_truth_records"],
        "Ground-truth record count mismatch",
    )

    sampled_distribution = Counter(
        document["source_type"] for document in sampled_documents
    )

    for source in distribution:
        require(
            sampled_distribution[source] == manifest["samples_per_source"],
            f"Incorrect sample count for {source}",
        )

    id_counts = Counter(document["doc_id"] for document in documents)

    ambiguous_ids = {doc_id for doc_id, count in id_counts.items() if count > 1}

    affected_questions = {
        question["question_id"]
        for question in questions
        if ambiguous_ids.intersection(question["expected_doc_ids"])
    }

    require(
        affected_questions == set(manifest["affected_question_ids"]),
        "Affected question ID mismatch",
    )


def main() -> None:
    documents = load_jsonl(DATA_DIR / "documents.jsonl")

    questions = load_jsonl(DATA_DIR / "evaluation_questions.jsonl")

    quarantined = load_jsonl(DATA_DIR / "quarantined_records.jsonl")

    with (DATA_DIR / "manifest.json").open(encoding="utf-8") as file:
        manifest = json.load(file)

    validate_records(
        documents,
        questions,
        quarantined,
        manifest,
    )

    print("All prepared dataset validation checks passed.")


if __name__ == "__main__":
    main()
