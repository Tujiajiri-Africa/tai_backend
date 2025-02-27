from fastapi import HTTPException, Depends
from fastapi.security import APIKeyHeader
from tai_backend.services.database.database_service import DatabaseService
import bcrypt

api_key_header = APIKeyHeader(name="Authorization")
db_service = DatabaseService()

async def verify_api_key(api_key: str = Depends(api_key_header)):
    if not api_key.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authoration format")
    
    key = api_key.split(" ")[1]
    stored_key = await db_service.get_api_key(key)

    if not api_key:
        raise HTTPException(status_code=404, detail="Missing API key")
    
    if not stored_key["is-active"]:
        raise HTTPException(status_code=401, detail="Invalid or inactive API Key")
    
    #verify provided key matches the hashed key in db
    if not bcrypt.checkpw(key.encode(), stored_key['api_key'].encode()):
        raise HTTPException(status_code=401, detail="API Key mismatch")
    
    return stored_key