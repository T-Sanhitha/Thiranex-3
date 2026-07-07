import sys
import os
import streamlit as st
import pandas as pd
import numpy as np

# Adjust python path so src module is importable
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils import setup_logging
from src.load_data import get_dataset_info
from src.clean_data import DataCleaner
from src.validation import validate_data, generate_validation_report_markdown
from src.visualization import (
    generate_static_charts,
    get_missing_value_matrix_plotly,
    get_correlation_heatmap_plotly,
    get_distribution_plot_plotly,
    get_bar_chart_plotly,
    get_pie_chart_plotly,
    get_scatter_plot_plotly,
    get_trend_chart_plotly
)
from src.export import export_cleaned_dataset, export_summary_statistics
from src.report_generator import generate_pdf_report, generate_excel_report

# Initialize logging
logger = setup_logging()

# Page configuration
st.set_page_config(
    page_title="Data Cleaning & Reporting Automation Engine",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium Styling
st.markdown("""
<style>
    .main-title {
        font-size: 2.5rem;
        color: #2B3F6B;
        font-weight: 800;
        margin-bottom: 1rem;
        border-bottom: 3px solid #008080;
        padding-bottom: 0.5rem;
    }
    .sub-title {
        font-size: 1.5rem;
        color: #008080;
        font-weight: 600;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    .card {
        background-color: #F0F4F8;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #2B3F6B;
        margin-bottom: 1rem;
    }
    .stButton>button {
        background-color: #2B3F6B;
        color: white;
        border-radius: 5px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #008080;
        color: white;
        border: 1px solid #008080;
    }
</style>
""", unsafe_allowed_html=True)

# Initialize Session States
if 'raw_df' not in st.session_state:
    st.session_state.raw_df = None
if 'cleaned_df' not in st.session_state:
    st.session_state.cleaned_df = None
if 'cleaning_log' not in st.session_state:
    st.session_state.cleaning_log = None
if 'filename' not in st.session_state:
    st.session_state.filename = None

# Sidebar Navigation
st.sidebar.image("https://img.icons8.com/clouds/100/database.png", width=80)
st.sidebar.title("Navigation")
menu = st.sidebar.radio(
    "Select Screen:",
    ["🏠 Home & Upload", "📋 Dataset Overview", "🧹 Cleaning Engine", "📊 Visual EDA", "📥 Export & Reports"]
)

# Generate a default dataset if none is uploaded and user requests it
def load_default_data():
    default_path = "data/raw/customer_data_messy.csv"
    if not os.path.exists(default_path):
        from src.generate_messy_data import generate_messy_dataset
        generate_messy_dataset(default_path)
    df = pd.read_csv(default_path)
    st.session_state.raw_df = df
    st.session_state.filename = "customer_data_messy.csv"
    st.session_state.cleaned_df = None
    st.session_state.cleaning_log = None

# ----------------- HOME SCREEN -----------------
if menu == "🏠 Home & Upload":
    st.markdown('<div class="main-title">Data Cleaning & Reporting Automation</div>', unsafe_allowed_html=True)
    st.write(
        "Welcome to the **Data Cleaning & Reporting Automation Engine**. This enterprise-grade dashboard "
        "automatically identifies data quality concerns, standardizes values, caps outliers, "
        "and exports beautiful formatted reports."
    )
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="card">', unsafe_allowed_html=True)
        st.subheader("📁 Upload Your Dataset")
        uploaded_file = st.file_uploader("Upload CSV or Excel file:", type=["csv", "xlsx"])
        
        if uploaded_file is not None:
            try:
                if uploaded_file.name.endswith(".csv"):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)
                st.session_state.raw_df = df
                st.session_state.filename = uploaded_file.name
                st.session_state.cleaned_df = None
                st.session_state.cleaning_log = None
                st.success(f"Successfully loaded {uploaded_file.name}!")
            except Exception as e:
                st.error(f"Error loading file: {e}")
        st.markdown('</div>', unsafe_allowed_html=True)
        
    with col2:
        st.markdown('<div class="card">', unsafe_allowed_html=True)
        st.subheader("💡 Try a Sample Messy Dataset")
        st.write("Don't have a dataset? Use our generated messy Customer Personality Analysis dataset to test the features.")
        if st.button("Load Sample Messy Dataset"):
            load_default_data()
            st.success("Loaded sample dataset!")
        st.markdown('</div>', unsafe_allowed_html=True)

    # Workflow visual
    st.subheader("🔄 Automated Processing Workflow")
    st.markdown("""
    1. **Data Ingestion**: Auto-loads CSV/Excel, detects shape and structures.
    2. **Profiling**: Generates diagnostics (missingness, duplicates, outliers).
    3. **Automated Cleaning**: Resolves nulls, removes duplicates, coerces types, strips text, and caps outliers.
    4. **Interactive Dashboard & EDA**: Generates correlation matrices, trend lines, and value distributions.
    5. **Report Generation**: Exports professionally styled Excel workbooks and detailed PDF reports.
    """)

