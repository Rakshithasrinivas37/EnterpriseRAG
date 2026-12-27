import json
import random
from collections import Counter
from pathlib import Path

from analyze_dataset import DATASET_ID, REVISION, load_configuration
from audit_duplicate_ids import generate_fingerprint

SEED = 42
SAMPLES_PER_SOURCE = 500

OUTPUT_DIR = Path("data/processed/enterprise_rag_bench")

SOURCES = {
    "slack",
    "gmail",
    "linear",
    "google_drive",
    "hubspot",
    "fireflies",
    "github",
    "jira",
    "confluence",
}

CONFLICTING_IDS = {
    "dsid_f292876dbb47462d85997383af306490",
    "dsid_8a0c5430bac64f8da21c2cee5a7f4df5",
    "dsid_feb1e9063ebb4947bb4f935393c01f0f",
    "dsid_6df52fdb96ae4edcb76464738bca3340",
}


def write_jsonl(path: Path, records: list[dict]) -> None:
    """Write records to a JSON Lines file."""

    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def main() -> None:
    rng = random.Random(SEED)

    questions = list(load_configuration("questions"))

    expected_ids = {
        doc_id for question in questions for doc_id in question["expected_doc_ids"]
    }

    affected_question_ids = [
        question["question_id"]
        for question in questions
        if CONFLICTING_IDS.intersection(question["expected_doc_ids"])
    ]

    reservoirs: dict[str, list[dict]] = {source: [] for source in SOURCES}

    eligible_counts = Counter()
    conflicting_counts = Counter()
    seen_ids: set[str] = set()

    ground_truth_records = []
    quarantined_records = []

    documents = load_configuration("documents")

    for index, document in enumerate(documents, start=1):
        doc_id = document["doc_id"]
        source = document["source_type"]

        record = dict(document)

        if doc_id in CONFLICTING_IDS:
            conflicting_counts[doc_id] += 1

            fingerprint = generate_fingerprint(document)

            record["record_id"] = f"{doc_id}:{fingerprint}"

            if doc_id not in expected_ids:
                quarantined_records.append(record)
                continue

        else:
            if doc_id in seen_ids:
                raise ValueError(f"Unexpected duplicate ID: {doc_id}")

            seen_ids.add(doc_id)
            record["record_id"] = doc_id

        content = document.get("content")

        if not content or not content.strip():
            if doc_id in expected_ids:
                raise ValueError(f"Empty ground-truth document: {doc_id}")

            continue

        if doc_id in expected_ids:
            ground_truth_records.append(record)

        elif source in SOURCES:
            eligible_counts[source] += 1

            reservoir = reservoirs[source]

            if len(reservoir) < SAMPLES_PER_SOURCE:
                reservoir.append(record)

            else:
                position = rng.randrange(eligible_counts[source])

                if position < SAMPLES_PER_SOURCE:
                    reservoir[position] = record

        if index % 50000 == 0:
            print(f"Processed documents: {index}")

    sampled_records = [
        record for source in sorted(SOURCES) for record in reservoirs[source]
    ]

    final_records = ground_truth_records + sampled_records

    found_ids = {record["doc_id"] for record in ground_truth_records}

    missing_ids = expected_ids - found_ids

    if missing_ids:
        raise ValueError(f"Missing ground-truth IDs: {missing_ids}")

    for source, records in reservoirs.items():
        if len(records) != SAMPLES_PER_SOURCE:
            raise ValueError(f"Insufficient samples for source: {source}")

    for doc_id in CONFLICTING_IDS:
        if conflicting_counts[doc_id] != 2:
            raise ValueError(f"Unexpected variant count for {doc_id}")

    record_ids = {record["record_id"] for record in final_records}

    if len(record_ids) != len(final_records):
        raise ValueError("Duplicate internal record IDs")

    source_distribution = Counter(record["source_type"] for record in final_records)

    manifest = {
        "dataset": DATASET_ID,
        "revision": REVISION,
        "random_seed": SEED,
        "sampling_strategy": "ground_truth_plus_stratified_reservoir",
        "samples_per_source": SAMPLES_PER_SOURCE,
        "total_documents": len(final_records),
        "ground_truth_records": len(ground_truth_records),
        "unique_ground_truth_ids": len(found_ids),
        "sampled_records": len(sampled_records),
        "total_questions": len(questions),
        "quarantined_records": len(quarantined_records),
        "affected_question_ids": affected_question_ids,
        "source_distribution": dict(source_distribution),
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    write_jsonl(
        OUTPUT_DIR / "documents.jsonl",
        final_records,
    )

    write_jsonl(
        OUTPUT_DIR / "evaluation_questions.jsonl",
        questions,
    )

    write_jsonl(
        OUTPUT_DIR / "quarantined_records.jsonl",
        quarantined_records,
    )

    with (OUTPUT_DIR / "manifest.json").open("w", encoding="utf-8") as file:
        json.dump(manifest, file, indent=4)

    print("\n=== DATASET PREPARATION SUMMARY ===")
    print(json.dumps(manifest, indent=4))


if __name__ == "__main__":
    main()
