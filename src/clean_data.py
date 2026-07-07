import pandas as pd
import numpy as np
import datetime
from src.utils import get_logger

logger = get_logger()

class DataCleaner:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.log_history = []
        
    def _log_action(self, step: str, description: str, affected: int):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.log_history.append({
            "Timestamp": timestamp,
            "Step": step,
            "Description": description,
            "Records Affected": affected
        })
        logger.info(f"[{step}] {description} ({affected} rows affected)")

    def get_log_df(self) -> pd.DataFrame:
        if not self.log_history:
            return pd.DataFrame(columns=["Timestamp", "Step", "Description", "Records Affected"])
        return pd.DataFrame(self.log_history)

    def clean_duplicates(self, id_col=None):
        """
        Removes exact duplicates or duplicates in the unique identifier column.
        """
        initial_rows = len(self.df)
        
        # 1. Exact duplicates
        exact_dupes = self.df.duplicated().sum()
        if exact_dupes > 0:
            self.df = self.df.drop_duplicates()
            self._log_action("Duplicate Removal", f"Removed {exact_dupes} exact duplicate rows.", exact_dupes)
            
        # 2. Key column duplicates
        if id_col and id_col in self.df.columns:
            key_dupes = self.df.duplicated(subset=[id_col]).sum()
            if key_dupes > 0:
                self.df = self.df.drop_duplicates(subset=[id_col], keep='first')
                self._log_action("ID Duplicate Removal", f"Removed {key_dupes} duplicate rows based on column '{id_col}'.", key_dupes)
                
        return self

    def clean_text_columns(self):
        """
        Strips whitespace, standardizes casing, and removes extra spaces for text columns.
        """
        text_cols = self.df.select_dtypes(include=['object']).columns
        
        for col in text_cols:
            # We skip date columns or numeric columns represented as strings for special processing later
            if 'date' in col.lower() or 'dt_' in col.lower() or col.lower() in ['income', 'year_birth']:
                continue
                
            affected = 0
            # Strip and clean
            original = self.df[col].copy()
            
            # Convert to string, strip whitespace, standardize casing
            self.df[col] = self.df[col].astype(str).str.strip()
            # Replace 'nan' string (produced by astype(str)) back to actual NaN
            self.df[col] = self.df[col].replace({'nan': np.nan, 'None': np.nan})
            
            # Casing standardization (Title Case)
            def clean_case(val):
                if pd.isna(val):
                    return val
                return str(val).title().strip()
                
            self.df[col] = self.df[col].apply(clean_case)
            
            # Calculate affected rows
            affected = (original != self.df[col]).sum()
            if affected > 0:
                self._log_action("Text Standardization", f"Standardized casing and stripped whitespace in '{col}' column.", affected)
                
        return self

    def parse_numeric_columns(self):
        """
        Finds columns that should be numeric (e.g., currency, numbers formatted with strings) and parses them.
        """
        for col in self.df.columns:
            # If column is object/string but contains currency symbols like $ or commas
            if self.df[col].dtype in ['object', 'string'] or isinstance(self.df[col].dtype, pd.StringDtype):
                sample_vals = self.df[col].dropna().astype(str)
                has_symbols = False
                for val in sample_vals:
                    if any(sym in val for sym in ['$', '\u20AC', '\u00A3', ',']):
                        has_symbols = True
                        break
                if has_symbols:
                    original = self.df[col].copy()
                    
                    # Remove currency signs, commas, and strip whitespace
                    def clean_currency_val(val):
                        if pd.isna(val):
                            return val
                        s = str(val)
                        for sym in ['$', '\u20AC', '\u00A3', ',']:
                            s = s.replace(sym, '')
                        return s.strip()
                        
                    cleaned_series = self.df[col].apply(clean_currency_val)
                    cleaned_series = pd.to_numeric(cleaned_series, errors='coerce')
                    
                    self.df[col] = cleaned_series
                    affected = (original != self.df[col]).sum()
                    self._log_action("Numeric Coercion", f"Parsed and cleaned currency/numeric formatting in '{col}'.", affected)
                    
            # Let's also coerce year_birth if it contains string text or is not numeric
            if col == 'Year_Birth' and not pd.api.types.is_numeric_dtype(self.df[col]):
                original = self.df[col].copy()
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
                affected = (original != self.df[col]).sum()
                self._log_action("Numeric Coercion", f"Coerced '{col}' to numeric (removed invalid text representations).", affected)

            # Let's also check Kidhome or similar columns
            if col in ['Kidhome', 'Teenhome'] and not pd.api.types.is_numeric_dtype(self.df[col]):
                original = self.df[col].copy()
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
                affected = (original != self.df[col]).sum()
                self._log_action("Numeric Coercion", f"Coerced '{col}' to numeric.", affected)
                
        return self

    def parse_date_columns(self):
        """
        Parses dates dynamically.
        """
        date_cols = [c for c in self.df.columns if 'date' in c.lower() or 'dt_' in c.lower() or 'time' in c.lower()]
        for col in date_cols:
            original = self.df[col].copy()
            
            # Use pandas to_datetime with errors='coerce' to clean inconsistent dates
            self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
            
            affected = (original != self.df[col]).sum()
            self._log_action("Date Standardization", f"Standardized date formatting in '{col}' using ISO standard.", affected)
            
        return self

    def impute_missing_values(self):
        """
        Imputes missing values:
        - Numerical: Median
        - Categorical: Mode or 'Unknown'
        - Dates: Forward fill or drop if critical (we'll forward fill for this demo)
        """
        # We handle numerical columns
        num_cols = self.df.select_dtypes(include=['number']).columns
        for col in num_cols:
            nulls_count = self.df[col].isnull().sum()
            if nulls_count > 0:
                median_val = self.df[col].median()
                if pd.isna(median_val):
                    median_val = 0
                self.df[col] = self.df[col].fillna(median_val)
                self._log_action("Missing Value Imputation", f"Imputed {nulls_count} missing values in numerical '{col}' with Median ({median_val}).", nulls_count)
                
        # We handle datetime columns
        date_cols = self.df.select_dtypes(include=['datetime']).columns
        for col in date_cols:
            nulls_count = self.df[col].isnull().sum()
            if nulls_count > 0:
                # Fill with forward fill, then backward fill, then current date if all are null
                self.df[col] = self.df[col].ffill().bfill()
                nulls_count_after = self.df[col].isnull().sum()
                if nulls_count_after > 0:
                    self.df[col] = self.df[col].fillna(pd.Timestamp.now())
                self._log_action("Missing Value Imputation", f"Imputed {nulls_count} missing values in date/time '{col}' using forward/backward fill.", nulls_count)
                
        # We handle categorical / object columns
        cat_cols = self.df.select_dtypes(include=['object']).columns
        for col in cat_cols:
            nulls_count = self.df[col].isnull().sum()
            if nulls_count > 0:
                # Use mode or "Unknown"
                mode_series = self.df[col].mode()
                mode_val = mode_series.iloc[0] if not mode_series.empty else "Unknown"
                self.df[col] = self.df[col].fillna(mode_val)
                self._log_action("Missing Value Imputation", f"Imputed {nulls_count} missing values in categorical '{col}' with Mode ('{mode_val}').", nulls_count)
                
        return self

    def handle_outliers_and_ranges(self):
        """
        Cleans outliers using the IQR method (capping values) and checks data range validity.
        For negative values in fields like Income, Recency, etc., we set them to zero or absolute values.
        """
        # 1. Non-negative validation for specific columns
        non_negative_keywords = ['income', 'recency', 'mnt', 'sales', 'revenue', 'price', 'quantity', 'year_birth']
        for col in self.df.select_dtypes(include=['number']).columns:
            if any(kw in col.lower() for kw in non_negative_keywords):
                negatives = (self.df[col] < 0).sum()
                if negatives > 0:
                    # Convert to absolute value
                    self.df[col] = self.df[col].abs()
                    self._log_action("Range Correction", f"Converted {negatives} negative values to absolute values in '{col}'.", negatives)
                    
        # 2. Outlier capping using IQR (excluding ID, Year_Birth, or binary flags)
        cols_to_check = [
            c for c in self.df.select_dtypes(include=['number']).columns 
            if c.lower() not in ['id', 'complain', 'response'] and len(self.df[c].unique()) > 10
        ]
        
        # Special range handling: Year_Birth should be within a reasonable limit (e.g. > 1900 and < current year)
        if 'Year_Birth' in self.df.columns:
            curr_year = datetime.datetime.now().year
            invalid_years = ((self.df['Year_Birth'] < 1900) | (self.df['Year_Birth'] > curr_year)).sum()
            if invalid_years > 0:
                median_year = self.df['Year_Birth'].median()
                # Set invalid birth years to median
                self.df.loc[(self.df['Year_Birth'] < 1900) | (self.df['Year_Birth'] > curr_year), 'Year_Birth'] = median_year
                self._log_action("Range Correction", f"Replaced {invalid_years} invalid/unrealistic birth years with median Year_Birth ({median_year}).", invalid_years)
                
        for col in cols_to_check:
            # Skip Year_Birth as we handled it specifically above
            if col == 'Year_Birth':
                continue
                
            q1 = self.df[col].quantile(0.25)
            q3 = self.df[col].quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            
            # Let's count outliers
            outliers_lower = (self.df[col] < lower_bound).sum()
            outliers_upper = (self.df[col] > upper_bound).sum()
            total_outliers = outliers_lower + outliers_upper
            
            if total_outliers > 0:
                # Cap outliers
                self.df[col] = np.clip(self.df[col], lower_bound, upper_bound)
                self._log_action("Outlier Capping", f"Capped {total_outliers} outliers in '{col}' to IQR boundaries [{lower_bound:.2f}, {upper_bound:.2f}].", total_outliers)
                
        return self

    def execute_all(self, id_col=None):
        """
        Runs the complete automated cleaning pipeline.
        """
        self.clean_duplicates(id_col)
        self.parse_numeric_columns()
        self.parse_date_columns()
        self.clean_text_columns()
        self.impute_missing_values()
        self.handle_outliers_and_ranges()
        return self.df, self.get_log_df()
