from pprint import pprint

from datasets import load_dataset
from huggingface_hub import HfApi

DATASET_ID = "onyx-dot-app/EnterpriseRAG-Bench"


def explore_dataset(
    config_name: str,
    revision: str,
) -> None:
    """Inspect a dataset configuration without a full download."""

    dataset = load_dataset(
        DATASET_ID,
        name=config_name,
        split="test",
        revision=revision,
        streaming=True,
    )

    print("\n" + "=" * 60)
    print(f"Configuration: {config_name}")
    print("=" * 60)

    print("\nDataset features:")
    pprint(dataset.features)

    sample = next(iter(dataset))

    print("\nColumn names:")
    pprint(list(sample.keys()))

    print("\nField types:")
    for key, value in sample.items():
        print(f"{key}: {type(value).__name__}")

    print("\nSample record:")
    for key, value in sample.items():
        preview = repr(value)

        print(f"\n{key}:")
        print(preview[:1000])


def main() -> None:
    """Explore the document and question configurations."""

    api = HfApi()
    revision = api.dataset_info(DATASET_ID).sha

    if not revision:
        raise RuntimeError("Unable to resolve dataset revision")

    print(f"Dataset: {DATASET_ID}")
    print(f"Revision: {revision}")

    explore_dataset("documents", revision)
    explore_dataset("questions", revision)


if __name__ == "__main__":
    main()
