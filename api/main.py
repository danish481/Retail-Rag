import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from prophet.serialize import model_from_json

# Add the root directory to the system path so we can import our AI engines
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ai_engine.rag.generate import get_rag_chain

# Initialize the API
app = FastAPI(
    title="Tiara Nexus API",
    description="The core AI engine for Tiara Matching Center inventory and forecasting.",
    version="1.0"
)

# Global variables to hold our models in memory
rag_chain = None
forecast_model = None
MODEL_PATH = "ai_engine/forecast/models/sales_forecast_model.json"

@app.on_event("startup")
def load_models():
    """Loads the heavy AI models into RAM only once when the server starts."""
    global rag_chain, forecast_model
    
    print("Booting up RAG Engine...")
    try:
        rag_chain = get_rag_chain()
        print(" -> RAG Engine Online.")
    except Exception as e:
        print(f" -> ERROR loading RAG: {e}")
    
    print("Booting up Prophet Forecasting Engine...")
    if os.path.exists(MODEL_PATH):
        with open(MODEL_PATH, 'r') as fin:
            forecast_model = model_from_json(fin.read())
        print(" -> Forecasting Engine Online.")
    else:
        print(" -> WARNING: Prophet model not found. Run train.py first.")

# --- Request Data Models ---
class ChatRequest(BaseModel):
    question: str

class ForecastRequest(BaseModel):
    days_ahead: int = 30

# --- API Endpoints ---
@app.get("/")
def health_check():
    return {"status": "Nexus API is online and running perfectly."}

@app.post("/chat")
def chat_with_rag(request: ChatRequest):
    if not rag_chain:
        raise HTTPException(status_code=500, detail="RAG engine offline.")
    
    try:
        response = rag_chain.invoke({"input": request.question})
        return {"question": request.question, "answer": response["answer"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/forecast")
def get_forecast(request: ForecastRequest):
    if not forecast_model:
        raise HTTPException(status_code=500, detail="Prophet model offline.")
    
    try:
        # Create a dataframe for the future dates
        future = forecast_model.make_future_dataframe(periods=request.days_ahead)
        forecast = forecast_model.predict(future)
        
        # Extract just the future predictions
        future_forecast = forecast.tail(request.days_ahead)[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
        
        # Format nicely for the frontend
        results = []
        for _, row in future_forecast.iterrows():
            results.append({
                "date": row['ds'].strftime('%Y-%m-%d'),
                "predicted_sales": max(0, int(row['yhat'])), # Can't have negative sales
                "pessimistic_estimate": max(0, int(row['yhat_lower'])),
                "optimistic_estimate": max(0, int(row['yhat_upper']))
            })
            
        return {
            "days_predicted": request.days_ahead,
            "forecast": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))