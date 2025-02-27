from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SUPABASE_URL: str
    SUPABASE_KEY: str
    OPENAI_API_KEY: str
    DATABASE_URL: str
    V2_OPENAI_API_KEY: str
    DEEPSEEK_API_KEY: str
    GOOGLE_API_KEY: str
    TAVILY_API_KEY: str
    TWITTER_API_KEY: str
    TWITTER_API_SECRET: str
    TWITTER_ACCESS_TOKEN: str
    TWITTER_ACCESS_TOKEN_SECRET: str
    BEARER: str
    BINANCE_API_KEY: str
    BINANCE_API_SECRET: str
    GROG_API_KEY: str
    LANGCHAIN_TRACING: bool
    LANGCHAIN_ENDPOINT:str
    LANGCHAIN_API_KEY: str
    LANGCHAIN_PROJECT:str
    MORALIS_API_KEY:str
    XAI_API_KEY: str
    SUPABASE_BACKEND_URL: str
    SUPABASE_SECRET_KEY: str
    
    class Config:
        env_file = ".env"

settings = Settings()