import os
import pandas as pd
from src.utils import get_logger

logger = get_logger()

def load_dataset(file_path):
    """
    Loads a dataset from CSV or Excel file.
    """
    if not os.path.exists(file_path):
        err_msg = f"File not found: {file_path}"
        logger.error(err_msg)
        raise FileNotFoundError(err_msg)
        
    ext = os.path.splitext(file_path)[1].lower()
    logger.info(f"Attempting to load file: {file_path}")
    
    try:
        if ext == '.csv':
            df = pd.read_csv(file_path)
        elif ext in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path)
        else:
            raise ValueError(f"Unsupported file format: {ext}. Only CSV and Excel are supported.")
            
        logger.info(f"Successfully loaded dataset with shape: {df.shape}")
        return df
    except Exception as e:
        logger.error(f"Error loading file {file_path}: {e}")
        raise e

def get_dataset_info(df):
    """
    Extracts summary statistics and structural info about the dataset.
    """
    info = {}
    info['shape'] = df.shape
    info['rows'] = df.shape[0]
    info['columns'] = df.shape[1]
    
    # Data Types
    dtypes_dict = df.dtypes.astype(str).to_dict()
    info['dtypes'] = dtypes_dict
    
    # Memory Usage
    memory_usage = df.memory_usage(deep=True).sum()
    info['memory_usage_bytes'] = int(memory_usage)
    info['memory_usage_mb'] = round(memory_usage / (1024 * 1024), 2)
    
    # Missing Values
    missing_values = df.isnull().sum()
    info['missing_values'] = missing_values.to_dict()
    info['total_missing'] = int(missing_values.sum())
    
    # Duplicates (based on all columns, or ID columns if present)
    duplicate_rows = df.duplicated().sum()
    info['duplicate_rows'] = int(duplicate_rows)
    
    # Summary Statistics
    numeric_df = df.select_dtypes(include=['number'])
    if not numeric_df.empty:
        info['numeric_summary'] = numeric_df.describe().to_dict()
    else:
        info['numeric_summary'] = {}
        
    categorical_df = df.select_dtypes(exclude=['number'])
    if not categorical_df.empty:
        info['categorical_summary'] = categorical_df.describe(include='all').to_dict()
    else:
        info['categorical_summary'] = {}
        
    return info
