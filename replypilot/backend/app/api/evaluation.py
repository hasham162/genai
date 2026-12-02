"""Evaluation and metrics API endpoints."""

from fastapi import APIRouter, HTTPException
from app.models.schemas import EvaluationMetrics
from app.services.evaluation_service import EvaluationService

router = APIRouter()


@router.get("/evaluation/metrics", response_model=EvaluationMetrics)
async def get_evaluation_metrics():
    """Get evaluation metrics from the test dataset."""
    try:
        service = EvaluationService()
        metrics = await service.run_evaluation()
        return metrics
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/evaluation/run")
async def run_evaluation():
    """Run full evaluation suite."""
    try:
        service = EvaluationService()
        results = await service.run_evaluation()
        return {
            "success": True,
            "metrics": results,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
