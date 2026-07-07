import pandas as pd
import numpy as np
import datetime

def validate_data(df: pd.DataFrame) -> dict:
    """
    Validates data integrity, ranges, and consistency.
    """
    report = {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_records": len(df),
        "columns": list(df.columns),
        "column_checks": {},
        "integrity_issues": 0,
        "warnings": []
    }
    
    # 1. Check Unique Values / Key Constraint
    if 'ID' in df.columns:
        dupes = df['ID'].duplicated().sum()
        report['column_checks']['ID'] = {
            "unique": dupes == 0,
            "duplicate_count": int(dupes),
            "status": "PASS" if dupes == 0 else "FAIL"
        }
        if dupes > 0:
            report['integrity_issues'] += dupes
            report['warnings'].append(f"Primary key column 'ID' contains {dupes} duplicate entries.")
            
    # 2. Check Range Integrity
    # Year of birth check
    if 'Year_Birth' in df.columns:
        curr_year = datetime.datetime.now().year
        invalid_years = ((df['Year_Birth'] < 1900) | (df['Year_Birth'] > curr_year)).sum()
        report['column_checks']['Year_Birth'] = {
            "invalid_range_count": int(invalid_years),
            "status": "PASS" if invalid_years == 0 else "WARNING"
        }
        if invalid_years > 0:
            report['warnings'].append(f"Column 'Year_Birth' contains {invalid_years} values outside valid range (1900 - {curr_year}).")
            
    # Income check (should be positive and within reasonable scale)
    if 'Income' in df.columns:
        neg_income = (df['Income'] < 0).sum()
        null_income = df['Income'].isnull().sum()
        report['column_checks']['Income'] = {
            "negative_count": int(neg_income),
            "null_count": int(null_income),
            "status": "PASS" if (neg_income == 0 and null_income == 0) else "WARNING"
        }
        if neg_income > 0:
            report['warnings'].append(f"Column 'Income' contains {neg_income} negative values.")
        if null_income > 0:
            report['warnings'].append(f"Column 'Income' contains {null_income} missing values.")

    # Dates consistency (e.g. Dt_Customer should not be in the future)
    date_cols = [c for c in df.columns if 'date' in c.lower() or 'dt_' in c.lower()]
    for col in date_cols:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            future_dates = (df[col] > pd.Timestamp.now()).sum()
            report['column_checks'][col] = {
                "future_dates_count": int(future_dates),
                "status": "PASS" if future_dates == 0 else "WARNING"
            }
            if future_dates > 0:
                report['warnings'].append(f"Column '{col}' contains {future_dates} future date records.")
                
    # 3. Categorical values consistency
    cat_cols = df.select_dtypes(include=['object']).columns
    for col in cat_cols:
        # Check if there are columns with very high cardinality or empty values
        cardinality = df[col].nunique()
        nulls = df[col].isnull().sum()
        report['column_checks'][col] = {
            "cardinality": int(cardinality),
            "null_count": int(nulls),
            "status": "PASS" if nulls == 0 else "WARNING"
        }
        
    return report

def generate_validation_report_markdown(report: dict) -> str:
    """
    Converts validation report dictionary into a markdown document.
    """
    md = []
    md.append(f"# Data Validation Report")
    md.append(f"**Generated on**: {report['timestamp']}")
    md.append(f"**Total Records Checked**: {report['total_records']}")
    md.append(f"**Integrity Issues Identified**: {report['integrity_issues']}")
    md.append("\n## Column Checks Summary\n")
    
    md.append("| Column Name | Metric / Status | Status |")
    md.append("| --- | --- | --- |")
    for col, details in report['column_checks'].items():
        details_str = ", ".join([f"{k}: {v}" for k, v in details.items() if k != 'status'])
        md.append(f"| {col} | {details_str} | **{details['status']}** |")
        
    md.append("\n## Warnings & Integrity Logs\n")
    if not report['warnings']:
        md.append("*No issues or warnings found. Dataset integrity is excellent!*")
    else:
        for warn in report['warnings']:
            md.append(f"- [WARNING] {warn}")
            
    return "\n".join(md)
