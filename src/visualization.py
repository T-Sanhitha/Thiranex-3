import os
import matplotlib
matplotlib.use('Agg') # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import missingno as msno
from src.utils import get_logger

logger = get_logger()

# Set beautiful seaborn theme
sns.set_theme(style="whitegrid")
plt.rcParams['figure.max_open_warning'] = 50

def generate_static_charts(df_raw: pd.DataFrame, df_clean: pd.DataFrame, output_dir="reports/charts"):
    """
    Generates and saves static charts (as PNGs) to be embedded in PDF/Excel reports.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Missing Value Heatmap (Raw Data)
    try:
        plt.figure(figsize=(10, 6))
        msno.matrix(df_raw, sparkline=False, color=(0.2, 0.4, 0.6))
        plt.title("Missing Value Matrix (Raw Data)", fontsize=16, pad=20)
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, "missing_value_matrix.png"), dpi=150)
        plt.close()
    except Exception as e:
        logger.error(f"Error generating missing value matrix plot: {e}")

    # 2. Correlation Heatmap
    try:
        plt.figure(figsize=(10, 8))
        numeric_cols = df_clean.select_dtypes(include=['number']).columns
        # Drop ID / key cols from correlation
        cols_to_corr = [c for c in numeric_cols if c.lower() not in ['id']]
        corr = df_clean[cols_to_corr].corr()
        sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", linewidths=0.5)
        plt.title("Correlation Heatmap (Cleaned Data)", fontsize=16)
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, "correlation_heatmap.png"), dpi=150)
        plt.close()
    except Exception as e:
        logger.error(f"Error generating correlation heatmap plot: {e}")

    # 3. Income Distribution & Boxplot (Comparison)
    if 'Income' in df_clean.columns and 'Income' in df_raw.columns:
        try:
            fig, axes = plt.subplots(1, 2, figsize=(14, 5))
            # Raw vs Cleaned Income Boxplot
            def clean_currency_raw(val):
                if pd.isna(val):
                    return val
                s = str(val)
                for sym in ['$', '\u20AC', '\u00A3', ',']:
                    s = s.replace(sym, '')
                return s.strip()
            raw_income = pd.to_numeric(df_raw['Income'].apply(clean_currency_raw), errors='coerce')
            raw_income_clean = raw_income.dropna()
            
            sns.boxplot(data=[raw_income_clean, df_clean['Income']], ax=axes[0], palette="Set2")
            axes[0].set_xticklabels(['Raw (Messy/Outliers)', 'Cleaned & Capped'])
            axes[0].set_title("Income Outlier Capping Comparison")
            
            # Cleaned Income Distribution
            sns.histplot(df_clean['Income'], kde=True, ax=axes[1], color="teal")
            axes[1].set_title("Cleaned Income Distribution")
            
            plt.tight_layout()
            plt.savefig(os.path.join(output_dir, "income_analysis.png"), dpi=150)
            plt.close()
        except Exception as e:
            logger.error(f"Error generating income analysis plot: {e}")

    # 4. Education Counts Bar Chart
    if 'Education' in df_clean.columns:
        try:
            plt.figure(figsize=(8, 5))
            sns.countplot(x='Education', data=df_clean, palette="viridis", order=df_clean['Education'].value_counts().index)
            plt.title("Distribution of Education Levels", fontsize=14)
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(os.path.join(output_dir, "education_distribution.png"), dpi=150)
            plt.close()
        except Exception as e:
            logger.error(f"Error generating education distribution plot: {e}")

    # 5. Marital Status Pie Chart
    if 'Marital_Status' in df_clean.columns:
        try:
            plt.figure(figsize=(6, 6))
            counts = df_clean['Marital_Status'].value_counts()
            plt.pie(counts, labels=counts.index, autopct='%1.1f%%', colors=sns.color_palette("pastel"))
            plt.title("Marital Status Distribution", fontsize=14)
            plt.tight_layout()
            plt.savefig(os.path.join(output_dir, "marital_status_pie.png"), dpi=150)
            plt.close()
        except Exception as e:
            logger.error(f"Error generating marital status pie chart: {e}")

    # 6. Trend Analysis (Customer Registrations over Time)
    date_cols = [c for c in df_clean.columns if 'date' in c.lower() or 'dt_' in c.lower()]
    if date_cols and len(df_clean) > 0:
        try:
            plt.figure(figsize=(10, 5))
            date_col = date_cols[0]
            df_trend = df_clean.copy()
            df_trend['YearMonth'] = df_trend[date_col].dt.to_period('M')
            trend_counts = df_trend.groupby('YearMonth').size().reset_index(name='Registrations')
            trend_counts['YearMonth'] = trend_counts['YearMonth'].astype(str)
            
            sns.lineplot(x='YearMonth', y='Registrations', data=trend_counts, marker='o', color='purple', linewidth=2)
            plt.title("Customer Registration Trend Over Time", fontsize=14)
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(os.path.join(output_dir, "trend_analysis.png"), dpi=150)
            plt.close()
        except Exception as e:
            logger.error(f"Error generating trend analysis plot: {e}")

    logger.info("All static charts generated successfully.")

# Plotly Interactive Chart Generators for Dashboard

def get_missing_value_matrix_plotly(df: pd.DataFrame):
    """
    Returns a Plotly heat map representing the missing value matrix.
    """
    # 1 is present, 0 is missing
    null_matrix = df.notnull().astype(int)
    fig = px.imshow(
        null_matrix, 
        color_continuous_scale=[[0, 'rgba(230, 25, 75, 0.8)'], [1, 'rgba(43, 63, 107, 0.8)']],
        labels=dict(x="Columns", y="Rows", color="Data Present?"),
        title="Missing Data Matrix Heatmap"
    )
    fig.update_coloraxes(showscale=False)
    fig.update_layout(height=450, margin=dict(t=50, b=30, l=30, r=30))
    return fig

def get_correlation_heatmap_plotly(df: pd.DataFrame):
    numeric_cols = df.select_dtypes(include=['number']).columns
    cols_to_corr = [c for c in numeric_cols if c.lower() not in ['id']]
    if not cols_to_corr:
        return None
    corr = df[cols_to_corr].corr()
    fig = px.imshow(
        corr, 
        text_auto=".2f", 
        color_continuous_scale="RdBu_r", 
        zmin=-1, zmax=1,
        title="Correlation Heatmap"
    )
    fig.update_layout(height=500, margin=dict(t=50, b=30, l=30, r=30))
    return fig

def get_distribution_plot_plotly(df: pd.DataFrame, col: str):
    fig = px.histogram(
        df, 
        x=col, 
        kde=True, 
        marginal="box",
        title=f"Distribution & Outlier Box Plot: {col}",
        color_discrete_sequence=['#008080']
    )
    fig.update_layout(height=450, margin=dict(t=50, b=30, l=30, r=30))
    return fig

def get_bar_chart_plotly(df: pd.DataFrame, col: str):
    counts = df[col].value_counts().reset_index()
    counts.columns = [col, 'Count']
    fig = px.bar(
        counts, 
        x=col, 
        y='Count', 
        color='Count', 
        color_continuous_scale="viridis",
        title=f"Value Counts of {col}"
    )
    fig.update_layout(height=450, margin=dict(t=50, b=30, l=30, r=30))
    return fig

def get_pie_chart_plotly(df: pd.DataFrame, col: str):
    counts = df[col].value_counts().reset_index()
    counts.columns = [col, 'Count']
    fig = px.pie(
        counts, 
        names=col, 
        values='Count', 
        color_discrete_sequence=px.colors.qualitative.Pastel,
        title=f"Percentage Distribution: {col}"
    )
    fig.update_layout(height=450, margin=dict(t=50, b=30, l=30, r=30))
    return fig

def get_scatter_plot_plotly(df: pd.DataFrame, x_col: str, y_col: str, color_col: str = None):
    fig = px.scatter(
        df, 
        x=x_col, 
        y=y_col, 
        color=color_col,
        trendline="ols",
        title=f"Scatter Plot: {x_col} vs {y_col}",
        color_continuous_scale="Viridis"
    )
    fig.update_layout(height=500, margin=dict(t=50, b=30, l=30, r=30))
    return fig

def get_trend_chart_plotly(df: pd.DataFrame, date_col: str):
    df_trend = df.copy()
    df_trend['YearMonth'] = df_trend[date_col].dt.to_period('M').astype(str)
    trend_counts = df_trend.groupby('YearMonth').size().reset_index(name='Registrations')
    fig = px.line(
        trend_counts, 
        x='YearMonth', 
        y='Registrations', 
        markers=True,
        title="Trend Analysis (Registrations Over Time)",
        color_discrete_sequence=['#8A2BE2']
    )
    fig.update_layout(height=450, margin=dict(t=50, b=30, l=30, r=30))
    return fig
