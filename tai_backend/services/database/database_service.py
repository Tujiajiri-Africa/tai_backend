from supabase import Client, create_client
from tai_backend.core.config import settings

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
        response = self.client.table("api_keys").select("*").eq("api_key", api_key).execute()
        return response.data[0] if response.data else None