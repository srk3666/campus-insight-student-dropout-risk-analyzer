"""
Campus Insight - Model Training Script
------------------------------------------------
This script builds the complete Machine Learning pipeline:

1. Load the student dataset (CSV) using Pandas
2. Handle missing values
3. Encode categorical columns
4. Normalize numerical features
5. Split into training and testing sets
6. Train a TensorFlow Sequential model
7. Evaluate the model (accuracy, precision, recall, F1, confusion matrix)
8. Plot training/validation accuracy & loss graphs
9. Save the trained model + preprocessing objects using Pickle

Run this file directly to (re)train the model:
    python model_training.py
"""

import os
import pickle

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # so charts can be saved without a display window
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, classification_report
)

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

# -----------------------------------------------------
# File paths
# -----------------------------------------------------
BASE_DIR = os.path.dirname(__file__)
DATA_PATH = os.path.join(BASE_DIR, "student_data.csv")
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
CHARTS_DIR = os.path.join(BASE_DIR, "static", "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

# Feature columns used for prediction (matches the Prediction form)
FEATURE_COLUMNS = ["Attendance", "Internal_Marks", "Assignment_Score", "Engagement_Score"]
TARGET_COLUMN = "Risk_Level"


def load_and_clean_data():
    """Step 1 & 2: Load CSV and handle missing values."""
    df = pd.read_csv(DATA_PATH)
    print(f"Loaded dataset with {len(df)} rows and {len(df.columns)} columns.")

    # Fill missing numeric values with the column median (a simple,
    # standard approach that doesn't distort the overall distribution).
    for col in FEATURE_COLUMNS:
        missing_count = df[col].isna().sum()
        if missing_count > 0:
            median_value = df[col].median()
            df[col] = df[col].fillna(median_value)
            print(f"Filled {missing_count} missing values in '{col}' with median {median_value:.2f}")

    return df


def encode_and_split(df):
    """Steps 3-5: Encode target labels, normalize features, split train/test."""

    # Encode the target column (Low / Medium / High -> 0 / 1 / 2)
    label_encoder = LabelEncoder()
    df["Risk_Level_Encoded"] = label_encoder.fit_transform(df[TARGET_COLUMN])
    print("Risk level classes:", list(label_encoder.classes_))

    X = df[FEATURE_COLUMNS].values
    y = df["Risk_Level_Encoded"].values

    # Normalize numerical features so the neural network trains smoothly.
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Split into training (80%) and testing (20%) sets.
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42, stratify=y
    )

    print(f"Training samples: {len(X_train)}, Testing samples: {len(X_test)}")
    return X_train, X_test, y_train, y_test, scaler, label_encoder


def build_model(input_dim, num_classes):
    """Step 6: Build a simple TensorFlow Sequential neural network."""
    model = keras.Sequential([
        layers.Input(shape=(input_dim,)),
        layers.Dense(16, activation="relu"),
        layers.Dense(8, activation="relu"),
        layers.Dense(num_classes, activation="softmax"),
    ])

    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )
    return model


def evaluate_model(model, X_test, y_test, label_encoder):
    """Step 7: Evaluate the model and print/save metrics."""
    y_pred_probs = model.predict(X_test, verbose=0)
    y_pred = np.argmax(y_pred_probs, axis=1)

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    recall = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)

    print("\n----- Evaluation Metrics -----")
    print(f"Accuracy : {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall   : {recall:.4f}")
    print(f"F1 Score : {f1:.4f}")
    print("\nClassification Report:\n", classification_report(
        y_test, y_pred, target_names=label_encoder.classes_, zero_division=0
    ))

    # Confusion matrix heatmap (using Seaborn)
    cm = confusion_matrix(y_test, y_pred)
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
                xticklabels=label_encoder.classes_,
                yticklabels=label_encoder.classes_)
    plt.xlabel("Predicted Label")
    plt.ylabel("Actual Label")
    plt.title("Confusion Matrix - Dropout Risk Prediction")
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "confusion_matrix.png"))
    plt.close()

    metrics = {
        "accuracy": round(float(accuracy) * 100, 2),
        "precision": round(float(precision) * 100, 2),
        "recall": round(float(recall) * 100, 2),
        "f1_score": round(float(f1) * 100, 2),
    }
    return metrics


