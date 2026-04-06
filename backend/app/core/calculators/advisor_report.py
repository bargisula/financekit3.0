from app.schemas import (
    AdvisorReport, ReportSection, FinancialMetrics, InsuranceGapAnalysis,
    RetirementAnalysis, EducationAnalysis, FinancialReportRequest
)
from datetime import datetime
from typing import List, Optional, Dict

def generate_report(
    client_name: str,
    metrics: FinancialMetrics,
    retirement: Optional[RetirementAnalysis] = None,
    insurance: Optional[InsuranceGapAnalysis] = None,
    education_list: List[EducationAnalysis] = [],
    disability: Optional[Dict] = None,
    medical: Optional[Dict] = None,
    accident: Optional[Dict] = None,
    liquid_assets: float = 0,       # ← 新增
    monthly_expenses: float = 0,    # ← 新增
    current_retirement_savings: float = 0,  # ← 新增
) -> AdvisorReport:
    """
    根據七層優先邏輯生成理專建議報告 (REPORT-01)
    1. 緊急備用金
    2. 意外險保障
    3. 醫療保障
    4. 失能保障
    5. 壽險責任
    6. 子女教育
    7. 退休金規劃
    """
    sections = []
    total_score = 0
    score_count = 0

    # --- 1. 緊急備用金 (Emergency Fund) ---
    emergency_status = "success" if metrics.liquidity_ratio >= 1.5 else "warning"
    if metrics.liquidity_ratio < 1.0:
        emergency_status = "danger"
    
    emergency_suggestions = []
    if metrics.liquidity_ratio < 1.5:
        emergency_suggestions.append("建議優先建立 3-6 個月的固定支出作為緊急預備金。")
    
    required_emergency = monthly_expenses * 6
    sections.append(ReportSection(
        category="financial",
        title="第一層：緊急備用金水位",
        status=emergency_status,
        content=f"目前流動性比率為 {metrics.liquidity_ratio:.1f}。理想值應大於 1.5 (即 6 個月支出)。",
        suggestions=emergency_suggestions or ["儲備水位安全，足以應對突發性的現金流中斷。"],
        current_value=round(liquid_assets, 0),
        required_value=round(required_emergency, 0),
        gap_value=round(max(0, required_emergency - liquid_assets), 0),
        unit="元",
    ))
    total_score += min(100, metrics.liquidity_ratio * 60)
    score_count += 1

    # --- 2. 意外險保障 (Accident) ---
    if accident:
        acc_status = "success" if accident.get("is_secure", False) else "warning"
        sections.append(ReportSection(
            category="insurance",
            title="第二層：基礎意外風險防護",
            status=acc_status,
            content=f"意外身故缺口：{accident.get('death_gap', 0):,.0f}，意外失能缺口：{accident.get('disability_gap', 0):,.0f}。",
            suggestions=["意外險保費低廉，建議利用高槓桿特性補足基本保障。"] if not accident.get("is_secure") else ["意外防護完整。"],
            current_value=None,
            required_value=None,
            gap_value=round(accident.get('death_gap', 0) + accident.get('disability_gap', 0), 0),
            unit="元",
        ))
        if accident.get("is_secure"): total_score += 100
        score_count += 1
    else:
        sections.append(ReportSection(
            category="insurance",
            title="第二層：基礎意外風險防護",
            status="warning",
            content="尚未填寫意外險保障資料。",
            suggestions=["請至「保險缺口分析」頁面填寫意外險資料，以評估保障是否足夠。"]
        ))

    # --- 3. 醫療保障 (Medical) ---
    if medical:
        med_status = "success" if medical.get("is_secure", False) else "warning"
        sections.append(ReportSection(
            category="insurance",
            title="第三層：醫療實支與重大傷病",
            status=med_status,
            content=f"醫療實支缺口：{medical.get('annual_gap', 0):,.0f}，重大傷病一次金缺口：{medical.get('cancer_gap', 0):,.0f}。",
            suggestions=["建議補強實支實付以支應二代健保自費項目。"] if not medical.get("is_secure") else ["醫療防護穩健。"],
            current_value=None,
            required_value=None,
            gap_value=round(medical.get('annual_gap', 0) + medical.get('cancer_gap', 0), 0),
            unit="元",
        ))
        if medical.get("is_secure"): total_score += 100
        score_count += 1
    else:
        sections.append(ReportSection(
            category="insurance",
            title="第三層：醫療實支與重大傷病",
            status="warning",
            content="尚未填寫醫療保障資料。",
            suggestions=["請至「保險缺口分析」頁面填寫醫療實支與癌症保障資料。"]
        ))

    # --- 4. 失能保障 (Disability) ---
    if disability:
        dis_status = "success" if disability.get("is_secure", False) else "warning"
        sections.append(ReportSection(
            category="insurance",
            title="第四層：長期失能照護規劃",
            status=dis_status,
            content=f"每月失能補償缺口：{disability.get('gap_monthly', 0):,.0f}。預估總缺口達 {disability.get('gap_total', 0):,.0f}。",
            suggestions=["失能風險對家庭財務衝擊最大，建議評估定期失能扶助險。"] if not disability.get("is_secure") else ["失能照護規劃完善。"],
            current_value=None,
            required_value=None,
            gap_value=round(disability.get('gap_total', 0), 0),
            unit="元",
        ))
        if disability.get("is_secure"): total_score += 100
        score_count += 1
    else:
        sections.append(ReportSection(
            category="insurance",
            title="第四層：長期失能照護規劃",
            status="warning",
            content="尚未填寫失能保障資料。",
            suggestions=["失能是壯年期最易被低估的風險，請至「保險缺口分析」填寫失能保障試算。"]
        ))

    # --- 5. 壽險責任 (Life) ---
    if insurance:
        ins_status = "success" if insurance.is_secure else "warning"
        sections.append(ReportSection(
            category="insurance",
            title="第五層：家庭責任與壽險保障",
            status=ins_status,
            content=f"目前家庭總責任額度 {insurance.total_needs:,.0f}，尚有 {insurance.gap:,.0f} 的壽險缺口。",
            suggestions=[f"建議透過定期壽險補足 {insurance.gap:,.0f} 的保障缺口。"] if insurance.gap > 0 else ["已建立足夠的財務防火牆。"],
            current_value=round(insurance.total_resources, 0),
            required_value=round(insurance.total_needs, 0),
            gap_value=round(max(0, insurance.gap), 0),
            unit="元",
        ))
        total_score += min(100, (insurance.total_resources / insurance.total_needs * 100)) if insurance.total_needs > 0 else 100
        score_count += 1
    else:
        sections.append(ReportSection(
            category="insurance",
            title="第五層：家庭責任與壽險保障",
            status="warning",
            content="尚未填寫壽險保障資料。",
            suggestions=["若有撫養責任（房貸、子女、父母），請至「保險缺口分析」填寫壽險需求試算。"]
        ))

    # --- 6. 子女教育 (Education) ---
    if education_list:
        total_monthly_edu = sum(e.monthly_savings_needed for e in education_list)
        total_current_edu = sum(getattr(e, 'current_savings', 0) for e in education_list)
        edu_status = "success" if all(e.is_achievable for e in education_list) else "warning"
        sections.append(ReportSection(
            category="education",
            title="第六層：子女教育基金累積",
            status=edu_status,
            content=f"共計 {len(education_list)} 位子女規劃。每月需存入 {total_monthly_edu:,.0f}。",
            suggestions=["目標可達成，請持續維持定額投入。"] if edu_status == "success" else ["建議微調投資組合或增加每月投入金額。"],
            current_value=round(total_current_edu, 0),
            required_value=None,   # 教育總目標金額複雜，此處不顯示
            gap_value=round(total_monthly_edu, 0),
            unit="元/月",
        ))
        total_score += 100 if edu_status == "success" else 50
        score_count += 1
    else:
        sections.append(ReportSection(
            category="education",
            title="第六層：子女教育基金累積",
            status="warning",
            content="尚未建立子女教育規劃。",
            suggestions=["若有子女教育需求，請至「子女教育規劃」頁面設定目標並儲存。"]
        ))

    # --- 7. 退休金規劃 (Retirement) ---
    if retirement:
        ret_status = "success" if retirement.gap_total <= 0 else "warning"
        if retirement.gap_total > retirement.required_fund_at_retirement * 0.5:
            ret_status = "danger"
        sections.append(ReportSection(
            category="retirement",
            title="第七層：終身退休金與富足計畫",
            status=ret_status,
            content=f"退休金總需求 {retirement.required_fund_at_retirement:,.0f}。預估所得替代率為 {retirement.replacement_rate:.1f}%。",
            suggestions=[f"每月需存入 {retirement.monthly_savings_needed:,.0f} 以填補退休金缺口。"] if retirement.gap_total > 0 else ["退休路徑清晰，請繼續保持。"],
            current_value=round(current_retirement_savings, 0),
            required_value=round(retirement.required_fund_at_retirement, 0),
            gap_value=round(max(0, retirement.gap_total), 0),
            unit="元",
        ))
        ret_score = 100 - (retirement.gap_total / retirement.required_fund_at_retirement * 100) if retirement.required_fund_at_retirement > 0 else 100
        total_score += min(100, max(0, ret_score))
        score_count += 1
    else:
        sections.append(ReportSection(
            category="retirement",
            title="第七層：終身退休金與富足計畫",
            status="warning",
            content="尚未建立退休金規劃。",
            suggestions=["請至「退休金規劃」頁面設定退休目標，以計算每月需存入金額。"]
        ))

    # 總結與評分
    avg_score = int(total_score / score_count) if score_count > 0 else 0
    
    summary = f"您的財務規劃健康度評分為 {avg_score} 分。根據七層優先邏輯分析，"
    if avg_score >= 85:
        summary += "您的財務金字塔非常穩健，各項風險防護與目標規劃均在正軌上。"
    elif avg_score >= 65:
        summary += "您的基礎防護尚可，但中長期的教育或退休規劃仍有優化空間。"
    else:
        summary += "您的基礎風險防護(第一至四層)存在顯著缺口，建議優先補足緊急預備金與意外/醫療保障。"

    return AdvisorReport(
        client_name=client_name,
        generated_at=datetime.now().isoformat(),
        overall_health_score=avg_score,
        summary=summary,
        sections=sections
    )
