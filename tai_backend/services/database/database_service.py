from supabase import Client, create_client
from tai_backend.core.config import settings
import bcrypt
import secrets
import base64
import hashlib
import hmac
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
        id: str,
        user_id: str,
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
            "id": id,
            "api_key_id": api_key_id,
            "endpoint": endpoint,
            "method": method,
            "status_code": status_code,
            "request_timestamp": request_timestamp,
            "response_time_ms": response_time_ms,
            "client_ip": client_ip,
            "error_message": error_message,
            "user_id": user_id
        }
        
        self.client.table("ApiRequest").insert(data).execute()
        
    async def get_api_key(self, api_key: str) -> dict | None:
        response = self.client.table("ApiKey").select("*").eq("key", api_key).execute()
        return response.data[0] if response.data else None
    
    async def generate_api_key(
        self,
        user_id: str,
        name: str = None,
        project_id: str = None,
        environment: str = "prod",
        description: str = None,
    ) -> tuple[str, str]:
        """
        Generate a secure API key with HMAC signature
        Returns: (plaintext_key, keyid)
        """
        prefix = "prod_" if environment == "prod" else "test_"
        
        random_bytes = secrets.token_bytes(32)  # 256 bits of entropy
        timestamp = secrets.token_hex(4)  # 8 characters
        signing_secret = secrets.token_bytes(16) 
        
        key_raw = f"{prefix}{timestamp}{base64.urlsafe_b64encode(random_bytes).decode('utf-8').rstrip('=')}"
        signature = hmac.new(
            signing_secret,
            key_raw.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()[:16]
        
        plaintext_key = f"{key_raw}.{signature}"
        
        hashed_key = bcrypt.hashpw(
            plaintext_key.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')
        
        stored_signing_secret = base64.urlsafe_b64encode(signing_secret).decode('utf-8')
        
        is_valid_user = self.client.table("User").select("clerkId").eq("clerkId", user_id).execute()
        
        if not is_valid_user.data or len(is_valid_user.data) == 0:
            raise HTTPException(status_code=401, detail="Unauthorized")
        
        is_valid_user_project = self.client.table("DeveloperProject")\
            .select("*")\
            .eq("id", project_id)\
            .eq("userId", user_id)\
            .execute()
        
        if not is_valid_user_project.data or len(is_valid_user_project.data) == 0:
            raise HTTPException(status_code=400, detail="Project not found for this user request.")
        
        data = {
            "id": str(uuid.uuid4()),
            "userId": user_id,
            "key": hashed_key,
            "signing_secret": stored_signing_secret, 
            "name": name,
            "project_id": project_id,
            "expiresAt": None,
            "description": description,
            "environment": environment,
            "identifier": timestamp,
        }
        
        response = self.client.table("ApiKey").insert(data).execute()
        
        if response.data and len(response.data) > 0:
            return plaintext_key, response.data[0]["id"]
        raise Exception("Failed to create API key") 

    async def get_api_key_by_identifier(self, identifier, environment):
        """Get API key by its identifier and environment"""
        result = self.client.table("ApiKey")\
            .select("*")\
            .eq("identifier", identifier)\
            .eq("environment", environment)\
            .execute()
        
        return result.data[0] if result.data and len(result.data) > 0 else None  
