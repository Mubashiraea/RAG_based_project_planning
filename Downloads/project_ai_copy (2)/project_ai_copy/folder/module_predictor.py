import numpy as np
import pickle
import os

# Get correct file path (important for Flask)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model = pickle.load(open(os.path.join(BASE_DIR, "module_model.pkl"), "rb"))
vectorizer = pickle.load(open(os.path.join(BASE_DIR, "vectorizer.pkl"), "rb"))
mlb = pickle.load(open(os.path.join(BASE_DIR, "mlb.pkl"), "rb"))


def predict_modules(description, min_modules=6):

    X = vectorizer.transform([description])
    probabilities = model.predict_proba(X)[0]

    # Sort modules by probability (highest first)
    sorted_indices = np.argsort(probabilities)[::-1]

    selected_modules = []

    for i in sorted_indices[:min_modules]:
        selected_modules.append(mlb.classes_[i])

    return selected_modules