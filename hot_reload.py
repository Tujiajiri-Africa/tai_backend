from fastapi import FastAPI # type: ignore
import uvicorn # type: ignore
from dotenv import load_dotenv
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware # type: ignore

load_dotenv()

origins = [
    "http://localhost",
    "http://localhost:3000",
]

app = FastAPI(
    title="TaiAi Backend",
    version="1.0.0",
    description="Tai AI backend server using Langchain's Runnable interface"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
        "status": "Active",
        "version": "1.0.0",
}
    
def start():
    print("Starting server...")
    uvicorn.run(app, host='127.0.0.1', port=8000)