def plot_training_history(history):
    """Step 7 (continued): Plot training vs validation accuracy & loss."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

    axes[0].plot(history.history["accuracy"], label="Training Accuracy")
    axes[0].plot(history.history["val_accuracy"], label="Validation Accuracy")
    axes[0].set_title("Model Accuracy")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Accuracy")
    axes[0].legend()

    axes[1].plot(history.history["loss"], label="Training Loss")
    axes[1].plot(history.history["val_loss"], label="Validation Loss")
    axes[1].set_title("Model Loss")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Loss")
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "training_history.png"))
    plt.close()


def train_and_evaluate_random_forest(X_train, X_test, y_train, y_test, label_encoder):
    """
    Trains a Scikit-learn RandomForestClassifier on the same
    train/test split as the TensorFlow model, purely for comparison
    on the Reports page. This shows that a simpler, classical ML
    approach was evaluated alongside the neural network.
    """
    rf_model = RandomForestClassifier(n_estimators=100, max_depth=6, random_state=42)
    rf_model.fit(X_train, y_train)

    y_pred = rf_model.predict(X_test)

    metrics = {
        "accuracy": round(float(accuracy_score(y_test, y_pred)) * 100, 2),
        "precision": round(float(precision_score(y_test, y_pred, average="weighted", zero_division=0)) * 100, 2),
        "recall": round(float(recall_score(y_test, y_pred, average="weighted", zero_division=0)) * 100, 2),
        "f1_score": round(float(f1_score(y_test, y_pred, average="weighted", zero_division=0)) * 100, 2),
    }

    print("\n----- Random Forest (Comparison Model) -----")
    print(f"Accuracy : {metrics['accuracy']}%")
    print(f"Precision: {metrics['precision']}%")
    print(f"Recall   : {metrics['recall']}%")
    print(f"F1 Score : {metrics['f1_score']}%")

    return metrics


def save_model_bundle(model, scaler, label_encoder, metrics, comparison_metrics=None):
    """
    Step 9: Save everything needed for prediction using Pickle.

    We bundle the trained TensorFlow model together with the
    StandardScaler and LabelEncoder into a single dictionary so
    predict.py only needs to load ONE file.
    """
    bundle = {
        "model": model,
        "scaler": scaler,
        "label_encoder": label_encoder,
        "feature_columns": FEATURE_COLUMNS,
        "metrics": metrics,
        "comparison_metrics": comparison_metrics,
    }

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(bundle, f)

    print(f"\nModel bundle saved to: {MODEL_PATH}")


def main():
    df = load_and_clean_data()
    X_train, X_test, y_train, y_test, scaler, label_encoder = encode_and_split(df)

    num_classes = len(label_encoder.classes_)
    model = build_model(input_dim=X_train.shape[1], num_classes=num_classes)

    print("\nTraining TensorFlow Sequential model...")
    history = model.fit(
        X_train, y_train,
        validation_split=0.2,
        epochs=40,
        batch_size=16,
        verbose=0
    )
    print("Training complete.")

    metrics = evaluate_model(model, X_test, y_test, label_encoder)
    plot_training_history(history)

    # Train a Random Forest baseline on the same split for comparison.
    rf_metrics = train_and_evaluate_random_forest(X_train, X_test, y_train, y_test, label_encoder)

    save_model_bundle(model, scaler, label_encoder, metrics, comparison_metrics=rf_metrics)

    print("\nAll charts saved in:", CHARTS_DIR)
    print("Done! You can now run predict.py or the Flask app to make predictions.")


if __name__ == "__main__":
    main()
