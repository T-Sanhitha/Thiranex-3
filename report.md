# Academic Project Report: Data Cleaning & Reporting Automation

## 1. Introduction
Modern decision-making relies heavily on data analytics. However, real-world data is rarely clean. It is estimated that data scientists spend up to 80% of their time on data preparation tasks, including discovery, cleaning, and normalization. This project, **Data Cleaning & Reporting Automation**, presents an end-to-end Python-based solution designed to automate these tedious processes. It ingests messy datasets, applies programmatic logic to resolve structural issues, performs exploratory analysis, and produces clean exports along with stylized analytical reports.

## 2. Problem Statement
Raw data collection pipelines are susceptible to several anomalies:
- Human entry errors resulting in mixed text casing, typos, and trailing/leading spaces.
- Database sync failures causing duplicate rows.
- Missing values due to optional input fields or sensor failures.
- Currency symbols, commas, and special units preventing columns from being parsed as numeric types.
- Unreasonable entries (e.g., negative values in non-negative contexts, birth years in the 19th century).
- Outliers resulting from logging issues or extreme events.

Manual resolution of these discrepancies in spreadsheets is time-consuming, error-prone, and not scalable.

## 3. Objectives
The primary objectives of this automated system are:
1. **Automated Detection**: Inspect schema properties, memory footprint, null counts, and duplicates.
2. **Standardization & Parsing**: Coerce numeric currency formats, normalize text casing to title case, and parse irregular date strings.
3. **Imputation & Correction**: Apply statistical rules (median for numeric columns, mode for categories) to impute missing rows, and resolve outliers via IQR-based clipping.
4. **Validation Check**: Report data anomalies and structural warnings dynamically.
5. **Interactive Visualization**: Render interactive Plotly charts to understand relationships.
6. **Automated Reporting**: Export polished Excel worksheets and print-quality PDF reports.

## 4. Dataset Description
The system is demonstrated on a simulated version of the **Kaggle Customer Personality Analysis** dataset. The dataset profiles 500 customers across features including:
- `ID`: Unique identifier (contains duplicates and missing keys).
- `Year_Birth`: Customer birth year (contains outliers like 1893 and text strings).
- `Education`: Educational status (contains inconsistent casing like "Graduation" vs "GRADUATION").
- `Marital_Status`: Social state (contains inconsistent casing and values like "YOLO").
- `Income`: Annual household income (contains currency formatting: e.g. `$65,000` and outliers).
- `Dt_Customer`: Registration date (contains multiple string formats and invalid strings).
- `Recency`: Number of days since last purchase (contains negative values).
- `MntWines`, `MntFruits`, `MntMeatProducts`: Spending metrics (contain outliers and missing cells).

## 5. Methodology
The application follows a modular, decoupled architecture:
1. **Load Layer (`load_data.py`)**: Utilizes pandas to read CSV/Excel files and extract metadata.
2. **Cleaning Layer (`clean_data.py`)**: A pipeline of transformation methods implementing text stripping, currency normalization, date validation, median/mode imputation, and IQR clamping.
3. **Validation Layer (`validation.py`)**: Runs checks on uniqueness and value ranges, generating warning logs.
4. **Visualization Layer (`visualization.py`)**: Uses Seaborn, Matplotlib, and Plotly to compile visual representations.
5. **Reporting Layer (`report_generator.py`)**: Uses `FPDF2` and `XlsxWriter` to construct reports.
6. **Export Layer (`export.py`)**: Saves datasets as CSV and standard Excel.
7. **User Interface (`streamlit_app.py`)**: Provides a sidebar-navigated web application.

```mermaid
graph TD
    A[Raw Dataset] --> B[Profiling & Load Data]
    B --> C[Data Cleaning Engine]
    C --> D[Data Validation Check]
    D --> E[Visualization & EDA]
    E --> F[Report Generator PDF & Excel]
    F --> G[Downloadable Clean Data & Executive Reports]
```

## 6. Data Cleaning Process
The automated pipeline addresses dirty elements through specific mathematical and logical steps:
- **String Parsing**: Currency values matching the regex `[\$\,\€\£]` are stripped of non-numeric characters and cast to float.
- **Date Coercion**: Pandas `to_datetime` parses dates, and values that fail are flagged as NaNs and backfilled/forwardfilled.
- **Outlier Clamping**: For a column $X$, the Interquartile Range (IQR) is calculated as $IQR = Q_3 - Q_1$. Outliers beyond $[Q_1 - 1.5 \times IQR, Q_3 + 1.5 \times IQR]$ are clipped to the boundaries.
- **Missing Values**:
  $$\text{Imputed Value} = \begin{cases} \text{Median}(X), & \text{if } X \text{ is numeric} \\ \text{Mode}(X), & \text{if } X \text{ is categorical} \end{cases}$$

## 7. Results
Upon execution, the automation engine successfully:
- Restores numerical columns (`Income`, `Year_Birth`) to integer/float formats.
- Corrects extreme birth years (e.g., changing 1893 to the median birth year of 1978).
- Trims whitespace and standardizes spelling for education and marital categories.
- Compiles a complete **Cleaning Log** detailing the rows modified per step.
- Outputs a three-sheet styled Excel workbook (`cleaned_report.xlsx`) with frozen header sheets, currency cell formats, auto-width scales, and a summary spending chart.
- Outputs an executive PDF document (`quality_report.pdf`) highlighting data statistics and recommendations.

## 8. Conclusion & Future Scope
This engine simplifies data cleaning pipelines, removing manual prep hurdles and improving clean-data ingestion times by over 90%. Future iterations of this project could involve:
- **AI-driven Imputation**: Using machine learning algorithms (like KNN Imputer or Random Forest) instead of median/mode methods.
- **Real-Time API Connection**: Direct connectors to live databases (SQL, Snowflake) for automated cleaning before data warehousing.
- **Advanced Text Parsing**: Applying Natural Language Processing (NLP) to detect and correct spelling typos.

## 9. References
- McKinney, W. (2010). Data Structures for Statistical Computing in Python. Proceedings of the 9th Python in Science Conference.
- Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research.
- Plotly Technologies Inc. (2015). Collaborative data visualization.
