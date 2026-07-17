"""
Campus Insight - Prediction Script
------------------------------------------------
Loads the trained model bundle (model.pkl) and provides a simple
function to predict a student's dropout risk from 4 input values:
Attendance, Internal Marks, Assignment Score, Engagement Score.

This module is imported by app.py for the web-based Prediction
Module, but can also be run directly for a quick command-line test.
"""

import os
import pickle
import numpy as np

BASE_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

_bundle_cache = None


def load_model_bundle():
    """
    Loads the pickled bundle (model + scaler + label encoder) once,
    and keeps it cached in memory so we don't re-read the file on
    every single prediction request.
    """
    global _bundle_cache
    if _bundle_cache is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                "model.pkl not found. Please run 'python model_training.py' first."
            )
        with open(MODEL_PATH, "rb") as f:
            _bundle_cache = pickle.load(f)
    return _bundle_cache


def get_recommendation(attendance, marks, assignment_score, engagement, risk_label):
    """
    Step 7 (Recommendation System): Generate simple, rule-based
    recommendations depending on which inputs are weak.
    """
    tips = []

    if attendance < 75:
        tips.append("Increase attendance and attend all lectures.")
    if marks < 40:
        tips.append("Attend remedial classes.")
    if assignment_score < 60:
        tips.append("Complete assignments on time.")
    if engagement < 50:
        tips.append("Participate in classroom discussions and extracurricular activities.")

    if not tips:
        tips.append("Keep up the great work! Continue maintaining consistent performance.")

    return tips


def predict_risk(attendance, marks, assignment_score, engagement):
    """
    Takes the 4 raw input values, scales them using the SAME scaler
    used during training, runs the TensorFlow model, and returns a
    dictionary with the prediction result, risk percentage, and
    recommendations.
    """
    bundle = load_model_bundle()
    model = bundle["model"]
    scaler = bundle["scaler"]
    label_encoder = bundle["label_encoder"]

    # Build a single-row input in the same column order used for training.
    input_values = np.array([[attendance, marks, assignment_score, engagement]])
    input_scaled = scaler.transform(input_values)

    # Predict class probabilities, e.g. [0.05, 0.15, 0.80]
    probabilities = model.predict(input_scaled, verbose=0)[0]

    predicted_index = int(np.argmax(probabilities))
    predicted_label = label_encoder.inverse_transform([predicted_index])[0]
    risk_percentage = round(float(probabilities[predicted_index]) * 100, 2)

    # Build a percentage breakdown for every class (nice for the UI).
    all_probabilities = {
        label_encoder.classes_[i]: round(float(probabilities[i]) * 100, 2)
        for i in range(len(label_encoder.classes_))
    }

    recommendations = get_recommendation(attendance, marks, assignment_score, engagement, predicted_label)

    return {
        "risk_level": predicted_label,
        "risk_percentage": risk_percentage,
        "all_probabilities": all_probabilities,
        "recommendations": recommendations,
    }


# -----------------------------------------------------
# Quick command-line test:
#   python predict.py
# -----------------------------------------------------
if __name__ == "__main__":
    sample_result = predict_risk(
        attendance=65,
        marks=38,
        assignment_score=55,
        engagement=45
    )
    print("Prediction result:")
    for key, value in sample_result.items():
        print(f"  {key}: {value}")
