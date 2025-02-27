from fastapi import APIRouter, Depends, HTTPException, Request
from tai_backend.core.api_auth import verify_api_key
from tai_backend.models.schema import NewApiKeyRequest, NewApiKeyResponse
from tai_backend.services.database.database_service import DatabaseService

router = APIRouter(prefix="/keys", tags=["keys"])
db_service = DatabaseService()

@router.post("/", response_model=NewApiKeyResponse)
async def create_key(
    request: NewApiKeyRequest
):
    try:
        plaintext_key, id = await db_service.generate_api_key(
        description=request.description,
        environment=request.environment,
        name=request.name,
        project_id=request.project_id,
        user_id=request.user_id
    )
    
        return NewApiKeyResponse(plaintext_key=plaintext_key, id=id)
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Key not created")