# ----------------- OVERVIEW SCREEN -----------------
elif menu == "📋 Dataset Overview":
    st.markdown('<div class="main-title">Dataset Overview & Profiling</div>', unsafe_allowed_html=True)
    
    if st.session_state.raw_df is None:
        st.warning("Please upload a dataset or load the sample data from the Home screen first.")
    else:
        df = st.session_state.raw_df
        info = get_dataset_info(df)
        
        # Display KPIs
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        kpi1.metric("Rows", info['rows'])
        kpi2.metric("Columns", info['columns'])
        kpi3.metric("Duplicate Rows", info['duplicate_rows'])
        kpi4.metric("Missing Value Cells", info['total_missing'])
        
        # Preview raw data
        st.subheader("🔍 Raw Dataset Preview (Top 10 Rows)")
        st.dataframe(df.head(10), use_container_width=True)
        
        # Schema Summary
        col_type_df = pd.DataFrame({
            "Data Type": list(info['dtypes'].values()),
            "Missing Values": [info['missing_values'][col] for col in info['dtypes'].keys()]
        }, index=list(info['dtypes'].keys()))
        
        col1, col2 = st.columns([1, 1])
        with col1:
            st.subheader("📋 Structural Attributes & Schema")
            st.dataframe(col_type_df, use_container_width=True)
            
        with col2:
            st.subheader("📈 Numerical Statistics Summary")
            st.dataframe(pd.DataFrame(info['numeric_summary']), use_container_width=True)

# ----------------- CLEANING ENGINE -----------------
elif menu == "🧹 Cleaning Engine":
    st.markdown('<div class="main-title">Automated Cleaning Engine</div>', unsafe_allowed_html=True)
    
    if st.session_state.raw_df is None:
        st.warning("Please upload a dataset or load the sample data from the Home screen first.")
    else:
        st.write("Configure and trigger the automated cleaning workflow below:")
        
        id_column = st.selectbox(
            "Select unique identifier / Primary Key column (optional):", 
            [None] + list(st.session_state.raw_df.columns)
        )
        
        if st.button("🚀 Execute Automated Data Cleaning"):
            progress_bar = st.progress(10)
            
            # Progress bar simulation
            import time
            time.sleep(0.1)
            progress_bar.progress(30)
            
            # Run cleaning pipeline
            cleaner = DataCleaner(st.session_state.raw_df)
            cleaned_df, log_df = cleaner.execute_all(id_col=id_column)
            
            time.sleep(0.1)
            progress_bar.progress(70)
            
            # Store results
            st.session_state.cleaned_df = cleaned_df
            st.session_state.cleaning_log = log_df
            
            time.sleep(0.1)
            progress_bar.progress(100)
            st.success("Data cleaning completed successfully!")
            
        if st.session_state.cleaned_df is not None:
            # Stats comparison
            raw_len = len(st.session_state.raw_df)
            clean_len = len(st.session_state.cleaned_df)
            
            st.markdown('<div class="sub-title">Cleaning Results Summary</div>', unsafe_allowed_html=True)
            col1, col2, col3 = st.columns(3)
            col1.metric("Original Rows", raw_len)
            col2.metric("Cleaned Rows", clean_len)
            col3.metric("Rows Removed", raw_len - clean_len)
            
            st.subheader("📜 Cleaning Logs & Adjustments")
            st.dataframe(st.session_state.cleaning_log, use_container_width=True)
            
            st.subheader("✨ Cleaned Dataset Preview")
            st.dataframe(st.session_state.cleaned_df.head(10), use_container_width=True)

