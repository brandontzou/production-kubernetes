from fastapi import FastAPI
from src.housing_predict import app as housing_app

app = FastAPI()
app.mount("/lab", housing_app)