import re
import pandas as pd
from pathlib import Path

from utils import clean_plaintext


def clean_data(dataframe: pd.DataFrame):
    label_remapping = {
        "title": "work_main_title",
        "subtitle": "instance_subtitle",
        "subjects": "work_subjects",
        "": "extracted_simple_place",
        "publisher": "extracted_simple_agent",
        "publication_year": "extracted_simple_date",
        "authors": "work_contributions",
    }

    print("Renaming columns...")
    dataframe = dataframe.rename(columns=label_remapping)
    dataframe["id"] = dataframe["record_id"]
    dataframe["lccn"] = dataframe["record_id"]
    dataframe["instance_main_title"] = dataframe["work_main_title"]

    fill_values = {
        # "work_main_title": "",
        # "instance_subtitle": "",
        "work_subjects": "[]",
        # "extracted_simple_place": "",
        # "extracted_simple_agent": "",
        # "extracted_simple_date": "",
        # "instance_main_title": "",
        "work_contributions": "[]",
    }

    print("Fill NaN values")
    dataframe = dataframe.fillna(value=fill_values)

    print("Formatting subjects")
    dataframe["work_subjects"] = dataframe["work_subjects"].apply(
        lambda x: str(
            [{"label": label, "uri": ""} for label in re.findall(r"'([^']+)'", x)]
        )
    )

    print("Cleaning plaintext")
    dataframe["plaintext"] = dataframe["plaintext"].apply(lambda x: clean_plaintext(x))
    dataframe["plaintext"] = dataframe["plaintext"].apply(lambda x: [x])

    print("Dropping image bytes")
    dataframe.drop(columns=["page_images"], inplace=True)
    return dataframe


def main(original_data_path: Path, output_path: Path):
    print("Reading dataframe")
    dataframe = pd.read_csv(original_data_path, index_col=0)
    print("Cleaning data")
    dataframe = clean_data(dataframe)
    print("Saving cleaned dataframe")
    dataframe.to_csv(output_path, compression="gzip", index=False)


if __name__ == "__main__":
    main(
        original_data_path="../../data/test_DOAB_commerical_with_plaintext.csv.gz",
        output_path="../../data/formatted_test_DOAB_commercial_with_plaintext_sampled_42.csv.gz",
    )
