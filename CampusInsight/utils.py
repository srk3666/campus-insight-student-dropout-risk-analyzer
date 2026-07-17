"""
Campus Insight - Shared Utilities
------------------------------------------------
Small helper functions reused across the project (dataset
generation, CSV upload validation, etc.)
"""

import pandas as pd

REQUIRED_COLUMNS = [
    "Student_ID", "Name", "Gender", "Department",
    "Attendance", "Internal_Marks", "Assignment_Score", "Engagement_Score"
]


def compute_rule_based_risk(attendance, marks, assignment_score, engagement):
    """
    Simple rule-based risk label, used as a fallback when a newly
    uploaded dataset doesn't already include a Risk_Level column.
    (The real TensorFlow model is used for the Prediction module;
    this is only for quickly labeling/browsing a fresh dataset.)
    """
    score = 0
    if pd.notna(attendance) and attendance < 75:
        score += 1
    if pd.notna(marks) and marks < 40:
        score += 1
    if pd.notna(assignment_score) and assignment_score < 60:
        score += 1
    if pd.notna(engagement) and engagement < 50:
        score += 1

    if score >= 3:
        return "High"
    elif score >= 1:
        return "Medium"
    else:
        return "Low"


def validate_uploaded_csv(df):
    """
    Checks that an uploaded CSV has all the required columns.
    Returns (is_valid, missing_columns_list).
    """
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    return (len(missing) == 0, missing)


def ensure_risk_column(df):
    """
    If the uploaded CSV doesn't already have a Risk_Level column,
    generate one using the rule-based function above.
    """
    if "Risk_Level" not in df.columns:
        df["Risk_Level"] = df.apply(
            lambda row: compute_rule_based_risk(
                row["Attendance"], row["Internal_Marks"],
                row["Assignment_Score"], row["Engagement_Score"]
            ),
            axis=1
        )
    return df
