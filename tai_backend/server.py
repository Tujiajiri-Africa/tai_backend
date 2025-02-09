from fastapi import FastAPI # type: ignore
import uvicorn # type: ignore
from dotenv import load_dotenv
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware # type: ignore
from tai_backend.chain import create_graph
from tai_backend.chat_input_types import ChatInputType 
from langserve import add_routes # type: ignore
from fastapi.middleware.trustedhost import TrustedHostMiddleware

load_dotenv()

origins = [
    "http://localhost",
    "http://localhost:3000",
    "https://tai-ai.ajirapay.finance",
    "*.ajirapay.finance"
]

app = FastAPI(
    title="TaiAi Backend",
    version="1.0.0",
    description="Tai AI backend server using Langchain's Runnable interface"
)

#app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*.yourdomain.com"])
#from fastapi_limiter import FastAPILimiter
#from fastapi_limiter.depends import RateLimiter
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

graph = create_graph()
    
runnable = graph.with_types(input_type=ChatInputType, output_type=dict)
    
add_routes(app, runnable, path="/api/chat", playground_type="chat")
    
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
    
def start() -> None:
    print("Starting server...")
    uvicorn.run(app, host='127.0.0.1', port=8000)
    
if __name__ == "__main__":
    start()