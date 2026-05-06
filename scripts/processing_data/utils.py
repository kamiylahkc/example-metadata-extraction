import re
import pandas as pd
from sklearn.model_selection import train_test_split

import logging

logger = logging.getLogger("ray")
logger.setLevel(logging.DEBUG)


def split_data(dataset_df: pd.DataFrame, random_state: int = 101):
    ## open dataset here?
    logger.info(
        f"Spliting dataframe: {dataset_df.head()} using random seed {random_state}"
    )
    train_df, val_test_df = train_test_split(
        dataset_df, test_size=0.3, random_state=random_state, shuffle=True
    )
    val_df, test_df = train_test_split(
        val_test_df, test_size=0.66, random_state=random_state, shuffle=True
    )

    logger.info(f"{len(train_df)=}")
    logger.info(f"{len(val_df)=}")
    logger.info(f"{len(test_df)=}")

    return train_df, val_df, test_df


def calculate_sample_size(dataset_df: pd.DataFrame):
    logger.info("Calculating sample size for dataframe...")
    population_size = len(dataset_df)

    z_score = 1.96
    margin_of_error = 0.05
    std = 0.5

    numerator = (z_score**2 * (std * (1 - std))) / (margin_of_error**2)
    denominator = 1 + (numerator / population_size)

    n = numerator / denominator

    sample_size = round(n)
    logger.info(f"{sample_size=}")
    return sample_size


def sample_df(dataset_df: pd.DataFrame, sample_size: int, random_state: int):
    sampled_df = dataset_df.sample(
        n=sample_size, replace=False, random_state=random_state
    )
    return sampled_df


def clean_plaintext(text: str):
    text = text.replace("\r", "\n")
    text = re.sub(r"\n{2,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)

    text = re.sub(r"#+\s*", "", text)
    text = re.sub(r"<!--.*?-->", "", text)
    text = re.sub(r"<[^>]+>", "", text)

    text = re.sub(r"http:\s*//", "http://", text)
    text = re.sub(r"https:\s*//", "https://", text)

    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    text = re.sub(r"([a-zA-Z])(\d)", r"\1 \2", text)
    text = re.sub(r"(\d)([a-zA-Z])", r"\1 \2", text)

    text = text.replace("，", ",").replace("；", ";").replace("．", ".")
    text = (
        text.replace("–", "-")
        .replace("—", "-")
        .replace("’", "'")
        .replace("“", '"')
        .replace("”", '"')
    )

    text = text.strip()

    return text
