import os

from fastapi import FastAPI

APP_NAME = "DevOps Demo API"
APP_VERSION = "1.0.0"

app = FastAPI(title=APP_NAME, version=APP_VERSION)


@app.get("/")
def welcome():
    return {
        "message": "Welcome to DevOps Demo API",
        "version": APP_VERSION,
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/info")
def info():
    return {
        "application": APP_NAME,
        "version": APP_VERSION,
        "environment": os.getenv("APP_ENVIRONMENT", "development"),
    }
