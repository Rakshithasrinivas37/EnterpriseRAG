# EnterpriseRAG-Bench Dataset

## Dataset Information

- Dataset: onyx-dot-app/EnterpriseRAG-Bench
- Provider: Onyx
- License: MIT (as declared in the dataset card)
- Format: Parquet
- Language: English
- Data type: Synthetic enterprise documents
- Revision: 69916e31c68aa5963c00248fd7f0bc12d04fd235

## Source References

- Hugging Face:
  https://huggingface.co/datasets/onyx-dot-app/EnterpriseRAG-Bench

- GitHub:
  https://github.com/onyx-dot-app/EnterpriseRAG-Bench

## Original Dataset Statistics

- Total documents: 511962
- Unique document IDs: 511958
- Evaluation questions: 500
- Enterprise sources: 9
- Unique expected document IDs: 722
- Ground-truth ID coverage: 100%

## Data Quality Findings

- No missing document IDs.
- Four conflicting duplicate ID occurrences.
- No exact duplicate records with repeated IDs.
- One evaluation question references an ambiguous document ID.
- Initial sequential sampling was biased towards Confluence.

## Development Dataset Preparation

- Sampling method: Stratified reservoir sampling
- Random seed: 42
- Additional samples per source: 500
- Ground-truth source document IDs: 722
- Ground-truth records: 723
- Additional sampled records: 4500
- Total development records: 5223
- Quarantined records: 6

## Conflict Resolution Policy

- Exact duplicate records may be deduplicated.
- Unreferenced conflicting variants are quarantined.
- Referenced conflicting variants are preserved.
- Internal record IDs uniquely identify each variant.
- Original source document IDs remain unchanged.

## Evaluation Policy

- Evaluation questions and answers are stored separately.
- Gold answers must not enter the searchable document index.
- Question qst_0413 is flagged for ambiguous document references.
- Development subset results must not be compared directly
  with full-corpus benchmark results.

## Known Limitations

- The development corpus is ground-truth-aware.
- Sampling is balanced rather than proportional to the full corpus.
- Near-duplicate detection has not yet been performed.
- Semantic correctness of gold answers has not been independently
  verified.
- Access-control metadata is not supplied by the source schema.

## Reproducibility

Run the following scripts from the project root:

1. scripts/explore_dataset.py
2. scripts/analyze_dataset.py
3. scripts/validate_ground_truth.py
4. scripts/audit_duplicate_ids.py
5. scripts/prepare_dataset.py
6. scripts/validate_prepared_dataset.py