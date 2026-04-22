"""
Explainable AI for Software Project Management - Model Training Module
This module implements training for effort, cost, and schedule risk models
using interpretable algorithms (Linear Regression and Decision Trees).
"""

import os
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import mean_absolute_error, mean_squared_error, accuracy_score, confusion_matrix
from preprocessing import preprocess_data

def train_effort_model(X_train, y_train):
    """
    Trains a Linear Regression model for effort estimation.
    Linear models are inherently interpretable through their coefficients.
    """
    model = LinearRegression()
    model.fit(X_train, y_train)
    return model

def train_cost_model(X_train, y_train):
    """
    Trains a Linear Regression model for cost forecasting.
    """
    model = LinearRegression()
    model.fit(X_train, y_train)
    return model

def train_risk_model(X_train, y_train):
    """
    Trains a Decision Tree Classifier for schedule risk prediction.
    The depth is restricted to 4 levels to maintain a human-readable decision structure.
    """
    model = DecisionTreeClassifier(max_depth=4, random_state=42)
    model.fit(X_train, y_train)
    return model

def evaluate_regression(model, X_test, y_test, model_name):
    """
    Computes performance metrics for regression models (MAE and RMSE).
    """
    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    
    print(f"\n--- {model_name} Evaluation ---")
    print(f"Mean Absolute Error (MAE): {mae:.2f}")
    print(f"Root Mean Squared Error (RMSE): {rmse:.2f}")
    return mae, rmse

def evaluate_classification(model, X_test, y_test):
    """
    Computes performance metrics for classification models (Accuracy and Confusion Matrix).
    """
    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)
    cm = confusion_matrix(y_test, predictions, labels=model.classes_)
    
    print(f"\n--- Schedule Risk Prediction Evaluation ---")
    print(f"Accuracy Score: {accuracy:.4f}")
    print("Confusion Matrix:")
    print(pd.DataFrame(cm, index=model.classes_, columns=model.classes_))
    return accuracy, cm

def display_interpretability(model, feature_names, model_type="regression"):
    """
    Prints the logic learned by the model for academic demonstration.
    For regression: Shows coefficients (impact weights).
    For classification (DT): Shows feature importance scores.
    """
    print(f"\n[Interpretability Output - {model_type.capitalize()}]")
    if model_type == "regression":
        coef_dict = dict(zip(feature_names, model.coef_))
        sorted_coef = sorted(coef_dict.items(), key=lambda x: abs(x[1]), reverse=True)
        print(f"{'Feature':<35} | {'Coefficient (Weight)':<20}")
        print("-" * 60)
        for feature, coef in sorted_coef:
            print(f"{feature:<35} | {coef:>20.4f}")
    else:
        importance_dict = dict(zip(feature_names, model.feature_importances_))
        sorted_importance = sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
        print(f"{'Feature':<35} | {'Importance Score':<20}")
        print("-" * 60)
        for feature, importance in sorted_importance:
            print(f"{feature:<35} | {importance:>20.4f}")

if __name__ == "__main__":
    # 1. Load Data
    print("Initiating data loading and preprocessing...")
    try:
        data = preprocess_data('project_data.csv')
        feature_names = joblib.load('models/feature_names.joblib')
    except Exception as e:
        print(f"Error loading data: {e}")
        exit(1)

    X_train, X_test = data['X_train'], data['X_test']

    # 2. Train Models
    print("Training project management models...")
    effort_model = train_effort_model(X_train, data['y_effort_train'])
    cost_model = train_cost_model(X_train, data['y_cost_train'])
    risk_model = train_risk_model(X_train, data['y_risk_train'])

    # 3. Evaluate Each Model
    evaluate_regression(effort_model, X_test, data['y_effort_test'], "Effort Model")
    evaluate_regression(cost_model, X_test, data['y_cost_test'], "Cost Model")
    evaluate_classification(risk_model, X_test, data['y_risk_test'])

    # 4. Print Interpretability Outputs
    print("\n" + "="*60)
    print("MODEL INTERPRETABILITY ANALYSIS")
    print("="*60)
    
    print("\nLogic for Effort Estimation (Coefficients):")
    display_interpretability(effort_model, feature_names, "regression")
    
    print("\nLogic for Schedule Risk Classification (Feature Importance):")
    display_interpretability(risk_model, feature_names, "classification")

    # 5. Save Models
    print("\nPersisting models to 'models/' directory...")
    os.makedirs('models', exist_ok=True)
    joblib.dump(effort_model, 'models/effort_model.joblib')
    joblib.dump(cost_model, 'models/cost_model.joblib')
    joblib.dump(risk_model, 'models/risk_model.joblib')

    print("\nModel training and persistence completed successfully.")
