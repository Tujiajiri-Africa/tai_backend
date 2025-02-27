from supabase import Client, create_client
from tai_backend.core.config import settings
import bcrypt
import secrets
import uuid
from fastapi import HTTPException
import logging

logger = logging.getLogger(__name__)

class DatabaseService:
    def __init__(self):
        self.client: Client = create_client(
            supabase_url=settings.SUPABASE_BACKEND_URL,
            supabase_key=settings.SUPABASE_SECRET_KEY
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
        response = self.client.table("ApiKey").select("*").eq("key", api_key).execute()
        return response.data[0] if response.data else None
    
    async def generate_api_key(
        self,
        user_id: str,
        name: str=None,
        project_id: str=None,
        environment: str="prod",
        description: str = None,
    ) -> tuple[str, str]:
            
        prefix = "prod_" if environment == "prod" else "test_"
        plaintext_key = prefix + secrets.token_hex(16)
            
        hashed_key = bcrypt.hashpw(plaintext_key.encode(), bcrypt.gensalt()).decode()
        
        is_valid_user = self.client.table("User").select("clerkId").eq("clerkId", user_id).execute()
        
        #logger.info(f"User Check for user id {user_id}: {is_valid_user.data}")

        if not is_valid_user.data or len(is_valid_user.data) == 0:
            raise HTTPException(status_code=401, detail="Unauthorized")
        
        is_valid_user_project = self.client.table("DeveloperProject").select("*").eq("id", project_id).eq("userId", user_id).execute()
        
        # logger.info(f"Project check for {project_id} and user {user_id}: {is_valid_user_project.data}")

        if not is_valid_user_project.data or len(is_valid_user_project.data) == 0:
            raise HTTPException(status_code=400, detail="Project not found for this user request.")
                
        data = {
            "id": str(uuid.uuid4()),
            "userId": user_id,
            "key": hashed_key,
            "name": name,
            "projectId": project_id,
            "expiresAt": None,
            "description": description,
        }
            
        response = self.client.table("ApiKey").insert(data).execute()
            
        if response.data and len(response.data) > 0:
            return plaintext_key, response.data[0]["id"]
        raise Exception("Failed to create API key")    
