from app.schemas import FinancialAssets, FinancialLiabilities, FinancialIncome, FinancialExpenses, FinancialMetrics

def calculate_financial_metrics(
    assets: FinancialAssets,
    liabilities: FinancialLiabilities,
    income: FinancialIncome,
    expenses: FinancialExpenses
) -> FinancialMetrics:
    # 1. 計算總資產與總負債
    total_assets = sum([
        assets.cash_savings, assets.stocks, assets.mutual_funds,
        assets.bonds, assets.real_estate, assets.insurance_cash_value,
        assets.retirement_accounts, assets.other_assets
    ])
    
    total_liabilities = sum([
        liabilities.mortgage, liabilities.car_loan, liabilities.credit_card_debt,
        liabilities.student_loan, liabilities.personal_loan, liabilities.other_debt
    ])
    
    # 2. 淨值
    net_worth = total_assets - total_liabilities
    
    # 3. 負債比率
    debt_to_asset_ratio = (total_liabilities / total_assets * 100) if total_assets > 0 else 0
    
    # 4. 流動比率 (考慮變現折扣: 股票8折, 基金9折)
    liquid_assets = (
        assets.cash_savings +
        assets.stocks * 0.8 +
        assets.mutual_funds * 0.9 +
        assets.bonds * 0.95
    )
    # 短期負債以信用卡債與個人信貸估算
    short_term_debt = liabilities.credit_card_debt + liabilities.personal_loan
    liquidity_ratio = (liquid_assets / short_term_debt) if short_term_debt > 0 else 100.0 # 無短期負債視為極度安全
    
    # 5. 收支計算 (月度)
    total_monthly_income = (
        income.monthly_salary +
        (income.bonus_annual / 12.0) +
        income.spouse_income +
        income.investment_income +
        income.rental_income +
        income.other_income
    )
    
    total_monthly_expenses = sum([
        expenses.housing, expenses.food, expenses.transportation,
        expenses.entertainment, expenses.insurance, expenses.education,
        expenses.healthcare, expenses.other_expenses
    ])
    
    monthly_surplus = total_monthly_income - total_monthly_expenses
    
    # 6. 儲蓄率
    savings_rate = (monthly_surplus / total_monthly_income * 100) if total_monthly_income > 0 else 0
    
    # 7. 財務自由度 (被動收入 / 總支出)
    passive_income = income.investment_income + income.rental_income
    financial_freedom_ratio = (passive_income / total_monthly_expenses * 100) if total_monthly_expenses > 0 else 0
    
    return FinancialMetrics(
        total_assets=round(total_assets, 2),
        total_liabilities=round(total_liabilities, 2),
        net_worth=round(net_worth, 2),
        debt_to_asset_ratio=round(debt_to_asset_ratio, 2),
        liquidity_ratio=round(liquidity_ratio, 2),
        savings_rate=round(savings_rate, 2),
        monthly_surplus=round(monthly_surplus, 2),
        financial_freedom_ratio=round(financial_freedom_ratio, 2)
    )
