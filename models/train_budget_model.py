import pandas as pd
import numpy as np
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error

def train_model():
    data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'event_budgets_dataset.csv')
    model_path = os.path.join(os.path.dirname(__file__), 'budget_model.pkl')
    
    if not os.path.exists(data_path):
        print(f"Error: Dataset not found at {data_path}. Please run generate_synthetic_data.py first.")
        return

    print("Loading data...")
    df = pd.read_csv(data_path)
    
    # Features (X) and Targets (y)
    X = df[['event_type', 'city', 'total_budget']]
    
    # We want to predict the individual costs
    # Note: For miscellaneous, we can assume it's whatever budget is left over, or we can predict it.
    # In generate_synthetic_data.py we didn't explicitly create a miscellaneous_cost, but we can infer it
    # Total budget = venue + catering + decor + photo + misc
    df['miscellaneous_cost'] = df['total_budget'] - (df['venue_cost'] + df['catering_cost'] + df['decor_cost'] + df['photography_cost'])
    
    y = df[['venue_cost', 'catering_cost', 'decor_cost', 'photography_cost', 'miscellaneous_cost']]
    
    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Create preprocessing steps
    # One-hot encode categorical variables, pass through numerical variables
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore'), ['event_type', 'city']),
            ('num', 'passthrough', ['total_budget'])
        ])
    
    # Create the pipeline with a multi-output regressor
    model = Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', MultiOutputRegressor(RandomForestRegressor(n_estimators=100, random_state=42)))
    ])
    
    print("Training model...")
    model.fit(X_train, y_train)
    
    print("Evaluating model...")
    y_pred = model.predict(X_test)
    
    # Calculate MAE for each target
    target_names = y.columns
    for i, target in enumerate(target_names):
        mae = mean_absolute_error(y_test.iloc[:, i], y_pred[:, i])
        print(f"MAE for {target}: Rs. {mae:,.2f}")
        
    # Save the model
    joblib.dump(model, model_path)
    print(f"Model successfully trained and saved to {model_path}")

if __name__ == "__main__":
    train_model()
