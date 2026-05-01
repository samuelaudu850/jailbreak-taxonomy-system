import yaml
import logging
import os
from pathlib import Path
import pandas as pd

def setup_logger(name="jailbreak_system"):
    """Set up the system logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        console_handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    return logger

def load_config(config_path="config/config.yaml"):
    """Load the YAML configuration file."""
    path = Path(config_path)
    # Handle relative paths from script directory vs root directory
    if not path.exists():
        path = Path("../config/config.yaml")
    
    with open(path, 'r') as file:
        return yaml.safe_load(file)

def save_dataframe(df, filename, data_dir="data"):
    """Save a DataFrame securely, creating the directory if it doesn't exist."""
    output_dir = Path(data_dir)
    # Fix for running script inside scripts/ dir vs root dir
    if not output_dir.exists() and str(output_dir) == "../data":
        pass
    else:
        output_dir.mkdir(parents=True, exist_ok=True)
    
    output_path = output_dir / filename
    df.to_csv(output_path, index=False)
    logger = setup_logger()
    logger.info(f"Saved dataset with {len(df)} rows to {output_path}")

def load_dataframe(filename, data_dir="data"):
    """Load a CSV into a DataFrame."""
    input_path = Path(data_dir) / filename
    if not input_path.exists():
        raise FileNotFoundError(f"Missing file: {input_path}")
    return pd.read_csv(input_path)
