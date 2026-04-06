from fastapi import APIRouter, HTTPException
from app.schemas import FinancialReportRequest, FinancialMetrics
from app.core.calculators import financial_core

router = APIRouter(prefix="/financials", tags=["Financial Analysis"])

@router.post("/analyze", response_model=FinancialMetrics)
def analyze_financials(data: FinancialReportRequest):
    """
    接收資產、負債、收入與支出數據，返回財務分析指標。
    """
    try:
        metrics = financial_core.calculate_financial_metrics(
            data.assets, data.liabilities, data.income, data.expenses
        )
        return metrics
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
