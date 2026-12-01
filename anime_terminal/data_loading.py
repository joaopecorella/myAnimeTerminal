"""Reading config.yaml and the CSV datasets."""

import logging
from pathlib import Path

import pandas as pd
import yaml

logger = logging.getLogger(__name__)


def load_config(filepath, index: str):
    '''
    Loads YAML configuration.

    Args:
        filepath (str | Path): Path to the YAML config.
        index (str): The string index of the data.

    Raises:
        FileNotFoundError: If the file does not exist.
        RecursionError: If the file cannot be read or the index is missing.
    '''
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"File not found {filepath}")
    try:
        with open(filepath, encoding="utf-8") as file:
            config = yaml.safe_load(file)
            values = config[index]
    except Exception as e:
        logger.exception("Could not read %r from %s", index, filepath)
        raise RecursionError(f"Failed to load data. {filepath}") from e
    logger.debug("Loaded %d %s from %s", len(values), index, filepath.name)
    return values


def load_data(filepath, sep=None):
    '''
    Loads CSV data with optional parameters.

    Args:
        filepath (str | Path): Path to the dataset.
        sep (str, optional): Type of column separator.

    Returns:
        pd.DataFrame: Loaded DataFrame.

    Raises:
        FileNotFoundError: If the file does not exist.
        RecursionError: If parsing fails.
    '''
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"File not found {filepath}")
    try:
        if sep is not None:
            data = pd.read_csv(filepath, sep=sep)
        else:
            data = pd.read_csv(filepath)
    except Exception as e:
        logger.exception("Could not parse %s", filepath)
        raise RecursionError(f"Failed to load data. {filepath}") from e
    logger.info("Loaded %s (%d rows)", filepath.name, len(data))
    return data
