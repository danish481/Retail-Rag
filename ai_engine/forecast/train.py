import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from prophet import Prophet
from prophet.serialize import model_to_json

# Define paths
DATA_DIR = "data/structured"
MODEL_DIR = "ai_engine/forecast/models"
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

def generate_training_data():
    """Simulates a clean SQL export of daily total sales from 2024-2025"""
    print("Pulling historical structured data...")
    dates = pd.date_range(start='2024-01-01', end='2025-12-31', freq='D')
    revenue = []

    for date in dates:
        base_sales = 5000
        
        # Apply Mumbai Seasonality (Matching the RAG PDFs)
        month = date.month
        if month in [6, 7]: # Monsoon
            mult = 0.6
        elif month in [11, 12, 1, 2]: # Wedding Season
            mult = 1.8
        elif month in [4, 5]: # Summer
            mult = 0.8
        else:
            mult = 1.0
            
        # Add massive spikes for Ganesh Chaturthi (Sept) and Diwali (Oct/Nov)
        if (date.year == 2024 and date.month == 9 and 7 <= date.day <= 17) or \
           (date.year == 2025 and date.month == 8 and date.day >= 27) or \
           (date.year == 2025 and date.month == 9 and date.day <= 6):
            mult = 3.5  # Ganesh Chaturthi
            
        if (date.year == 2024 and date.month == 11 and 1 <= date.day <= 5) or \
           (date.year == 2025 and date.month == 10 and 18 <= date.day <= 23):
            mult = 3.5  # Diwali
            
        # Weekend boost
        if date.weekday() >= 5:
            mult *= 1.25

        # Add noise
        daily_noise = np.random.uniform(0.9, 1.1)
        daily_revenue = int(base_sales * mult * daily_noise)
        revenue.append(daily_revenue)

    # Prophet REQUIRES columns to be named exactly 'ds' (datestamp) and 'y' (target)
    df = pd.DataFrame({'ds': dates, 'y': revenue})
    df.to_csv(os.path.join(DATA_DIR, 'historical_sales.csv'), index=False)
    return df

def train_prophet_model(df):
    print("Building Custom Mumbai Holiday Calendar...")
    # This is the secret weapon for retail forecasting
    mumbai_holidays = pd.DataFrame({
      'holiday': 'ganesh_chaturthi',
      'ds': pd.to_datetime(['2024-09-07', '2024-09-17', '2025-08-27', '2025-09-06']),
      'lower_window': -7, # Start ramping up 7 days before
      'upper_window': 0,
    })
    
    diwali = pd.DataFrame({
      'holiday': 'diwali',
      'ds': pd.to_datetime(['2024-11-01', '2025-10-21']),
      'lower_window': -10,
      'upper_window': 2,
    })
    
    all_holidays = pd.concat((mumbai_holidays, diwali))

    print("Training Facebook Prophet Engine...")
    # Initialize the model with the holidays
    model = Prophet(holidays=all_holidays, yearly_seasonality=True, weekly_seasonality=True)
    
    # Fit the mathematical model to our data
    model.fit(df)
    
    # Save the trained model to disk so our API can use it instantly
    model_path = os.path.join(MODEL_DIR, 'sales_forecast_model.json')
    with open(model_path, 'w') as fout:
        fout.write(model_to_json(model))
        
    print(f"Success! Forecasting model trained and saved to '{model_path}'")
    
    return model

if __name__ == "__main__":
    print("=== Phase 3: Time-Series Forecasting ===")
    df = generate_training_data()
    trained_model = train_prophet_model(df)