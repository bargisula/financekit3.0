import math

def calculate_fv(rate: float, nper: int, pmt: float, pv: float, end_of_period: bool = True) -> float:
    """
    計算終值 (Future Value)
    rate: 每期利率 (例如 0.05)
    nper: 總期數
    pmt: 每期投入金額 (負值代表支出)
    pv: 現值 (負值代表初始投入)
    end_of_period: True 為期末投入 (Ordinary Annuity), False 為期初投入 (Annuity Due)
    """
    if rate == 0:
        return -(pv + pmt * nper)
    
    when = 0 if end_of_period else 1
    
    # 標準 FV 公式: fv = -pv*(1+r)**n - pmt*(1+r*when)/r * ((1+r)**n - 1)
    fv = -pv * math.pow(1 + rate, nper) - pmt * (1 + rate * when) / rate * (math.pow(1 + rate, nper) - 1)
    return fv

def calculate_pv(rate: float, nper: int, pmt: float, fv: float, end_of_period: bool = True) -> float:
    """
    計算現值 (Present Value)
    """
    if rate == 0:
        return -(fv + pmt * nper)
    
    when = 0 if end_of_period else 1
    
    # 標準 PV 公式: pv = (-fv - pmt*(1+r*when)/r * ((1+r)**n - 1)) / (1+r)**n
    pv = (-fv - pmt * (1 + rate * when) / rate * (math.pow(1 + rate, nper) - 1)) / math.pow(1 + rate, nper)
    return pv

def calculate_pmt(rate: float, nper: int, pv: float, fv: float, end_of_period: bool = True) -> float:
    """
    計算每期應投入金額 (Payment)
    """
    if rate == 0:
        return -(fv + pv) / nper
    
    when = 0 if end_of_period else 1
    
    # 標準 PMT 公式: pmt = (-fv - pv*(1+r)**n) / ((1+r*when)/rate * ((1+r)**n - 1))
    pmt = (-fv - pv * math.pow(1 + rate, nper)) / ((1 + rate * when) / rate * (math.pow(1 + rate, nper) - 1))
    return pmt
