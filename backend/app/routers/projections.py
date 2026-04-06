from fastapi import APIRouter, HTTPException
from app.schemas import ProjectionParams, ProjectionResponse
from app.core.calculators import wealth_projection

router = APIRouter(prefix="/projections", tags=["Wealth Projections"])

@router.post("/calculate", response_model=ProjectionResponse)
def get_wealth_projection(params: ProjectionParams):
    """
    根據投資報酬率、儲蓄與退休設定，計算長期財富增長趨勢。
    """
    try:
        result = wealth_projection.calculate_wealth_projection(params)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
