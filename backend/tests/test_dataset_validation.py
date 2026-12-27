import pytest

from scripts.validate_prepared_dataset import validate_records


@pytest.fixture
def dataset_records():
    """Create a small, valid synthetic dataset."""

    documents = [
        {
            "doc_id": "DOC001",
            "record_id": "DOC001:variant-a",
            "source_type": "confluence",
            "title": "Deployment guide",
            "content": "Deployment procedure version A.",
        },
        {
            "doc_id": "DOC001",
            "record_id": "DOC001:variant-b",
            "source_type": "confluence",
            "title": "Deployment guide",
            "content": "Deployment procedure version B.",
        },
        {
            "doc_id": "DOC002",
            "record_id": "DOC002",
            "source_type": "confluence",
            "title": "Security policy",
            "content": "Access requires authorization.",
        },
        {
            "doc_id": "DOC003",
            "record_id": "DOC003",
            "source_type": "slack",
            "title": "Team discussion",
            "content": "Scheduled maintenance discussion.",
        },
    ]

    questions = [
        {
            "question_id": "Q001",
            "expected_doc_ids": ["DOC001"],
        },
        {
            "question_id": "Q002",
            "expected_doc_ids": [],
        },
    ]

    quarantined = [
        {
            "doc_id": "DOC004",
            "record_id": "DOC004",
        },
    ]

    manifest = {
        "total_documents": 4,
        "total_questions": 2,
        "quarantined_records": 1,
        "unique_ground_truth_ids": 1,
        "ground_truth_records": 2,
        "sampled_records": 2,
        "samples_per_source": 1,
        "source_distribution": {
            "confluence": 3,
            "slack": 1,
        },
        "affected_question_ids": ["Q001"],
    }

    return documents, questions, quarantined, manifest


def test_valid_dataset(dataset_records):
    validate_records(*dataset_records)


def test_document_count_mismatch(dataset_records):
    _, _, _, manifest = dataset_records
    manifest["total_documents"] = 10

    with pytest.raises(ValueError, match="Document count mismatch"):
        validate_records(*dataset_records)


def test_empty_document_content(dataset_records):
    documents, _, _, _ = dataset_records
    documents[0]["content"] = "   "

    with pytest.raises(ValueError, match="Empty or invalid"):
        validate_records(*dataset_records)


def test_duplicate_record_id(dataset_records):
    documents, _, _, _ = dataset_records

    documents[1]["record_id"] = documents[0]["record_id"]

    with pytest.raises(ValueError, match="Duplicate internal"):
        validate_records(*dataset_records)


def test_missing_ground_truth(dataset_records):
    _, questions, _, _ = dataset_records
    questions[0]["expected_doc_ids"] = ["UNKNOWN_DOC"]

    with pytest.raises(ValueError, match="Missing ground-truth"):
        validate_records(*dataset_records)


def test_duplicate_question_id(dataset_records):
    _, questions, _, _ = dataset_records

    questions[1]["question_id"] = questions[0]["question_id"]

    with pytest.raises(ValueError, match="Duplicate question IDs"):
        validate_records(*dataset_records)


def test_quarantined_document_in_corpus(dataset_records):
    _, _, quarantined, _ = dataset_records
    quarantined[0]["doc_id"] = "DOC001"

    with pytest.raises(ValueError, match="Quarantined documents"):
        validate_records(*dataset_records)


def test_source_distribution_mismatch(dataset_records):
    _, _, _, manifest = dataset_records

    manifest["source_distribution"]["slack"] = 10

    with pytest.raises(ValueError, match="Source distribution"):
        validate_records(*dataset_records)


def test_incorrect_sampling_quota(dataset_records):
    _, _, _, manifest = dataset_records
    manifest["samples_per_source"] = 2

    with pytest.raises(ValueError, match="Incorrect sample count"):
        validate_records(*dataset_records)


def test_evaluation_field_in_document(dataset_records):
    documents, _, _, _ = dataset_records

    documents[0]["gold_answer"] = "Evaluation information"

    with pytest.raises(ValueError, match="Invalid document schema"):
        validate_records(*dataset_records)


def test_affected_question_id_mismatch(dataset_records):
    _, _, _, manifest = dataset_records
    manifest["affected_question_ids"] = []

    with pytest.raises(ValueError, match="Affected question ID"):
        validate_records(*dataset_records)
