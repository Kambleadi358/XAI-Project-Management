"""
Explainable AI for Software Project Management - Explainability Module
Provides project-specific explanations for regression and classification models.
"""

import numpy as np

def explain_regression(model, feature_names, input_vector):
    """
    Calculates the contribution of each feature to a specific regression prediction.
    Logic: feature_value * coefficient
    """
    # Local contribution = feature value * model coefficient
    contributions = input_vector * model.coef_
    
    # Pair feature names with their local contributions
    feat_contrib_pairs = []
    for i, name in enumerate(feature_names):
        feat_contrib_pairs.append({
            "feature": name,
            "contribution": float(contributions[i])
        })
    
    # Sort by magnitude (absolute value) to find most influential factors
    ranked_contributions = sorted(feat_contrib_pairs, key=lambda x: abs(x['contribution']), reverse=True)
    
    return ranked_contributions[:5] # Return top 5 drivers

def explain_classification(model, feature_names):
    """
    Provides global feature importance for the Decision Tree model.
    """
    importances = model.feature_importances_
    
    feat_importance_pairs = []
    for i, name in enumerate(feature_names):
        feat_importance_pairs.append({
            "feature": name,
            "importance": float(importances[i])
        })
        
    # Sort by importance
    ranked_importance = sorted(feat_importance_pairs, key=lambda x: x['importance'], reverse=True)
    
    return [item for item in ranked_importance if item['importance'] > 0]

def generate_project_explanation(input_data, predictions, regression_explanation, risk_importance):
    """
    Synthesizes a human-readable explanation based on predictions and model logic.
    """
    risk_level = predictions['risk']
    
    # Extract top positive driver for effort
    top_effort_driver = regression_explanation[0]
    driver_name = top_effort_driver['feature'].replace('_', ' ').capitalize()
    
    explanation = f"The system predicts a **{risk_level}** schedule risk. "
    
    # Add risk intuition
    if risk_level == 'High':
        explanation += "This is primarily driven by high requirement volatility or strict constraints. "
    elif risk_level == 'Low':
        explanation += "This is categorized as low risk due to manageable volatility and clear requirements. "
    else:
        explanation += "The project shows moderate stability but requires monitoring. "

    # Add effort intuition
    explanation += f"The estimated effort is largely influenced by **{driver_name}**."
    
    if top_effort_driver['contribution'] > 0:
        explanation += f" Specifically, the current project configuration for {driver_name} adds significantly to complexity."
    else:
        explanation += f" Interestingly, the project configuration for {driver_name} helps in reducing the overall effort requirements."

    return explanation

if __name__ == "__main__":
    # Integration Test
    from prediction import predict_project, load_inference_artifacts
    
    sample_input = {
        "project_size": 80000,
        "team_size": 5,
        "team_experience": 2,
        "requirement_clarity": "Low",
        "requirement_volatility": 40,
        "development_methodology": "Waterfall",
        "schedule_constraint": "High"
    }
    
    artifacts = load_inference_artifacts()
    preds = predict_project(sample_input, artifacts)
    
    # Generate Regression Explanation (for Effort)
    reg_explanation = explain_regression(
        artifacts['effort_model'], 
        artifacts['feature_names'], 
        preds['processed_input']
    )
    
    # Generate Risk Explanation (Importance)
    risk_exp = explain_classification(artifacts['risk_model'], artifacts['feature_names'])
    
    # Final Summary
    summary = generate_project_explanation(sample_input, preds, reg_explanation, risk_exp)
    
    print("\n--- Model Explainability Test ---")
    print(f"Effort Prediction: {preds['effort']} PM")
    print("\nTop Factors influencing Effort:")
    for item in reg_explanation:
        direction = "INCREASES" if item['contribution'] > 0 else "DECREASES"
        print(f"- {item['feature']:<30}: {direction} effort by {abs(item['contribution']):.2f} units")
        
    print("\nGenerated Human Explanation:")
    print(summary)
