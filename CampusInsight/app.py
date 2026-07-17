"""
Campus Insight - Student Dropout Risk Analyzer
------------------------------------------------
Main Flask application file.

Step 1 of the project: Login Module + basic app skeleton.
Other modules (dashboard, students, prediction, analytics,
recommendations, about) will be added in later steps.
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
import pandas as pd
import os
import predict as predict_module
import analytics_charts
import seaborn_charts
import utils

# -----------------------------------------------------
# Flask app configuration
# -----------------------------------------------------
app = Flask(__name__)

# Secret key is required to use Flask "session" (needed to remember
# that a user has logged in). In a real product this would be a
# random, hidden value - for this internship project a simple
# string is enough.
app.secret_key = "campus_insight_secret_key"

# -----------------------------------------------------
# Static login credentials (as required by the project spec)
# No database or registration is used for login.
# -----------------------------------------------------
VALID_USERNAME = "admin"
VALID_PASSWORD = "srk@123"

# Path to the student dataset (CSV)
DATA_PATH = os.path.join(os.path.dirname(__file__), "student_data.csv")


# -----------------------------------------------------
# Helper: compute_dashboard_stats()
# -----------------------------------------------------
# Reads the student CSV with Pandas and calculates the summary
# numbers shown on the dashboard cards. Missing values are
# ignored automatically by Pandas' mean()/count() functions.
def compute_dashboard_stats():
    df = pd.read_csv(DATA_PATH)

    stats = {
        "total_students": len(df),
        "avg_attendance": round(df["Attendance"].mean(), 1),
        "avg_marks": round(df["Internal_Marks"].mean(), 1),
        "avg_assignment": round(df["Assignment_Score"].mean(), 1),
        "avg_engagement": round(df["Engagement_Score"].mean(), 1),
        # The real TensorFlow model accuracy will replace this
        # placeholder once the ML pipeline (later step) is built.
        "prediction_accuracy": "N/A",
        "high_risk_count": int((df["Risk_Level"] == "High").sum()),
    }
    return stats


# -----------------------------------------------------
# Helper: login_required decorator
# -----------------------------------------------------
# This function wraps other route functions so that a user
# cannot open pages like /dashboard directly without logging in.
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


# -----------------------------------------------------
# Route: Home ("/")
# -----------------------------------------------------
# If a user is already logged in, send them to the dashboard.
# Otherwise, send them to the login page.
@app.route("/")
def home():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


# -----------------------------------------------------
# Route: Login ("/login")
# -----------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    # If the form was submitted (POST request), validate credentials.
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        # Compare entered values with the static credentials.
        if username == VALID_USERNAME and password == VALID_PASSWORD:
            session["logged_in"] = True
            session["username"] = username
            flash("Login successful! Welcome back.", "success")
            return redirect(url_for("dashboard"))
        else:
            # Wrong credentials -> show an error message on the login page.
            flash("Invalid username or password. Please try again.", "danger")
            return redirect(url_for("login"))

    # GET request -> just show the login form.
    return render_template("login.html")


# -----------------------------------------------------
# Route: Dashboard ("/dashboard") - placeholder for Step 1
# -----------------------------------------------------
# The full dashboard (cards, stats, charts) will be built in Step 2.
# For now, this confirms that login + redirect works correctly.
@app.route("/api/predict", methods=["POST"])
@login_required
def api_predict():
    from flask import jsonify
    try:
        data = request.get_json()
        result = predict_module.predict_risk(
            float(data["attendance"]),
            float(data["marks"]),
            float(data["assignment_score"]),
            float(data["engagement"])
        )
        return jsonify({"success": True, "result": result})
    except FileNotFoundError:
        return jsonify({"success": False, "error": "Model not trained yet."}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route("/export/students")
@login_required
def export_students():
    from flask import Response
    df = pd.read_csv(DATA_PATH)
    csv_data = df.to_csv(index=False)
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=campus_insight_students.csv"}
    )


@app.route("/export/report")
@login_required
def export_report():
    from flask import Response
    df = pd.read_csv(DATA_PATH)
    for col in ["Attendance", "Internal_Marks", "Assignment_Score", "Engagement_Score"]:
        df[col] = df[col].fillna(df[col].median())

    risk_counts = df["Risk_Level"].value_counts()
    try:
        bundle = predict_module.load_model_bundle()
        model_metrics = bundle.get("metrics", {})
    except FileNotFoundError:
        model_metrics = {}

    lines = [
        "Campus Insight - Summary Report",
        f"Total Predictions,{len(df)}",
        f"High Risk Count,{int(risk_counts.get('High', 0))}",
        f"Medium Risk Count,{int(risk_counts.get('Medium', 0))}",
        f"Low Risk Count,{int(risk_counts.get('Low', 0))}",
        f"Average Attendance,{round(df['Attendance'].mean(), 1)}",
        f"Average Marks,{round(df['Internal_Marks'].mean(), 1)}",
        f"Average Assignment Score,{round(df['Assignment_Score'].mean(), 1)}",
        f"Average Engagement Score,{round(df['Engagement_Score'].mean(), 1)}",
        f"Model Accuracy,{model_metrics.get('accuracy', 'N/A')}",
        f"Model Precision,{model_metrics.get('precision', 'N/A')}",
        f"Model Recall,{model_metrics.get('recall', 'N/A')}",
        f"Model F1 Score,{model_metrics.get('f1_score', 'N/A')}",
    ]
    csv_data = "\n".join(lines)

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=campus_insight_report.csv"}
    )


@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        file = request.files.get("dataset_file")

        if not file or file.filename == "":
            flash("Please choose a CSV file to upload.", "danger")
            return redirect(url_for("upload"))

        if not file.filename.lower().endswith(".csv"):
            flash("Only .csv files are supported.", "danger")
            return redirect(url_for("upload"))

        try:
            new_df = pd.read_csv(file)
        except Exception:
            flash("Could not read that file. Please make sure it's a valid CSV.", "danger")
            return redirect(url_for("upload"))

        is_valid, missing_columns = utils.validate_uploaded_csv(new_df)
        if not is_valid:
            flash(
                "Upload failed - missing required column(s): " + ", ".join(missing_columns),
                "danger"
            )
            return redirect(url_for("upload"))

        # Auto-generate a rule-based Risk_Level column if the uploaded
        # file doesn't already include one.
        new_df = utils.ensure_risk_column(new_df)

        # Back up the previous dataset before overwriting it.
        if os.path.exists(DATA_PATH):
            backup_path = os.path.join(os.path.dirname(DATA_PATH), "student_data_backup.csv")
            old_df = pd.read_csv(DATA_PATH)
            old_df.to_csv(backup_path, index=False)

        new_df.to_csv(DATA_PATH, index=False)
        flash(f"Successfully uploaded {len(new_df)} student records! Dashboard and Analytics now reflect the new data.", "success")
        return redirect(url_for("dashboard"))

    return render_template("upload.html", active_page="upload")


@app.route("/students/<student_id>")
@login_required
def student_detail(student_id):
    df = pd.read_csv(DATA_PATH)

    for col in ["Attendance", "Internal_Marks", "Assignment_Score", "Engagement_Score"]:
        df[col] = df[col].fillna(df[col].median())

    student_row = df[df["Student_ID"] == student_id]
    if student_row.empty:
        flash(f"Student '{student_id}' was not found.", "warning")
        return redirect(url_for("students"))

    student = student_row.iloc[0]

    # Class averages, used to compare this student against their peers.
    class_avg = {
        "Attendance": round(df["Attendance"].mean(), 1),
        "Internal_Marks": round(df["Internal_Marks"].mean(), 1),
        "Assignment_Score": round(df["Assignment_Score"].mean(), 1),
        "Engagement_Score": round(df["Engagement_Score"].mean(), 1),
    }

    # Run the actual TensorFlow model for this student's live prediction.
    result = None
    try:
        result = predict_module.predict_risk(
            student["Attendance"], student["Internal_Marks"],
            student["Assignment_Score"], student["Engagement_Score"]
        )
    except FileNotFoundError:
        flash("Model not trained yet - showing dataset risk label only.", "warning")

    return render_template(
        "student_detail.html",
        student=student,
        class_avg=class_avg,
        result=result,
        active_page="students"
    )


@app.route("/students")
@login_required
def students():
    # Read the CSV with Pandas and convert it into a list of
    # dictionaries so it's easy to loop over in the Jinja template.
    df = pd.read_csv(DATA_PATH)

    # Fill missing values just for display purposes (so the table
    # doesn't show "nan" to the user). The real ML pipeline will
    # handle missing values properly when training the model.
    df_display = df.fillna("-")

    students_list = df_display.to_dict(orient="records")

    return render_template(
        "students.html",
        students=students_list,
        total_students=len(students_list),
        active_page="students"
    )


@app.route("/prediction", methods=["GET", "POST"])
@login_required
def prediction():
    result = None
    form_data = None

    if request.method == "POST":
        try:
            # Read and validate the 4 input values from the form.
            attendance = float(request.form.get("attendance"))
            marks = float(request.form.get("marks"))
            assignment_score = float(request.form.get("assignment_score"))
            engagement = float(request.form.get("engagement"))

            form_data = {
                "attendance": attendance,
                "marks": marks,
                "assignment_score": assignment_score,
                "engagement": engagement,
            }

            # Run the TensorFlow model (loaded from model.pkl) to predict risk.
            result = predict_module.predict_risk(attendance, marks, assignment_score, engagement)

        except (TypeError, ValueError):
            flash("Please enter valid numeric values for all fields.", "danger")
        except FileNotFoundError:
            flash("The prediction model hasn't been trained yet. Run model_training.py first.", "danger")

    return render_template(
        "prediction.html",
        result=result,
        form_data=form_data,
        active_page="prediction"
    )


@app.route("/about")
@login_required
def about():
    return render_template("about.html", active_page="about")


@app.route("/reports")
@login_required
def reports():
    df = pd.read_csv(DATA_PATH)

    for col in ["Attendance", "Internal_Marks", "Assignment_Score", "Engagement_Score"]:
        df[col] = df[col].fillna(df[col].median())

    risk_counts = df["Risk_Level"].value_counts()

    report_data = {
        "total_predictions": len(df),
        "high_risk_count": int(risk_counts.get("High", 0)),
        "medium_risk_count": int(risk_counts.get("Medium", 0)),
        "low_risk_count": int(risk_counts.get("Low", 0)),
        "avg_attendance": round(df["Attendance"].mean(), 1),
        "avg_marks": round(df["Internal_Marks"].mean(), 1),
        "avg_assignment": round(df["Assignment_Score"].mean(), 1),
        "avg_engagement": round(df["Engagement_Score"].mean(), 1),
    }

    # Pull the trained model's evaluation metrics (accuracy, precision,
    # recall, F1) from model.pkl, saved back in model_training.py.
    model_metrics = {"accuracy": "N/A", "precision": "N/A", "recall": "N/A", "f1_score": "N/A"}
    comparison_metrics = None
    try:
        bundle = predict_module.load_model_bundle()
        model_metrics = bundle.get("metrics", model_metrics)
        comparison_metrics = bundle.get("comparison_metrics")
    except FileNotFoundError:
        flash("Model not trained yet - showing dataset statistics only.", "warning")

    return render_template(
        "reports.html",
        report=report_data,
        model_metrics=model_metrics,
        comparison_metrics=comparison_metrics,
        active_page="reports"
    )


@app.route("/recommendations")
@login_required
def recommendations():
    df = pd.read_csv(DATA_PATH)

    # Fill missing values for display + recommendation logic.
    for col in ["Attendance", "Internal_Marks", "Assignment_Score", "Engagement_Score"]:
        df[col] = df[col].fillna(df[col].median())

    # Risk severity order used to sort High-risk students to the top,
    # since they need attention first.
    risk_order = {"High": 0, "Medium": 1, "Low": 2}

    records = []
    for _, row in df.iterrows():
        tips = predict_module.get_recommendation(
            row["Attendance"], row["Internal_Marks"],
            row["Assignment_Score"], row["Engagement_Score"],
            row["Risk_Level"]
        )
        records.append({
            "Student_ID": row["Student_ID"],
            "Name": row["Name"],
            "Department": row["Department"],
            "Risk_Level": row["Risk_Level"],
            "Attendance": row["Attendance"],
            "Internal_Marks": row["Internal_Marks"],
            "Assignment_Score": row["Assignment_Score"],
            "Engagement_Score": row["Engagement_Score"],
            "Recommendations": tips,
        })

    records.sort(key=lambda r: risk_order.get(r["Risk_Level"], 3))

    summary = {
        "high": sum(1 for r in records if r["Risk_Level"] == "High"),
        "medium": sum(1 for r in records if r["Risk_Level"] == "Medium"),
        "low": sum(1 for r in records if r["Risk_Level"] == "Low"),
    }

    return render_template(
        "recommendations.html",
        records=records,
        summary=summary,
        active_page="recommendations"
    )


@app.route("/analytics")
@login_required
def analytics():
    # Regenerate the Matplotlib charts fresh from the current CSV data
    # every time this page loads, so the visuals always reflect the
    # latest dataset.
    chart_files = analytics_charts.generate_all_charts(DATA_PATH)

    # Also regenerate the Seaborn-based analytics charts (heatmap,
    # correlation matrix, histogram, pair plot, count plot, box plot).
    seaborn_files = seaborn_charts.generate_all_seaborn_charts(DATA_PATH)

    # A cache-busting timestamp so the browser doesn't show old,
    # previously-cached versions of the same PNG filenames.
    import time
    cache_bust = int(time.time())

    return render_template(
        "analytics.html",
        chart_files=chart_files,
        seaborn_files=seaborn_files,
        cache_bust=cache_bust,
        active_page="analytics"
    )


@app.route("/dashboard")
@login_required
def dashboard():
    stats = compute_dashboard_stats()
    return render_template(
        "dashboard.html",
        username=session.get("username"),
        stats=stats,
        active_page="dashboard"
    )


# -----------------------------------------------------
# Route: Logout ("/logout")
# -----------------------------------------------------
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("login"))


# -----------------------------------------------------
# Run the Flask development server
# -----------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
