from supabase import Client, create_client
from tai_backend.core.config import settings
import bcrypt
import secrets

class DatabaseService:
    def __init__(self):
        self.client: Client = create_client(
            supabase_key=settings.SUPABASE_KEY,
            supabase_url=settings.SUPABASE_URL
        )
        
    def log_api_request(
        self,
        api_key_id: str,
        endpoint: str,
        method: str,
        status_code: str,
        request_timestamp: int,
        response_time_ms: int,
        client_ip: str = None,
        error_message: str = None
    ):
        data = {
            "api_key_id": api_key_id,
            "endpoint": endpoint,
            "method": method,
            "status_code": status_code,
            "request_timestamp": request_timestamp,
            "response_time_ms": response_time_ms,
            "client_ip": client_ip,
            "error_message": error_message
        }
        
        self.client.table("api_requests").insert(data).execute()
        
    def get_api_key(self, api_key: str) -> dict | None:
        response = self.client.table("ApiKey").select("*").eq("api_key", api_key).execute()
        return response.data[0] if response.data else None
    
    async def generate_api_key(
        self,
        user_id: str,
        name: str=None,
        project_id: str=None,
        environment: str="prod",
        description: str = None,
    ) -> tuple[str, str]:
            
        prefix = "prod" if environment == "prod" else "test"
        plaintext_key = prefix + secrets.token_hex(16)
            
        hashed_key = bcrypt.hashpw(plaintext_key.encode(), bcrypt.gensalt()).decode()
            
        data = {
            "user_id": user_id,
            "key": hashed_key,
            "name": name,
            "project_id": project_id,
            "expires_at": None,
            "description": description
        }
            
        response = self.client.table("ApiKey").insert(data).execute()
            
        if response.data and len(response.data) > 0:
            return plaintext_key, response.data[0]["id"]
        raise Exception("Failed to store API key")    
