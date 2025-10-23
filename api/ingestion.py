"""
CSV ingestion endpoints
"""
import os
from typing import List, Optional
from fastapi import APIRouter, Request, UploadFile, File, HTTPException
from pydantic import BaseModel

from services.data_engine import DataEngine


class IngestResponse(BaseModel):
    dataset: str
    row_count: int
    columns: List[str]
    detected_money_cols: List[str]
    date_cols: List[str]
    profile: dict


class DatasetInfo(BaseModel):
    name: str
    row_count: int
    last_modified: str
    columns: List[str]


router = APIRouter()


@router.post("/ingest", response_model=IngestResponse)
async def ingest_csv(
    request: Request,
    file: UploadFile = File(...),
    dataset_name: Optional[str] = None
):
    """Ingest a CSV file and create a dataset"""
    try:
        data_engine: DataEngine = request.app.state.data_engine
        
        # Use filename if dataset_name not provided
        if not dataset_name:
            dataset_name = os.path.splitext(file.filename)[0]
        
        # Read file content
        content = await file.read()
        
        # Ingest the CSV
        result = await data_engine.ingest_csv(
            content=content,
            filename=file.filename,
            dataset_name=dataset_name
        )
        
        return IngestResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/datasets", response_model=List[DatasetInfo])
async def list_datasets(request: Request):
    """List all available datasets"""
    try:
        data_engine: DataEngine = request.app.state.data_engine
        datasets = await data_engine.list_datasets()
        return [DatasetInfo(**dataset) for dataset in datasets]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


