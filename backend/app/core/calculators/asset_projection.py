import math
from typing import List
from app.schemas import AssetProjectionRequest, AssetProjectionResponse, AssetYearData

def calculate_asset_projection(data: AssetProjectionRequest) -> AssetProjectionResponse:
    timeline = []
    # 追蹤各資產每年餘額
    balances = [a.current_value for a in data.assets]
    total_principal = sum(a.current_value for a in data.assets)

    for yr in range(1, data.years + 1):
        year_values = []
        for i, asset in enumerate(data.assets):
            r = asset.annual_return_rate / 100
            # 本年成長：上年餘額 × (1+r) + 每月加碼 × 12 × (1+r/2)（簡化複利）
            new_balance = balances[i] * (1 + r) + asset.monthly_addition * 12 * (1 + r / 2)
            balances[i] = new_balance
            year_values.append((asset.asset_type, new_balance))

        total_value = sum(v for _, v in year_values)
        by_type: dict = {}
        for atype, val in year_values:
            by_type[atype] = by_type.get(atype, 0) + val

        timeline.append(AssetYearData(
            year=yr,
            total_value=round(total_value, 0),
            by_type={k: round(v, 0) for k, v in by_type.items()}
        ))

    final_total = 0 if len(balances) == 0 else sum(balances)
    
    # total_principal 計算：初始本金 + 每月加碼 * 12 * 年數
    init_principal = sum(a.current_value for a in data.assets)
    added_principal = sum(a.monthly_addition * 12 * data.years for a in data.assets)
    total_principal = init_principal + added_principal

    return AssetProjectionResponse(
        final_total=round(final_total, 0),
        total_principal=round(total_principal, 0),
        total_return=round(final_total - total_principal, 0),
        timeline=timeline
    )
