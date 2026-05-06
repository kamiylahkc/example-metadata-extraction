from datasets import load_dataset
from docling.document_converter import DocumentConverter
from tempfile import TemporaryDirectory
import numpy as np
import pandas as pd
from pathlib import Path
import logging

from utils import split_data, calculate_sample_size, sample_df

logger = logging.getLogger("ray")
logger.setLevel(logging.DEBUG)


converter = DocumentConverter()


def apply_ocr(images: np.array):
    full_text = ""
    with TemporaryDirectory() as tempdir:
        for i, img in enumerate(images):
            output_file = Path(tempdir) / f"{i}.png"
            output_file.write_bytes(img.get("bytes"))
            try:
                result = converter.convert(output_file)
                full_text += result.document.export_to_markdown() + "\n"
            except Exception as e:
                logger.info(f"Could not get plaintext from image: {e}")

    return full_text


def generate_plaintext(dataframe: pd.DataFrame):

    plaintexts = []
    total_records = len(dataframe)
    total_errors = 0

    for i, row in enumerate(dataframe.iterrows()):
        logger.info(f"Processing row {i+1}/{total_records}")
        images = row[1].get("page_images")
        try:
            text = apply_ocr(images)

        except Exception as e:
            logger.info(f"Could not get plaintext from entire document: {e}")
            total_errors += 1
            text = ""

        plaintexts.append(text)

    assert len(plaintexts) == total_records
    dataframe["plaintext"] = plaintexts

    return dataframe


def main(output_path: Path, random_state: int, test_only: bool):
    dataset = load_dataset("biglam/doab-metadata-extraction")
    train = dataset["train"]
    df = train.to_pandas()
    commerical_df = df[df["license_type"].isin(["CC BY" or "CC BY-SA" or " CC BY-ND"])]

    train_df, val_df, test_df = split_data(
        dataset_df=commerical_df, random_state=random_state
    )

    sample_size = calculate_sample_size(dataset_df=commerical_df)
    sampled_test_df = sample_df(
        dataset_df=test_df, sample_size=sample_size, random_state=random_state
    )

    if test_only:
        sampled_test_df_with_plaintext = generate_plaintext(sampled_test_df)

        logger.info("Saving dataframe...")
        sampled_test_df_with_plaintext.to_csv(output_path, compression="gzip")


if __name__ == "__main__":
    main(
        output_path=Path("../../data/test_DOAB_commerical_with_plaintext.csv.gz"),
        random_state=101,
        test_only=True,
    )
