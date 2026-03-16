import joblib
import numpy as np

# load trained model
model = joblib.load("risk_model.pkl")

def predict_project_risk(complexity, timeline, modules, exp, workload, skills):

    features = np.array([[complexity, timeline, modules, exp, workload, skills]])

    prediction = model.predict(features)

    return prediction[0]