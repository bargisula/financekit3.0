from fastapi import APIRouter, HTTPException
from app.core.calculators import tvm
from app.schemas import TvmRequest, AssetProjectionRequest, AssetProjectionResponse
from app.core.calculators.asset_projection import calculate_asset_projection

router = APIRouter(prefix="/tools", tags=["Financial Tools"])

@router.post("/calculate/fv")
def calculate_fv_api(data: TvmRequest):
    result = tvm.calculate_fv(data.rate, data.nper, data.pmt, data.pv, data.end_of_period)
    return {"future_value": round(result, 2)}

@router.post("/calculate/pv")
def calculate_pv_api(data: TvmRequest):
    result = tvm.calculate_pv(data.rate, data.nper, data.pmt, data.fv, data.end_of_period)
    return {"present_value": round(result, 2)}

@router.post("/calculate/pmt")
def calculate_pmt_api(data: TvmRequest):
    result = tvm.calculate_pmt(data.rate, data.nper, data.pv, data.fv, data.end_of_period)
    return {"payment": round(result, 2)}

@router.post("/asset-projection", response_model=AssetProjectionResponse)
def project_assets(data: AssetProjectionRequest):
    try:
        return calculate_asset_projection(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
