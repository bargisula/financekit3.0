from pydantic import BaseModel
from typing import Optional

class TvmRequest(BaseModel):
    rate: float
    nper: int
    pmt: float = 0
    pv: float = 0
    fv: float = 0
    end_of_period: bool = True
