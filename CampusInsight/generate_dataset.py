"""
Generates a synthetic Student Academic Performance dataset
for the Campus Insight project.

This is a placeholder dataset that mimics real student records.
It can be replaced later with a real dataset (same column names).
"""

import numpy as np
import pandas as pd

np.random.seed(42)

NUM_STUDENTS = 300

genders = np.random.choice(["Male", "Female"], size=NUM_STUDENTS, p=[0.55, 0.45])
departments = np.random.choice(
    ["Computer Science", "Electronics", "Mechanical", "Commerce", "Mathematics"],
    size=NUM_STUDENTS
)

# Core numeric features
attendance = np.clip(np.random.normal(78, 14, NUM_STUDENTS), 30, 100).round(1)
internal_marks = np.clip(np.random.normal(55, 18, NUM_STUDENTS), 0, 100).round(1)
assignment_score = np.clip(np.random.normal(65, 16, NUM_STUDENTS), 0, 100).round(1)
engagement_score = np.clip(np.random.normal(60, 20, NUM_STUDENTS), 0, 100).round(1)

# A handful of missing values, on purpose, so the ML pipeline step
# has real missing-value handling to demonstrate.
def add_missing(arr, frac=0.03):
    arr = arr.astype(object)
    idx = np.random.choice(len(arr), size=int(len(arr) * frac), replace=False)
    arr[idx] = np.nan
    return arr

attendance = add_missing(attendance)
internal_marks = add_missing(internal_marks)
assignment_score = add_missing(assignment_score)
engagement_score = add_missing(engagement_score)

df = pd.DataFrame({
    "Student_ID": [f"STU{1000 + i}" for i in range(NUM_STUDENTS)],
    "Name": [f"Student_{i+1}" for i in range(NUM_STUDENTS)],
    "Gender": genders,
    "Department": departments,
    "Attendance": attendance,
    "Internal_Marks": internal_marks,
    "Assignment_Score": assignment_score,
    "Engagement_Score": engagement_score,
})

# Simple rule-based risk label (used as the ML target column later).
def compute_risk(row):
    score = 0
    if pd.notna(row["Attendance"]) and row["Attendance"] < 75:
        score += 1
    if pd.notna(row["Internal_Marks"]) and row["Internal_Marks"] < 40:
        score += 1
    if pd.notna(row["Assignment_Score"]) and row["Assignment_Score"] < 60:
        score += 1
    if pd.notna(row["Engagement_Score"]) and row["Engagement_Score"] < 50:
        score += 1

    if score >= 3:
        return "High"
    elif score >= 1:
        return "Medium"
    else:
        return "Low"

df["Risk_Level"] = df.apply(compute_risk, axis=1)

df.to_csv("/home/claude/CampusInsight/student_data.csv", index=False)
print(df.head(10))
print("\nRisk level counts:")
print(df["Risk_Level"].value_counts())
print(f"\nSaved {len(df)} rows to student_data.csv")
