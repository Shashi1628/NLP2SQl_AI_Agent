# api/query.py
"""
Query endpoints for financial analysis
"""
from typing import Optional, List, Dict, Any, Literal
from fastapi import APIRouter, Request, HTTPException, status
from pydantic import BaseModel, Field

from services.agent import FinancialAgent


# ---------- Pydantic models ----------

class ChartConfig(BaseModel):
    kind: Literal["line", "bar", "area", "scatter"] = "bar"
    x: str
    y: str
    groupby: Optional[str] = None


class QuerySettings(BaseModel):
    currency: str = "USD"
    timezone: str = "America/New_York"
    pii_masking: Literal["none", "last4", "hash"] = "none"


class QueryRequest(BaseModel):
    dataset: str
    question: str
    role_mode: Literal["analyst", "exec"] = "analyst"
    max_rows: int = 5000
    chart: Optional[ChartConfig] = None
    settings: QuerySettings = Field(default_factory=QuerySettings)


class ValidationResult(BaseModel):
    name: str
    passed: bool
    detail: str


class QueryResponse(BaseModel):
    answer_text: str
    sql: str
    preview: List[Dict[str, Any]]
    row_count: int
    validations: List[ValidationResult]
    confidence: float
    timing_ms: int
    assets: Dict[str, str]            # e.g., {"chart_png": "<base64>", "result_csv_path": "..."}
    explain: Dict[str, List[str]]     # {"tables": [...], "columns": [...]}


# ---------- Router & endpoint ----------

router = APIRouter(prefix="/api")


@router.post("/ask", response_model=QueryResponse)
async def ask_question(request: Request, query_req: QueryRequest):
    """
    Process a natural-language financial question against an ingested dataset.
    Ensures Pydantic request models are converted to dicts before passing to the agent.
    """
    try:
        agent: FinancialAgent = request.app.state.agent

        # Normalize Pydantic models -> dicts for downstream code
        settings_dict: Dict[str, Any] = query_req.settings.model_dump(exclude_none=True)
        chart_dict: Optional[Dict[str, Any]] = (
            query_req.chart.model_dump(exclude_none=True) if query_req.chart else None
        )

        result: Dict[str, Any] = await agent.process_query(
            dataset=query_req.dataset,
            question=query_req.question,
            role_mode=query_req.role_mode,
            max_rows=query_req.max_rows,
            chart_config=chart_dict,
            settings=settings_dict,
        )

        # Ensure the response matches the schema (and get validation for free)
        return QueryResponse(**result)

    except HTTPException:
        # Pass through explicit HTTP errors unchanged
        raise
    except Exception as e:
        # Wrap unexpected errors so clients get a clean message
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Execution failed: {e}",
        )
