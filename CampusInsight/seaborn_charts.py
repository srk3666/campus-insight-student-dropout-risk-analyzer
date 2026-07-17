"""
Campus Insight - Seaborn Analytics Chart Generator
------------------------------------------------
Generates the 6 required Seaborn-based charts and saves them as
PNG files inside static/charts/, so they can be displayed on the
Analytics page alongside the Matplotlib charts.

Charts:
1. Heatmap            - average Engagement Score by Department x Risk Level
2. Correlation Matrix - correlation between the 4 numeric features
3. Histogram          - Attendance distribution split by Risk Level (with KDE)
4. Pair Plot          - relationships between all numeric features, colored by Risk Level
5. Count Plot         - number of students in each Risk Level category
6. Box Plot           - Internal Marks spread across Risk Level categories
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

BASE_DIR = os.path.dirname(__file__)
CHARTS_DIR = os.path.join(BASE_DIR, "static", "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

NUMERIC_COLUMNS = ["Attendance", "Internal_Marks", "Assignment_Score", "Engagement_Score"]
RISK_ORDER = ["Low", "Medium", "High"]
RISK_PALETTE = {"Low": "#1cc88a", "Medium": "#f6c23e", "High": "#e74a3b"}

sns.set_theme(style="whitegrid")


def _save(fig, filename):
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS_DIR, filename), dpi=120)
    plt.close(fig)


def plot_heatmap(df):
    """Heatmap: average Engagement Score by Department x Risk Level."""
    pivot = df.pivot_table(
        values="Engagement_Score", index="Department",
        columns="Risk_Level", aggfunc="mean"
    ).reindex(columns=RISK_ORDER)

    fig, ax = plt.subplots(figsize=(6, 4.5))
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="YlGnBu", ax=ax)
    ax.set_title("Avg Engagement Score by Department & Risk Level")
    _save(fig, "seaborn_heatmap.png")


def plot_correlation_matrix(df):
    """Correlation matrix between the 4 numeric features."""
    corr = df[NUMERIC_COLUMNS].corr()

    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=ax)
    ax.set_title("Correlation Matrix - Academic Features")
    _save(fig, "seaborn_correlation.png")


def plot_histogram(df):
    """Histogram of Attendance, split by Risk Level, with KDE curve."""
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    sns.histplot(
        data=df, x="Attendance", hue="Risk_Level", hue_order=RISK_ORDER,
        palette=RISK_PALETTE, kde=True, element="step", ax=ax
    )
    ax.set_title("Attendance Histogram by Risk Level")
    _save(fig, "seaborn_histogram.png")


def plot_pairplot(df):
    """Pair plot of all numeric features, colored by Risk Level."""
    pair_grid = sns.pairplot(
        df[NUMERIC_COLUMNS + ["Risk_Level"]],
        hue="Risk_Level", hue_order=RISK_ORDER,
        palette=RISK_PALETTE, corner=True, height=1.8
    )
    pair_grid.fig.suptitle("Pair Plot - Academic Features by Risk Level", y=1.02)
    pair_grid.savefig(os.path.join(CHARTS_DIR, "seaborn_pairplot.png"), dpi=120)
    plt.close(pair_grid.fig)


def plot_countplot(df):
    """Count plot: number of students per Risk Level."""
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    sns.countplot(
        data=df, x="Risk_Level", order=RISK_ORDER,
        palette=RISK_PALETTE, hue="Risk_Level", legend=False, ax=ax
    )
    ax.set_title("Student Count by Risk Level")
    ax.set_xlabel("Risk Level")
    ax.set_ylabel("Number of Students")
    _save(fig, "seaborn_countplot.png")


def plot_boxplot(df):
    """Box plot: Internal Marks distribution across Risk Level categories."""
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    sns.boxplot(
        data=df, x="Risk_Level", y="Internal_Marks", order=RISK_ORDER,
        palette=RISK_PALETTE, hue="Risk_Level", legend=False, ax=ax
    )
    ax.set_title("Internal Marks by Risk Level")
    ax.set_xlabel("Risk Level")
    ax.set_ylabel("Internal Marks")
    _save(fig, "seaborn_boxplot.png")


def generate_all_seaborn_charts(csv_path):
    """Reads the CSV and regenerates every Seaborn analytics chart."""
    df = pd.read_csv(csv_path)

    # Fill missing numeric values for cleaner charts (doesn't touch the
    # actual saved CSV - display purposes only).
    for col in NUMERIC_COLUMNS:
        df[col] = df[col].fillna(df[col].median())

    plot_heatmap(df)
    plot_correlation_matrix(df)
    plot_histogram(df)
    plot_pairplot(df)
    plot_countplot(df)
    plot_boxplot(df)

    return [
        "seaborn_heatmap.png",
        "seaborn_correlation.png",
        "seaborn_histogram.png",
        "seaborn_pairplot.png",
        "seaborn_countplot.png",
        "seaborn_boxplot.png",
    ]


if __name__ == "__main__":
    files = generate_all_seaborn_charts(os.path.join(BASE_DIR, "student_data.csv"))
    print("Generated Seaborn charts:", files)
