import joblib
import pandas as pd

model = joblib.load("risk_model.pkl")

def predict_project_risk(complexity, timeline, modules, experience, workload, skills):

    timeline = max(30, min(timeline, 180))
    modules = max(2, min(modules, 16))
    complexity = max(1, min(complexity, 10))

    features = pd.DataFrame([{
        "ProjectComplexity": complexity,
        "TimelineDays": timeline,
        "Modules": modules,
        "DeveloperExperience": experience,
        "DeveloperWorkload": workload,
        "SkillsMatch": skills
    }])

    prediction = model.predict(features)

    return prediction[0]