from fastapi import FastAPI
import uvicorn
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

app = FastAPI(
    title="Tai Backend",
    version="1.0.0",
    description="Tai AI backend server"
)

@app.get("/")
def home():
    return {
        "status": "Active",
        "date": datetime.now()
}

@app.get("/health")
def health():
    return {
        "status": "Active"
    }
    
def start():
    print("Starting server...")
    uvicorn.run(app, host='127.0.0.1', port=8000)