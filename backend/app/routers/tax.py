from fastapi import APIRouter, HTTPException
from app.schemas import TaxReportRequest, TaxReportResponse
from app.core.calculators.tax_optimizer import calculate_tax_optimization

router = APIRouter(tags=["Tax Optimization"])

@router.post("/", response_model=TaxReportResponse)
def get_tax_optimization(data: TaxReportRequest):
    """
    接收各項資產與收入數據，計算台灣綜合所得稅、不動產稅與車輛稅負。
    """
    try:
        result = calculate_tax_optimization(data)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
