from fastapi import APIRouter
from app.schemas.math_schemas import ClassifyRequest, ClassifyResponse, SolveRequest, SolveResponse
from app.services.math_service import math_service

router = APIRouter(prefix="/math", tags=["Math"])


@router.post("/classify", response_model=ClassifyResponse)
def classify_question(request: ClassifyRequest):
    return math_service.classify(request.question)


@router.post("/solve", response_model=SolveResponse)
def solve_question(request: SolveRequest):
    return math_service.solve(request)
