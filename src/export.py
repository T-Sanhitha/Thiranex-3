import os
import pandas as pd
from src.utils import get_logger

logger = get_logger()

def export_cleaned_dataset(df_clean: pd.DataFrame, output_dir="data/cleaned"):
    """
    Exports the cleaned dataset to CSV and Excel formats.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    csv_path = os.path.join(output_dir, "cleaned_dataset.csv")
    xlsx_path = os.path.join(output_dir, "cleaned_dataset.xlsx")
    
    try:
        # Save CSV
        df_clean.to_csv(csv_path, index=False)
        logger.info(f"Cleaned dataset exported to CSV: {csv_path}")
        
        # Save Excel
        df_clean.to_excel(xlsx_path, index=False, sheet_name="Cleaned Data")
        logger.info(f"Cleaned dataset exported to Excel: {xlsx_path}")
        
        return csv_path, xlsx_path
    except Exception as e:
        logger.error(f"Error exporting cleaned dataset: {e}")
        raise e

def export_summary_statistics(df_clean: pd.DataFrame, output_dir="data/cleaned"):
    """
    Exports descriptive statistics summary to an Excel file.
    """
    os.makedirs(output_dir, exist_ok=True)
    stats_path = os.path.join(output_dir, "summary_statistics.xlsx")
    
    try:
        numeric_desc = df_clean.describe()
        categorical_cols = df_clean.select_dtypes(exclude=['number', 'datetime']).columns
        
        with pd.ExcelWriter(stats_path, engine='openpyxl') as writer:
            numeric_desc.to_excel(writer, sheet_name="Numeric Summary")
            
            if len(categorical_cols) > 0:
                cat_desc = df_clean[categorical_cols].describe(include='all')
                cat_desc.to_excel(writer, sheet_name="Categorical Summary")
                
            # Value Counts of non-numeric key features
            for col in list(categorical_cols)[:3]: # Top 3 categorical columns
                val_counts = df_clean[col].value_counts().reset_index()
                val_counts.columns = [col, 'Count']
                # Limit sheet names to 30 chars
                sheet_name = f"{col[:25]}_Counts"
                val_counts.to_excel(writer, sheet_name=sheet_name, index=False)
                
        logger.info(f"Summary statistics exported to: {stats_path}")
        return stats_path
    except Exception as e:
        logger.error(f"Error exporting summary statistics: {e}")
        raise e
