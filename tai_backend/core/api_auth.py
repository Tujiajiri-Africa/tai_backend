from fastapi import HTTPException, Depends
from fastapi.security import APIKeyHeader
from tai_backend.services.database.database_service import DatabaseService
import bcrypt
import secrets
import base64
import hashlib
import hmac

api_key_header = APIKeyHeader(name="Authorization")
db_service = DatabaseService()

async def verify_api_key(api_key: str = Depends(api_key_header)):
    if not api_key.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authoration format")
    
    key = api_key.split(" ")[1]
    
    stored_key = await db_service.get_api_key(key)

    if not api_key:
        raise HTTPException(status_code=404, detail="Missing API key")
    
    if not stored_key["signing_secret"]:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    
    #verify provided key matches the hashed key in db
    if not bcrypt.checkpw(key.encode(), stored_key['key'].encode()):
        raise HTTPException(status_code=401, detail="API Key mismatch")
    
    return stored_key

async def securely_verify_api_key(api_key: str = Depends(api_key_header)):
    """
    Verify an API key provided in the Authorization header
    Returns the stored key data if valid
    """
    # Check Bearer format
    if not api_key.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization format")
    
    # Extract the actual key
    key = api_key.split(" ")[1]
    
    stored_key = await db_service.get_api_key(key)
    
    if not stored_key:
        raise HTTPException(status_code=404, detail="Missing API key")
    
    if not stored_key.get("is_active", False):
        raise HTTPException(status_code=401, detail="Invalid API Key")
    
    try:
        # Split the provided key into body and signature
        key_body, provided_signature = key.rsplit('.', 1)
        
        # Get stored values
        stored_hashed_key = stored_key["key"]  # bcrypt hashed key
        stored_signing_secret = stored_key["signing_secret"]  # base64 encoded
        
        # Decode the signing secret
        signing_secret = base64.urlsafe_b64decode(stored_signing_secret)
        
        # Verify HMAC signature 
        calculated_signature = hmac.new(
            signing_secret,
            key_body.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()[:16]
        
        if not hmac.compare_digest(calculated_signature, provided_signature):
            raise HTTPException(status_code=401, detail="Invalid API key signature")
        
        # Verify the full key against the stored bcrypt hash
        if not bcrypt.checkpw(
            key.encode('utf-8'),
            stored_hashed_key.encode('utf-8')
        ):
            raise HTTPException(status_code=401, detail="API Key mismatch")
        
        return stored_key
        
    except ValueError as e:
        raise HTTPException(status_code=401, detail=f"Invalid key format: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"API key verification failed: {str(e)}")

async def verify_api_key_from_request(api_key: str = Depends(api_key_header)):
    """Verify an API key provided in the Authorization header"""
    # Check Bearer format
    if not api_key.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization format")

    # Extract the actual key
    key = api_key.split(" ")[1]
    
    try:
        # Determine environment and extract identifier
        if key.startswith("prod_"):
            environment = "prod"
            prefix_len = 5  # length of "prod_"
        elif key.startswith("test_"):
            environment = "test"
            prefix_len = 5  # length of "test_"
        else:
            raise HTTPException(status_code=401, detail="Invalid key format")
        
        # Extract timestamp (first 8 characters after prefix)
        identifier = key[prefix_len:prefix_len+8]
        
        # Get the API key record by identifier
        stored_key = await db_service.get_api_key_by_identifier(identifier, environment)
        
        if not stored_key:
            raise HTTPException(status_code=404, detail="Missing API key")
        
        if not stored_key.get("is_active", True):  # Default to True if not present
            raise HTTPException(status_code=401, detail="API key is inactive")
        
        try:
            # Split the provided key into body and signature
            key_body, provided_signature = key.rsplit('.', 1)
            
            # Verify HMAC signature
            signing_secret = base64.urlsafe_b64decode(stored_key["signing_secret"])
            calculated_signature = hmac.new(
                signing_secret,
                key_body.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()[:16]
            
            if not hmac.compare_digest(calculated_signature, provided_signature):
                raise HTTPException(status_code=401, detail="Invalid API key signature")
            
            # Verify the full key against the stored bcrypt hash
            if not bcrypt.checkpw(
                key.encode('utf-8'),
                stored_key["key"].encode('utf-8')
            ):
                raise HTTPException(status_code=401, detail="API Key mismatch")
            
            return stored_key
            
        except ValueError as e:
            raise HTTPException(status_code=401, detail=f"Invalid key format: {str(e)}")
        
    except Exception as e:
        print(f"API key verification error: {str(e)}")
        raise HTTPException(status_code=401, detail=f"API key verification failed: {str(e)}")