import os
import sys

# Ensure src module is importable
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from src.utils import setup_logging
from src.generate_messy_data import generate_messy_dataset
from src.load_data import load_dataset
from src.clean_data import DataCleaner
from src.validation import validate_data, generate_validation_report_markdown
from src.visualization import generate_static_charts
from src.export import export_cleaned_dataset, export_summary_statistics
from src.report_generator import generate_pdf_report, generate_excel_report

def main():
    # 1. Setup Logging
    logger = setup_logging()
    logger.info("Initializing Data Cleaning & Reporting Automation Pipeline...")
    
    raw_path = "data/raw/customer_data_messy.csv"
    
    # 2. Check/Generate messy dataset
    if not os.path.exists(raw_path):
        logger.info("Raw dataset not found. Generating sample messy dataset...")
        generate_messy_dataset(raw_path)
        
    # 3. Load Dataset
    logger.info("Step 1: Loading raw dataset...")
    df_raw = load_dataset(raw_path)
    
    # 4. Clean Data
    logger.info("Step 2: Cleaning dataset...")
    cleaner = DataCleaner(df_raw)
    df_clean, cleaning_log_df = cleaner.execute_all(id_col="ID")
    
    # 5. Validate Data
    logger.info("Step 3: Validating dataset...")
    val_report = validate_data(df_clean)
    val_md = generate_validation_report_markdown(val_report)
    
    # Save validation report
    os.makedirs("reports", exist_ok=True)
    with open("reports/validation_report.md", "w") as f:
        f.write(val_md)
    logger.info("Saved data validation report to reports/validation_report.md")
    
    # 6. Generate Static Charts
    logger.info("Step 4: Generating Exploratory Data Analysis (EDA) static charts...")
    generate_static_charts(df_raw, df_clean)
    
    # 7. Export Cleaned Dataset & Summary Stats
    logger.info("Step 5: Exporting cleaned files...")
    csv_path, xlsx_path = export_cleaned_dataset(df_clean)
    stats_path = export_summary_statistics(df_clean)
    
    # 8. Generate Reports
    logger.info("Step 6: Generating automated reports (PDF & Excel)...")
    generate_pdf_report(df_raw, df_clean, cleaning_log_df, val_report)
    generate_excel_report(df_clean, cleaning_log_df, df_clean.describe())
    
    logger.info("Pipeline executed successfully! All output files are available in data/ and reports/ directories.")

if __name__ == "__main__":
    main()
