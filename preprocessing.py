import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
import joblib
import os

def preprocess_data(csv_path='project_data.csv'):
    """
    Loads data, handles encoding, scaling, and splits into train/test sets.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Input data not found at {csv_path}")
    
    df = pd.read_csv(csv_path)
    
    # Define features and targets
    # Targets: effort (regression), cost (regression), schedule_risk (classification)
    X = df.drop(['effort', 'cost', 'schedule_risk'], axis=1)
    y_effort = df['effort']
    y_cost = df['cost']
    y_risk = df['schedule_risk']
    
    # Identify numerical and categorical features
    numerical_features = ['project_size', 'team_size', 'team_experience', 'requirement_volatility']
    categorical_features = ['requirement_clarity', 'development_methodology', 'schedule_constraint']
    
    # Preprocessing pipelines
    numerical_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])
    
    categorical_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='constant', fill_value='missing')),
        ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
    ])
    
    # Combine transformers
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', numerical_transformer, numerical_features),
            ('cat', categorical_transformer, categorical_features)
        ]
    )
    
    # Split the data
    # Note: We split X once, and we'll use the same split for all targets (assuming same indices)
    X_train_raw, X_test_raw, y_effort_train, y_effort_test = train_test_split(
        X, y_effort, test_size=0.2, random_state=42
    )
    
    # Splitting for other targets using same indices
    _, _, y_cost_train, y_cost_test = train_test_split(X, y_cost, test_size=0.2, random_state=42)
    _, _, y_risk_train, y_risk_test = train_test_split(X, y_risk, test_size=0.2, random_state=42)
    
    # Fit and transform
    X_train = preprocessor.fit_transform(X_train_raw)
    X_test = preprocessor.transform(X_test_raw)
    
    # Get feature names after one-hot encoding for explainability later
    cat_feature_names = preprocessor.named_transformers_['cat'].named_steps['onehot'].get_feature_names_out(categorical_features)
    feature_names = numerical_features + list(cat_feature_names)
    
    # Save the preprocessor and feature names
    os.makedirs('models', exist_ok=True)
    joblib.dump(preprocessor, 'models/preprocessor.joblib')
    joblib.dump(feature_names, 'models/feature_names.joblib')
    
    print("Preprocessing complete.")
    print(f"X_train shape: {X_train.shape}")
    print(f"Feature names: {feature_names}")
    
    return {
        'X_train': X_train,
        'X_test': X_test,
        'y_effort_train': y_effort_train,
        'y_effort_test': y_effort_test,
        'y_cost_train': y_cost_train,
        'y_cost_test': y_cost_test,
        'y_risk_train': y_risk_train,
        'y_risk_test': y_risk_test,
        'feature_names': feature_names
    }

if __name__ == "__main__":
    # If project_data.csv doesn't exist, we should inform user but here we assume it's created by data_generation.py
    try:
        data_bundles = preprocess_data()
        print("Preprocessed data successfully and saved preprocessor to models/preprocessor.joblib")
    except Exception as e:
        print(f"Error during preprocessing: {e}")