# ----------------- VISUAL EDA SCREEN -----------------
elif menu == "📊 Visual EDA":
    st.markdown('<div class="main-title">Interactive Visual EDA (Plotly)</div>', unsafe_allowed_html=True)
    
    if st.session_state.raw_df is None:
        st.warning("Please upload a dataset or load the sample data from the Home screen first.")
    else:
        # Choose between Raw and Cleaned Data for Visualization
        data_choice = st.radio("Select data version to visualize:", ["Cleaned Data", "Raw Data"])
        
        df_to_viz = st.session_state.cleaned_df if data_choice == "Cleaned Data" else st.session_state.raw_df
        
        if df_to_viz is None:
            st.warning("Cleaned dataset not generated yet. Showing Raw dataset instead.")
            df_to_viz = st.session_state.raw_df
            
        # Tabs for different visualization types
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📁 Missing Data Matrix", 
            "📈 Distribution Analysis", 
            "📊 Categorical Frequencies", 
            "🔗 Correlation Heatmap", 
            "🔀 Scatter & Trends"
        ])
        
        with tab1:
            st.subheader("Missing Value Grid Matrix")
            st.plotly_chart(get_missing_value_matrix_plotly(df_to_viz), use_container_width=True)
            st.info("Explanation: The heatmap above maps the missingness matrix. Red boxes represent empty/null elements, and blue blocks represent present data.")
            
        with tab2:
            num_cols = df_to_viz.select_dtypes(include=['number']).columns
            if len(num_cols) > 0:
                selected_col = st.selectbox("Select numeric column to visualize:", num_cols, key="dist_col")
                st.plotly_chart(get_distribution_plot_plotly(df_to_viz, selected_col), use_container_width=True)
                st.info(f"Explanation: This panel displays the distribution histogram alongside a box plot for {selected_col}. The box plot is useful for locating outliers beyond the IQR fences.")
            else:
                st.write("No numeric columns found.")
                
        with tab3:
            cat_cols = df_to_viz.select_dtypes(include=['object']).columns
            if len(cat_cols) > 0:
                selected_cat_col = st.selectbox("Select categorical column:", cat_cols, key="cat_col")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.plotly_chart(get_bar_chart_plotly(df_to_viz, selected_cat_col), use_container_width=True)
                with col2:
                    st.plotly_chart(get_pie_chart_plotly(df_to_viz, selected_cat_col), use_container_width=True)
                st.info(f"Explanation: Standard bar and pie chart metrics showing distributions of the categorical variable: {selected_cat_col}.")
            else:
                st.write("No categorical columns found.")
                
        with tab4:
            st.subheader("Correlation Heatmap Matrix")
            corr_fig = get_correlation_heatmap_plotly(df_to_viz)
            if corr_fig:
                st.plotly_chart(corr_fig, use_container_width=True)
                st.info("Explanation: High absolute numbers indicate strong positive/negative relationships. Red shades suggest positive correlations, while blue shades denote negative relations.")
            else:
                st.write("Not enough numerical columns to compute correlations.")
                
        with tab5:
            num_cols = df_to_viz.select_dtypes(include=['number']).columns
            if len(num_cols) >= 2:
                x_col = st.selectbox("Select X axis:", num_cols, index=0)
                y_col = st.selectbox("Select Y axis:", num_cols, index=min(1, len(num_cols)-1))
                
                st.plotly_chart(get_scatter_plot_plotly(df_to_viz, x_col, y_col), use_container_width=True)
                st.info(f"Explanation: Scatter plot mapping relationship between {x_col} and {y_col}. A linear trendline has been computed.")
                
                # Check for dates for registrations
                date_cols = [c for c in df_to_viz.columns if 'date' in c.lower() or 'dt_' in c.lower()]
                if date_cols:
                    st.subheader("Time Series Registration Trend")
                    st.plotly_chart(get_trend_chart_plotly(df_to_viz, date_cols[0]), use_container_width=True)
            else:
                st.write("Not enough numerical columns to generate scatter plots.")

