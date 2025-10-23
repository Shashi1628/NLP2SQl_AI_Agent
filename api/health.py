"""
Health check endpoints
"""
from fastapi import APIRouter, Request
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    version: str
    model_available: bool
    data_engine_ready: bool


router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check(request: Request):
    """Health check endpoint"""
    try:
        model_available = hasattr(request.app.state, 'model_runtime')
        data_engine_ready = hasattr(request.app.state, 'data_engine')
        
        return HealthResponse(
            status="healthy",
            version="1.0.0",
            model_available=model_available,
            data_engine_ready=data_engine_ready
        )
    except Exception as e:
        return HealthResponse(
            status="unhealthy",
            version="1.0.0",
            model_available=False,
            data_engine_ready=False
        )


