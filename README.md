# CarHub AI

CarHub AI is an AI-powered car platform that provides five main services:

1. Car Price Prediction using XGBoost.
2. Smart Seller Assistant.
3. Car Comparison using TOPSIS.
4. Car Recommendation System using filtering and weighted scoring.
5. Similar Cars Recommendation using K-Nearest Neighbors (KNN).

## Project Structure

- artifacts/: Trained models and preprocessing files.
- backend/: FastAPI application and services.
- notebooks/: Model development and experiments.
- requirements.txt: Required Python packages.

## Installation

1. Clone or download the project.
2. Create a virtual environment:

   python -m venv .venv

3. Activate it:

   .venv\Scripts\activate

4. Install dependencies:

   pip install -r requirements.txt

## Run the API

From the backend directory:

   cd backend
   uvicorn app.main:app --host 127.0.0.1 --port 8003

## API Documentation

Open:

http://127.0.0.1:8003/docs

## Run the Frontend

From the project root:

   cd frontend
   npm install
   npm run dev

Open:

http://localhost:5173

## Build the Frontend

   npm run build