# ----------------- EXPORTS & REPORTS SCREEN -----------------
elif menu == "📥 Export & Reports":
    st.markdown('<div class="main-title">Export Cleaned Data & Automated Reports</div>', unsafe_allowed_html=True)
    
    if st.session_state.cleaned_df is None:
        st.warning("Please run the cleaning pipeline in the '🧹 Cleaning Engine' screen before exporting.")
    else:
        st.write("Download cleaned datasets and professional reports:")
        
        # Trigger directory and static chart updates
        generate_static_charts(st.session_state.raw_df, st.session_state.cleaned_df)
        
        # Export files
        csv_path, xlsx_path = export_cleaned_dataset(st.session_state.cleaned_df)
        summary_stats_path = export_summary_statistics(st.session_state.cleaned_df)
        
        # Compute validation report
        val_report = validate_data(st.session_state.cleaned_df)
        
        # Generate reports
        pdf_path = "reports/pdf/quality_report.pdf"
        generate_pdf_report(
            st.session_state.raw_df, 
            st.session_state.cleaned_df, 
            st.session_state.cleaning_log, 
            val_report, 
            output_pdf=pdf_path
        )
        
        excel_report_path = "reports/excel/cleaned_report.xlsx"
        generate_excel_report(
            st.session_state.cleaned_df, 
            st.session_state.cleaning_log, 
            st.session_state.cleaned_df.describe(), 
            output_excel=excel_report_path
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="card">', unsafe_allowed_html=True)
            st.subheader("📄 Automated PDF Quality Report")
            st.write("Contains executive summaries, data quality metrics, outliers, and embedded charts.")
            
            with open(pdf_path, "rb") as f:
                st.download_button(
                    label="📥 Download PDF Quality Report",
                    data=f,
                    file_name="Data_Quality_Report.pdf",
                    mime="application/pdf"
                )
            st.markdown('</div>', unsafe_allowed_html=True)
            
            st.markdown('<div class="card">', unsafe_allowed_html=True)
            st.subheader("📊 Formatted Excel Report")
            st.write("Contains multiple sheets (Cleaned Data, Summary, Cleaning Logs), frozen panes, headers styling, and metrics.")
            
            with open(excel_report_path, "rb") as f:
                st.download_button(
                    label="📥 Download Formatted Excel Report",
                    data=f,
                    file_name="Cleaned_Dataset_Report.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            st.markdown('</div>', unsafe_allowed_html=True)
            
        with col2:
            st.markdown('<div class="card">', unsafe_allowed_html=True)
            st.subheader("💾 Cleaned Dataset (CSV)")
            st.write("Download raw cleaned CSV file for your production databases or dashboards.")
            
            with open(csv_path, "rb") as f:
                st.download_button(
                    label="📥 Download Cleaned CSV",
                    data=f,
                    file_name="cleaned_dataset.csv",
                    mime="text/csv"
                )
            st.markdown('</div>', unsafe_allowed_html=True)
            
            st.markdown('<div class="card">', unsafe_allowed_html=True)
            st.subheader("📈 Summary Statistics Workbook")
            st.write("Download basic descriptive statistics Excel spreadsheet containing sheet-wise summaries.")
            
            with open(summary_stats_path, "rb") as f:
                st.download_button(
                    label="📥 Download Summary Statistics Excel",
                    data=f,
                    file_name="summary_statistics.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            st.markdown('</div>', unsafe_allowed_html=True)
            
        # Display validation checks markdown summary in dashboard
        st.subheader("📋 Automated Validation Report Overview")
        st.markdown(generate_validation_report_markdown(val_report))
