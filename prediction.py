"""
Explainable AI for Software Project Management - Prediction Module
Handles real-time inference for project effort, cost, and schedule risk.
"""

import pandas as pd
import joblib
import os

# Load models and preprocessor at module level for efficiency
MODELS_DIR = 'models'

def load_inference_artifacts():
    """
    Loads all necessary artifacts for prediction from the models directory.
    """
    artifacts = {}
    try:
        artifacts['effort_model'] = joblib.load(os.path.join(MODELS_DIR, 'effort_model.joblib'))
        artifacts['cost_model'] = joblib.load(os.path.join(MODELS_DIR, 'cost_model.joblib'))
        artifacts['risk_model'] = joblib.load(os.path.join(MODELS_DIR, 'risk_model.joblib'))
        artifacts['preprocessor'] = joblib.load(os.path.join(MODELS_DIR, 'preprocessor.joblib'))
        # feature_names is also saved during training
        artifacts['feature_names'] = joblib.load(os.path.join(MODELS_DIR, 'feature_names.joblib'))
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Model artifact missing: {e}. Please run model_training.py first.")
    return artifacts

# Cost Calculation Constants
AVG_DEV_MONTHLY_COST_INR = 80000
HIGH_COST_THRESHOLD_INR = 50000000  # 5 Crore

def predict_project(project_input_dict, artifacts=None):
    """
    Accepts raw project data and returns predictions for effort, cost in INR, and risk.
    Cost is calculated based on effort: Cost_INR = Effort_Person_Months * 80,000
    """
    if artifacts is None:
        artifacts = load_inference_artifacts()
    
    # Required fields validation
    required_fields = [
        "project_size", "team_size", "team_experience", 
        "requirement_clarity", "requirement_volatility", 
        "development_methodology", "schedule_constraint"
    ]
    
    for field in required_fields:
        if field not in project_input_dict:
            raise ValueError(f"Missing required project input field: {field}")
            
    # Convert input to DataFrame
    input_df = pd.DataFrame([project_input_dict])
    
    # Preprocess
    X_processed = artifacts['preprocessor'].transform(input_df)
    
    # Generate Predictions
    effort_pred = artifacts['effort_model'].predict(X_processed)[0]
    risk = artifacts['risk_model'].predict(X_processed)[0]
    
    # 1. Clamp effort (safety)
    effort = max(2, min(float(effort_pred), 40))
    
    # 4. Add scaling (if effort still high)
    if effort > 30:
        effort = 30 + (effort - 30) * 0.5
        
    # 2. Replace cost calculation
    cost_inr = effort * 80000
    
    # 3. Add soft cap
    if cost_inr > 3000000:
        cost_inr = 3000000  # ₹30 lakh max
    
    # 5. Format output
    # Cost adjusted to INR using Indian developer salary standards to prevent unrealistic estimation.
    return {
        "effort": round(effort, 2),
        "cost_inr": f"{int(cost_inr):,}", # Formatted string with commas
        "risk": risk,                    # Part 1 requirement
        "cost_inr_raw": cost_inr,        # Required for safety (Part 4)
        "processed_input": X_processed[0] # Required for safety (Part 4)
    }

if __name__ == "__main__":
    # Sample Test Case
    sample_input = {
        "project_size": 50000,
        "team_size": 10,
        "team_experience": 5,
        "requirement_clarity": "Medium",
        "requirement_volatility": 15,
        "development_methodology": "Agile",
        "schedule_constraint": "Medium"
    }
    
    try:
        results = predict_project(sample_input)
        print("\n--- Project Prediction Results ---")
        print(f"Project Size: {sample_input['project_size']} LOC")
        print(f"Predicted Effort: {results['effort']} Person-Months")
        print(f"Predicted Cost: ₹ {results['cost_inr']}")
        print(f"Predicted Schedule Risk: {results['risk']}")
    except Exception as e:
        print(f"Prediction Error: {e}")
