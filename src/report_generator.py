import os
import pandas as pd
import datetime
from fpdf import FPDF
import xlsxwriter
from src.utils import get_logger

logger = get_logger()

# PDF Generator subclass
class DataQualityPDFReport(FPDF):
    def header(self):
        # Arial bold
        self.set_font('Helvetica', 'B', 15)
        # Title
        self.set_text_color(43, 63, 107) # Deep Blue
        self.cell(0, 10, 'Data Cleaning & Quality Automation Report', border=0, ln=1, align='L')
        # Line break
        self.set_draw_color(43, 63, 107)
        self.line(10, 20, 200, 20)
        self.ln(5)

    def footer(self):
        # Position at 1.5 cm from bottom
        self.set_y(-15)
        # Arial italic 8
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(128, 128, 128)
        # Page number
        self.cell(0, 10, f'Page {self.page_no()} | Generated on {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 0, 0, 'C')

def generate_pdf_report(df_raw, df_clean, cleaning_log_df, validation_report, chart_dir="reports/charts", output_pdf="reports/pdf/quality_report.pdf"):
    """
    Generates a stunning, production-ready PDF quality report.
    """
    os.makedirs(os.path.dirname(output_pdf), exist_ok=True)
    
    pdf = DataQualityPDFReport()
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Title Section
    pdf.set_font('Helvetica', 'B', 24)
    pdf.set_text_color(43, 63, 107)
    pdf.ln(10)
    pdf.cell(0, 15, "EXECUTIVE SUMMARY", ln=1, align="L")
    pdf.set_font('Helvetica', '', 11)
    pdf.set_text_color(50, 50, 50)
    
    # Summary Info
    summary_text = (
        f"This automated report details the quality checks, cleaning steps, and structure of the processed dataset. "
        f"The raw dataset originally contained {len(df_raw)} records across {df_raw.shape[1]} features. "
        f"Following automated data correction, validation, and type-coercion, the cleaned dataset contains {len(df_clean)} "
        f"records and {df_clean.shape[1]} features. A total of {len(cleaning_log_df)} discrete processing transformations were executed."
    )
    pdf.multi_cell(0, 6, summary_text)
    pdf.ln(5)
    
    # KPI Grid
    pdf.set_fill_color(240, 244, 248)
    pdf.set_draw_color(200, 200, 200)
    pdf.rect(10, pdf.get_y(), 190, 30, 'DF')
    pdf.set_y(pdf.get_y() + 5)
    pdf.set_font('Helvetica', 'B', 10)
    pdf.set_text_color(43, 63, 107)
    
    # Columns for KPI
    pdf.cell(45, 8, "Original Row Count", align="C")
    pdf.cell(45, 8, "Cleaned Row Count", align="C")
    pdf.cell(50, 8, "Cleaning Steps Applied", align="C")
    pdf.cell(50, 8, "Validation Warnings", align="C")
    pdf.ln(8)
    
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(220, 50, 50) # Red-ish for raw count
    pdf.cell(45, 8, str(len(df_raw)), align="C")
    pdf.set_text_color(40, 160, 40) # Green-ish for clean count
    pdf.cell(45, 8, str(len(df_clean)), align="C")
    pdf.set_text_color(43, 63, 107)
    pdf.cell(50, 8, str(len(cleaning_log_df)), align="C")
    pdf.cell(50, 8, str(len(validation_report.get('warnings', []))), align="C")
    pdf.ln(15)
    
    # Section: Data Cleaning History
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(43, 63, 107)
    pdf.cell(0, 10, "DATA CLEANING PIPELINE LOG", ln=1)
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(50, 50, 50)
    
    # Draw table for cleaning steps
    pdf.set_fill_color(43, 63, 107)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font('Helvetica', 'B', 9)
    pdf.cell(40, 7, "Step Type", border=1, fill=True)
    pdf.cell(115, 7, "Description", border=1, fill=True)
    pdf.cell(35, 7, "Affected Rows", border=1, fill=True, ln=1)
    
    pdf.set_text_color(50, 50, 50)
    pdf.set_font('Helvetica', '', 8)
    for idx, row in cleaning_log_df.head(10).iterrows():
        pdf.cell(40, 6, str(row['Step']), border=1)
        pdf.cell(115, 6, str(row['Description']), border=1)
        pdf.cell(35, 6, str(row['Records Affected']), border=1, ln=1, align="C")
    
    if len(cleaning_log_df) > 10:
        pdf.cell(190, 6, f"...and {len(cleaning_log_df) - 10} more cleaning steps.", border=1, ln=1, align="C")
        
    pdf.ln(10)
    
    # Page Break for Visualizations
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(43, 63, 107)
    pdf.cell(0, 10, "VISUAL EXPLORATION & QUALITY METRICS", ln=1)
    pdf.ln(5)
    
    # Embed charts
    matrix_path = os.path.join(chart_dir, "missing_value_matrix.png")
    corr_path = os.path.join(chart_dir, "correlation_heatmap.png")
    income_path = os.path.join(chart_dir, "income_analysis.png")
    
    if os.path.exists(matrix_path):
        pdf.image(matrix_path, x=10, w=90, h=60)
    if os.path.exists(corr_path):
        pdf.image(corr_path, x=105, y=pdf.get_y()-60, w=95, h=60)
        
    pdf.ln(5)
    if os.path.exists(income_path):
        pdf.image(income_path, x=10, w=190, h=70)
        
    pdf.ln(5)
    
    # Section: Recommendations
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(43, 63, 107)
    pdf.cell(0, 10, "RECOMMENDATIONS FOR DATA STEWARDSHIP", ln=1)
    pdf.ln(3)
    
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(50, 50, 50)
    recommendations = [
        "1. Standardize text entry at the collection phase: The presence of mixed casing and trailing spaces suggests input fields in the source system lack casing validation constraints.",
        "2. Implement Form validation: Extreme birth years (e.g. 1893) and negative values in financial inputs imply lack of boundaries in database input forms.",
        "3. Uniform Currency Formats: Convert currency fields at the ingestion layer rather than using string configurations to avoid parsing overhead.",
        "4. Enforce Database Unique Constraints: Ensure primary identifier uniqueness (e.g., ID constraints) to eliminate record duplication."
    ]
    for rec in recommendations:
        pdf.multi_cell(0, 6, rec)
        pdf.ln(2)
        
    pdf.output(output_pdf)
    logger.info(f"Successfully generated PDF quality report at: {output_pdf}")


def generate_excel_report(df_clean, cleaning_log_df, summary_stats, output_excel="reports/excel/cleaned_report.xlsx"):
    """
    Generates a beautifully formatted Excel report containing multiple sheets, custom coloring,
    auto column adjustment, frozen panes, and embedded charts.
    """
    os.makedirs(os.path.dirname(output_excel), exist_ok=True)
    
    # Initialize workbook
    workbook = xlsxwriter.Workbook(output_excel)
    
    # Custom colors / styles
    header_format = workbook.add_format({
        'bold': True,
        'font_color': 'white',
        'bg_color': '#2B3F6B', # Navy Blue
        'border': 1,
        'align': 'center',
        'valign': 'vcenter'
    })
    
    title_format = workbook.add_format({
        'bold': True,
        'font_size': 16,
        'font_color': '#2B3F6B',
        'align': 'left'
    })
    
    bold_format = workbook.add_format({'bold': True})
    
    percent_format = workbook.add_format({'num_format': '0.0%'})
    currency_format = workbook.add_format({'num_format': '$#,##0.00'})
    
    # Sheet 1: Summary Sheet
    summary_sheet = workbook.add_worksheet('Summary')
    summary_sheet.write('A1', 'Data Cleaning & Report Summary Dashboard', title_format)
    summary_sheet.write('A3', 'Dataset Metadata', bold_format)
    
    metadata = [
        ['Total Records', len(df_clean)],
        ['Total Columns', len(df_clean.columns)],
        ['Processed Date', datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
        ['Report Author', 'Data Cleaning Automation Engine']
    ]
    
    for r_idx, (k, v) in enumerate(metadata, start=3):
        summary_sheet.write(r_idx, 0, k, bold_format)
        summary_sheet.write(r_idx, 1, v)
        
    # Write a quick summary statistics block
    summary_sheet.write('A9', 'Numerical Columns Overview (Mean/Min/Max)', bold_format)
    num_cols = df_clean.select_dtypes(include=['number']).columns
    summary_sheet.write(10, 0, 'Column Name', header_format)
    summary_sheet.write(10, 1, 'Mean', header_format)
    summary_sheet.write(10, 2, 'Min', header_format)
    summary_sheet.write(10, 3, 'Max', header_format)
    
    for r_idx, col in enumerate(num_cols, start=11):
        summary_sheet.write(r_idx, 0, col)
        summary_sheet.write(r_idx, 1, df_clean[col].mean())
        summary_sheet.write(r_idx, 2, df_clean[col].min())
        summary_sheet.write(r_idx, 3, df_clean[col].max())

    # Add a Chart inside Summary
    chart = workbook.add_chart({'type': 'column'})
    # Let's chart the mean values for Mnt columns if they exist
    mnt_cols = [c for c in num_cols if 'mnt' in c.lower()]
    if mnt_cols:
        # We can construct a data table in the Summary tab for this chart
        summary_sheet.write('E3', 'Category Spending Means', bold_format)
        summary_sheet.write(3, 4, 'Category', header_format)
        summary_sheet.write(3, 5, 'Average Spend', header_format)
        for i, col in enumerate(mnt_cols):
            row_idx = 4 + i
            summary_sheet.write(row_idx, 4, col)
            summary_sheet.write(row_idx, 5, df_clean[col].mean())
            
        chart.add_series({
            'categories': f'=Summary!$E$5:$E${4 + len(mnt_cols)}',
            'values': f'=Summary!$F$5:$F${4 + len(mnt_cols)}',
            'name': 'Average Spend',
            'fill': {'color': '#008080'}
        })
        chart.set_title({'name': 'Category Spending Analysis'})
        chart.set_legend({'position': 'none'})
        summary_sheet.insert_chart('E10', chart)

    # Sheet 2: Cleaned Data
    data_sheet = workbook.add_worksheet('Cleaned Data')
    data_sheet.freeze_panes(1, 0) # Freeze top row
    
    # Write Headers
    for c_idx, col in enumerate(df_clean.columns):
        data_sheet.write(0, c_idx, col, header_format)
        
    # Write Rows
    for r_idx, row in enumerate(df_clean.values, start=1):
        for c_idx, val in enumerate(row):
            # Check data type to write formatting appropriately
            if isinstance(val, (int, float)):
                if 'income' in df_clean.columns[c_idx].lower():
                    data_sheet.write_number(r_idx, c_idx, val, currency_format)
                else:
                    data_sheet.write_number(r_idx, c_idx, val)
            elif isinstance(val, pd.Timestamp):
                data_sheet.write_datetime(r_idx, c_idx, val.to_pydatetime(), workbook.add_format({'num_format': 'yyyy-mm-dd'}))
            else:
                data_sheet.write(r_idx, c_idx, str(val))
                
    # Auto-adjust columns widths
    for c_idx, col in enumerate(df_clean.columns):
        max_len = max(
            df_clean[col].astype(str).str.len().max(),
            len(col)
        ) + 3
        data_sheet.set_column(c_idx, c_idx, min(max_len, 30))
        
    # Sheet 3: Cleaning Log
    log_sheet = workbook.add_worksheet('Cleaning Log')
    log_sheet.freeze_panes(1, 0)
    for c_idx, col in enumerate(cleaning_log_df.columns):
        log_sheet.write(0, c_idx, col, header_format)
        
    for r_idx, row in enumerate(cleaning_log_df.values, start=1):
        for c_idx, val in enumerate(row):
            log_sheet.write(r_idx, c_idx, str(val))
            
    # Auto column widths for Log Sheet
    for c_idx, col in enumerate(cleaning_log_df.columns):
        max_len = max(
            cleaning_log_df[col].astype(str).str.len().max(),
            len(col)
        ) + 3
        log_sheet.set_column(c_idx, c_idx, min(max_len, 60))
        
    workbook.close()
    logger.info(f"Successfully generated formatted Excel report at: {output_excel}")
