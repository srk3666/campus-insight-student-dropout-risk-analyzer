"""
Campus Insight - Analytics Chart Generator (Matplotlib)
------------------------------------------------
Generates the 5 required analytics charts and saves them as PNG
files inside static/charts/, so they can be displayed on the
Analytics page.

Charts:
1. Attendance Distribution (Histogram)
2. Marks Distribution (Histogram)
3. Assignment Distribution (Histogram)
4. Student Performance (Scatter: Attendance vs Marks, colored by Risk)
5. Risk Distribution (Pie Chart)
"""

import os
import matplotlib
matplotlib.use("Agg")  # render without a display window (needed on servers)
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = os.path.dirname(__file__)
CHARTS_DIR = os.path.join(BASE_DIR, "static", "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

# Consistent color scheme for risk levels used across all charts.
RISK_COLORS = {"Low": "#1cc88a", "Medium": "#f6c23e", "High": "#e74a3b"}


def _save(fig, filename):
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS_DIR, filename), dpi=120)
    plt.close(fig)


def plot_attendance_distribution(df):
    fig, ax = plt.subplots(figsize=(5.5, 4))
    ax.hist(df["Attendance"].dropna(), bins=15, color="#4e73df", edgecolor="white")
    ax.set_title("Attendance Distribution")
    ax.set_xlabel("Attendance (%)")
    ax.set_ylabel("Number of Students")
    _save(fig, "attendance_distribution.png")


def plot_marks_distribution(df):
    fig, ax = plt.subplots(figsize=(5.5, 4))
    ax.hist(df["Internal_Marks"].dropna(), bins=15, color="#36b9cc", edgecolor="white")
    ax.set_title("Marks Distribution")
    ax.set_xlabel("Internal Marks")
    ax.set_ylabel("Number of Students")
    _save(fig, "marks_distribution.png")


def plot_assignment_distribution(df):
    fig, ax = plt.subplots(figsize=(5.5, 4))
    ax.hist(df["Assignment_Score"].dropna(), bins=15, color="#f6c23e", edgecolor="white")
    ax.set_title("Assignment Score Distribution")
    ax.set_xlabel("Assignment Score")
    ax.set_ylabel("Number of Students")
    _save(fig, "assignment_distribution.png")


def plot_student_performance(df):
    """Scatter plot comparing Attendance vs Marks, colored by Risk Level."""
    fig, ax = plt.subplots(figsize=(5.5, 4))
    for risk_level, color in RISK_COLORS.items():
        subset = df[df["Risk_Level"] == risk_level]
        ax.scatter(subset["Attendance"], subset["Internal_Marks"],
                   label=risk_level, color=color, alpha=0.7, edgecolor="white", s=45)
    ax.set_title("Student Performance (Attendance vs Marks)")
    ax.set_xlabel("Attendance (%)")
    ax.set_ylabel("Internal Marks")
    ax.legend(title="Risk Level")
    _save(fig, "student_performance.png")


def plot_risk_distribution(df):
    fig, ax = plt.subplots(figsize=(5.5, 4))
    counts = df["Risk_Level"].value_counts()
    colors = [RISK_COLORS.get(label, "#858796") for label in counts.index]
    ax.pie(counts.values, labels=counts.index, autopct="%1.1f%%",
           colors=colors, startangle=90, wedgeprops={"edgecolor": "white"})
    ax.set_title("Risk Level Distribution")
    _save(fig, "risk_distribution.png")


def generate_all_charts(csv_path):
    """Reads the CSV and regenerates every analytics chart."""
    df = pd.read_csv(csv_path)

    plot_attendance_distribution(df)
    plot_marks_distribution(df)
    plot_assignment_distribution(df)
    plot_student_performance(df)
    plot_risk_distribution(df)

    return [
        "attendance_distribution.png",
        "marks_distribution.png",
        "assignment_distribution.png",
        "student_performance.png",
        "risk_distribution.png",
    ]


if __name__ == "__main__":
    files = generate_all_charts(os.path.join(BASE_DIR, "student_data.csv"))
    print("Generated charts:", files)
