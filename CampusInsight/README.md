# Campus Insight – Student Dropout Risk Analyzer

A machine learning-based student retention system built with **Flask**, **TensorFlow**,
and **Bootstrap 5**. It predicts a student's dropout risk from their academic
performance (attendance, marks, assignments, engagement) and helps faculty identify
at-risk students early so preventive action can be taken.

> Built as a B.Sc./M.Sc. Computer Science internship project.

---

## Project Description

Campus Insight loads student academic data, trains a TensorFlow neural network to
classify each student into **Low**, **Medium**, or **High** dropout risk, and presents
the results through a Bootstrap dashboard — complete with live analytics, a
prediction tool, and personalized recommendations.

## Objective

To help educational institutions identify students who are likely to drop out at
an early stage, so faculty members can take preventive action such as counselling,
remedial classes, or engagement initiatives.

---

## Architecture

![Campus Insight Architecture](static/architecture_diagram.svg)

The Flask app reads the CSV dataset with Pandas, loads the trained model bundle
(`model.pkl`) for predictions, and generates charts with Matplotlib/Seaborn — all
three feed into the rendered Bootstrap pages sent back to the browser.

---

## Model Comparison

`model_training.py` also trains a Scikit-learn `RandomForestClassifier` on the
exact same train/test split, purely as a comparison baseline against the required
TensorFlow model. Both sets of metrics (accuracy, precision, recall, F1) are shown
side-by-side on the **Reports** page — a good talking point for a viva: it shows
the ML approach was evaluated against an alternative rather than just picked.

---

## Features / Modules

| Module | Description |
|---|---|
| **Login** | Static-credential login (no database, no registration) |
| **Dashboard** | Live stat cards: total students, averages, prediction accuracy, high-risk count |
| **Student Dataset** | Searchable, sortable, paginated Bootstrap table of all student records |
| **Prediction** | Enter Attendance/Marks/Assignment/Engagement → get a TensorFlow-predicted risk level, confidence %, and recommendations |
| **Analytics** | 5 Matplotlib charts (distributions, performance scatter, risk pie) + 6 Seaborn charts (heatmap, correlation matrix, histogram, pair plot, count plot, box plot) |
| **Recommendations** | Rule-based, per-student improvement tips, filterable by risk level |
| **Reports** | Prediction summary, academic averages, and model evaluation metrics (accuracy/precision/recall/F1) |
| **About** | Project description, objective, and tech stack |

### Bonus features (added for extra polish)

| Feature | Description |
|---|---|
| **Student Profile Page** | Click any Student ID in the table to see their full profile, a performance-vs-class-average comparison, and a live TensorFlow prediction just for them |
| **CSV Upload** | Replace the entire dataset from the UI (Students page → "Upload Dataset"), with column validation, automatic backup of the previous file, and an auto-generated Risk_Level if one isn't provided |
| **CSV Export** | Download the full student dataset or the summary report as CSV, straight from the Students/Reports pages |
| **Live What-If Simulator** | On the Prediction page, drag sliders for Attendance/Marks/Assignment/Engagement and watch the TensorFlow model's prediction update instantly (via a lightweight `/api/predict` JSON endpoint, no page reload) |

---

## Technology Stack

**Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
**Backend:** Python, Flask
**Machine Learning:** NumPy, Pandas, TensorFlow, Scikit-learn (preprocessing/evaluation only), Pickle
**Visualization:** Matplotlib, Seaborn
**Database:** None required (static login; dataset is a CSV file)

---

## Folder Structure

```
CampusInsight/
│
├── app.py                     # Main Flask application (all routes)
├── model_training.py          # ML pipeline: preprocess, train, evaluate, save model.pkl
├── predict.py                 # Loads model.pkl and predicts risk for new input
├── analytics_charts.py        # Generates the 5 Matplotlib analytics charts
├── seaborn_charts.py          # Generates the 6 Seaborn analytics charts
├── generate_dataset.py        # Creates the synthetic student_data.csv (demo dataset)
├── utils.py                   # Shared helpers: CSV validation, rule-based risk labeling
├── model.pkl                  # Saved model bundle (TensorFlow model + scaler + label encoder)
├── student_data.csv           # Student academic dataset
├── requirements.txt
├── README.md
│
├── templates/
│   ├── base.html              # Shared sidebar + top navbar layout
│   ├── login.html
│   ├── dashboard.html
│   ├── students.html
│   ├── student_detail.html    # Individual student profile page
│   ├── prediction.html
│   ├── analytics.html
│   ├── recommendations.html
│   ├── reports.html
│   ├── upload.html            # CSV dataset upload page
│   └── about.html
│
└── static/
    ├── css/style.css
    ├── sample_template.csv     # Downloadable CSV template for uploads
    ├── js/
    │   ├── script.js           # Sidebar toggle (shared)
    │   ├── students.js          # Search/sort/pagination for Student Dataset page
    │   ├── recommendations.js   # Filter/search/pagination for Recommendations page
    │   └── whatif.js            # Live what-if simulator (fetch-based, no reload)
    └── charts/                  # All generated PNG charts (analytics + training)
```

---

## Installation & Setup

1. **Clone / extract the project folder**, then move into it:
   ```bash
   cd CampusInsight
   ```

2. **Install dependencies** (a virtual environment is recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate      # on Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **(Optional) Regenerate the dataset:**
   ```bash
   python generate_dataset.py
   ```

4. **Train the model** (creates/refreshes `model.pkl`):
   ```bash
   python model_training.py
   ```

5. **Run the Flask app:**
   ```bash
   python app.py
   ```

6. Open **http://127.0.0.1:5000/** in your browser.

### Login Credentials
| Username | Password |
|---|---|
| `admin` | `srk@123` |

---

## Machine Learning Pipeline

1. Load CSV dataset with Pandas
2. Handle missing values (median fill)
3. Encode the target column (`Risk_Level`) with `LabelEncoder`
4. Normalize the 4 numeric features with `StandardScaler`
5. Split into 80% training / 20% testing data
6. Train a TensorFlow **Sequential** model (Dense 16 → Dense 8 → Dense 3 softmax)
7. Evaluate: Accuracy, Precision, Recall, F1 Score, Confusion Matrix
8. Plot training vs. validation accuracy/loss curves
9. Save the model + scaler + label encoder together in `model.pkl` using **Pickle**
10. `predict.py` loads that bundle to score new students

---

## Screenshots

*(Add screenshots of the Login, Dashboard, Prediction, and Analytics pages here before submission.)*

- `screenshots/login.png`
- `screenshots/dashboard.png`
- `screenshots/prediction.png`
- `screenshots/analytics.png`

---

## Future Enhancements

- Replace the synthetic dataset with a real institutional dataset
- Add user roles (faculty vs. admin) with proper authentication and a database
- Allow CSV upload from the UI instead of a fixed file
- Add email/SMS alerts for newly-flagged high-risk students
- Track a student's risk trend over multiple semesters
- Deploy to a cloud platform for real-world use (outside the scope of this internship build)

---

## References

- Flask Documentation — https://flask.palletsprojects.com/
- TensorFlow Keras Guide — https://www.tensorflow.org/guide/keras
- Scikit-learn Documentation — https://scikit-learn.org/stable/
- Pandas Documentation — https://pandas.pydata.org/docs/
- Matplotlib Documentation — https://matplotlib.org/stable/
- Seaborn Documentation — https://seaborn.pydata.org/
- Bootstrap 5 Documentation — https://getbootstrap.com/docs/5.3/
