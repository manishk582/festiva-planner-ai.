import os
import joblib
import pandas as pd
from pydantic import BaseModel

class BudgetPredictionRequest(BaseModel):
    event_type: str
    total_budget: float
    city: str

class BudgetPredictionResponse(BaseModel):
    venue_cost: float
    catering_cost: float
    decor_cost: float
    photography_cost: float
    miscellaneous_cost: float

# Load the model once when the module is imported
model_path = os.path.join(os.path.dirname(__file__), 'budget_model.pkl')
try:
    if os.path.exists(model_path):
        budget_model = joblib.load(model_path)
    else:
        budget_model = None
except Exception as e:
    print(f"Failed to load model: {e}")
    budget_model = None

def predict_budget_allocation(request: BudgetPredictionRequest) -> BudgetPredictionResponse:
    if budget_model is not None:
        # Create a DataFrame for the prediction
        input_data = pd.DataFrame([{
            'event_type': request.event_type,
            'city': request.city,
            'total_budget': request.total_budget
        }])
        
        # Predict using the loaded model
        # The model returns a 2D array: [[venue, catering, decor, photo, misc]]
        predictions = budget_model.predict(input_data)[0]
        
        # Ensure non-negative predictions (just in case)
        predictions = [max(0, p) for p in predictions]
        
        # Optional: Normalize the predictions to exactly match the total budget
        total_pred = sum(predictions)
        if total_pred > 0:
            predictions = [(p / total_pred) * request.total_budget for p in predictions]
        
        return BudgetPredictionResponse(
            venue_cost=round(predictions[0], 2),
            catering_cost=round(predictions[1], 2),
            decor_cost=round(predictions[2], 2),
            photography_cost=round(predictions[3], 2),
            miscellaneous_cost=round(predictions[4], 2)
        )
    else:
        # Fallback to heuristics if model is not trained/found
        venue = request.total_budget * 0.40
        catering = request.total_budget * 0.30
        decor = request.total_budget * 0.15
        photo = request.total_budget * 0.10
        misc = request.total_budget * 0.05
        
        return BudgetPredictionResponse(
            venue_cost=venue,
            catering_cost=catering,
            decor_cost=decor,
            photography_cost=photo,
            miscellaneous_cost=misc
        )
