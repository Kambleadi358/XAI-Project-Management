import pandas as pd
import numpy as np
import os

def generate_synthetic_dataset(num_samples=1200, random_seed=42):
    """
    Generates a synthetic dataset for software project management.
    """
    np.random.seed(random_seed)
    
    # 1. Input Features
    # project_size (1000 to 100000 LOC)
    project_size = np.random.randint(1000, 100000, num_samples)
    project_size = project_size / 1000
    
    # team_size (2 to 20)
    team_size = np.random.randint(2, 20, num_samples)
    
    # team_experience (0 to 10 years)
    team_experience = np.random.uniform(0, 10, num_samples)
    
    # requirement_clarity (Low/Medium/High)
    clarity_options = ['Low', 'Medium', 'High']
    requirement_clarity = np.random.choice(clarity_options, num_samples, p=[0.25, 0.5, 0.25])
    
    # requirement_volatility (0% to 50%)
    requirement_volatility = np.random.uniform(0, 50, num_samples)
    
    # development_methodology (Agile/Waterfall/Hybrid)
    method_options = ['Agile', 'Waterfall', 'Hybrid']
    development_methodology = np.random.choice(method_options, num_samples, p=[0.5, 0.25, 0.25])
    
    # schedule_constraint (Low/Medium/High)
    constraint_options = ['Low', 'Medium', 'High']
    schedule_constraint = np.random.choice(constraint_options, num_samples, p=[0.3, 0.4, 0.3])

    # 2. Target Variables Logic
    
    # Normalizing and log-scaling project size to reflect realistic non-linear effort growth.
    # We divide by 1000 to keep scales manageable and apply log to simulate decreasing marginal effort.
    project_size_kloc = project_size # Already scaled above (Part 2)
    project_size_log = np.log1p(project_size_kloc)
    
    # Effort (Person-Months)
    # Base effort now grows logarithmically with size
    base_effort = 10.0 * project_size_log
    
    # Experience factor: 0 years -> +20% effort, 10 years -> -20% effort
    exp_factor = 1.2 - (team_experience / 25.0) 
    
    # Clarity factor: Low -> 1.3, Medium -> 1.0, High -> 0.8
    clarity_map = {'Low': 1.3, 'Medium': 1.0, 'High': 0.8}
    clarity_factor = np.array([clarity_map[c] for c in requirement_clarity])
    
    # Volatility factor: 50% volatility -> +50% effort
    volatility_factor = 1.0 + (requirement_volatility / 100.0)
    
    # Methodology factor: Agile -> 0.9, Waterfall -> 1.1, Hybrid -> 1.0
    method_map = {'Agile': 0.9, 'Waterfall': 1.1, 'Hybrid': 1.0}
    method_factor = np.array([method_map[m] for m in development_methodology])

    effort = base_effort * exp_factor * clarity_factor * volatility_factor * method_factor
    # Add random noise
    effort = effort * np.random.normal(1.0, 0.05, num_samples)
    
    # Requirement: Limit effort range between 1 to 50 person-months
    effort = np.clip(effort, 1.0, 50.0)

    # Cost (INR)
    # Cost_INR = Effort * 80,000 (Average developer monthly cost)
    cost_per_person_month = 80000
    cost = effort * cost_per_person_month
    
    # Requirement: Add cost cap at ₹5 Crore (50,000,000)
    cost = np.minimum(cost, 50000000)
    
    # Schedule Risk (Low/Medium/High)
    risk_score = (requirement_volatility / 50.0) * 0.4 + \
                 (np.array([1.0 if c == 'High' else 0.5 if c == 'Medium' else 0.0 for c in schedule_constraint])) * 0.3 + \
                 (np.array([1.0 if c == 'Low' else 0.4 if c == 'Medium' else 0.0 for c in requirement_clarity])) * 0.3
    
    risk_score = risk_score + np.random.normal(0, 0.1, num_samples)
    
    schedule_risk = []
    for r in risk_score:
        if r < 0.35:
            schedule_risk.append('Low')
        elif r < 0.65:
            schedule_risk.append('Medium')
        else:
            schedule_risk.append('High')

    # Create DataFrame
    df = pd.DataFrame({
        'project_size': project_size,
        'team_size': team_size,
        'team_experience': team_experience,
        'requirement_clarity': requirement_clarity,
        'requirement_volatility': requirement_volatility,
        'development_methodology': development_methodology,
        'schedule_constraint': schedule_constraint,
        'effort': effort,
        'cost': cost,
        'schedule_risk': schedule_risk
    })
    
    return df

if __name__ == "__main__":
    dataset_path = 'project_data.csv'
    df = generate_synthetic_dataset(1500)
    df.to_csv(dataset_path, index=False)
    print(f"Dataset generated with {len(df)} samples at {dataset_path}")
    print("\nFirst 5 rows:")
    print(df.head())
    print("\nRisk distribution:")
    print(df['schedule_risk'].value_counts())
