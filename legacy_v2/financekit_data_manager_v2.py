# financekit_data_manager_v2.py - FinanceKit 2.0 統一數據管理器
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
import streamlit as st

class FinanceKitDataManager:
    """FinanceKit 2.0 統一數據管理器"""
    
    def __init__(self, data_file="financekit_data.json"):
        self.data_file = data_file
        self.data = self._load_data()
    
    def _load_data(self) -> Dict[str, Any]:
        """載入數據文件"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return self._get_default_structure()
        return self._get_default_structure()
    
    def _save_data(self):
        """保存數據到文件"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except IOError as e:
            st.error(f"無法保存數據: {e}")
    
    def _get_default_structure(self) -> Dict[str, Any]:
        """獲取默認數據結構"""
        return {
            "basic_info": {
                "name": "",
                "age": 30,
                "gender": "男性",
                "marital_status": "單身",
                "occupation": "",
                "education": "大學",
                "family_members": 1,
                "dependents": 0,
                "elderly_dependents": 0,
                "children": 0,
                "risk_tolerance": "中等",
                "created_date": datetime.now().isoformat(),
                "updated_date": datetime.now().isoformat()
            },
            "income": {
                "monthly_salary": 0,
                "annual_salary": 0,
                "bonus_annual": 0,
                "spouse_income": 0,
                "investment_income": 0,
                "rental_income": 0,
                "other_income": 0,
                "updated_date": datetime.now().isoformat()
            },
            "expenses": {
                "housing": 0,
                "food": 0,
                "transportation": 0,
                "entertainment": 0,
                "insurance": 0,
                "education": 0,
                "healthcare": 0,
                "other_expenses": 0,
                "updated_date": datetime.now().isoformat()
            },
            "assets": {
                "cash_savings": 0,
                "stocks": 0,
                "mutual_funds": 0,
                "bonds": 0,
                "real_estate": 0,
                "insurance_cash_value": 0,
                "retirement_accounts": 0,
                "other_assets": 0,
                "updated_date": datetime.now().isoformat()
            },
            "liabilities": {
                "mortgage": 0,
                "car_loan": 0,
                "credit_card_debt": 0,
                "student_loan": 0,
                "personal_loan": 0,
                "other_debt": 0,
                "updated_date": datetime.now().isoformat()
            },
            "real_estate_info": {
                "own_house": False,
                "house_assessment_value": 0,
                "house_size": 0.0,
                "house_type": "",
                "updated_date": datetime.now().isoformat()
            },
            "vehicle_info": {
                "own_car": False,
                "engine_cc": 0,
                "car_age": 0,
                "motorcycle_count_150": 0,
                "motorcycle_count_250": 0,
                "motorcycle_count_above": 0,
                "updated_date": datetime.now().isoformat()
            },
            "goals": {
                "emergency_fund_months": 6,
                "retirement_age": 65,
                "updated_date": datetime.now().isoformat()
            },
            "emergency_fund": {},
            "housing_plan": {},
            "insurance_planning": {},
            "retirement_planning": {},
            "education_planning": {},
            "tax_planning": {},
            "investment_planning": {}
        }
    
    def get_section(self, section_name: str) -> Dict[str, Any]:
        """獲取特定區塊的數據"""
        return self.data.get(section_name, {})
    
    def update_section(self, section_name: str, data: Dict[str, Any]):
        """更新特定區塊的數據"""
        if section_name not in self.data:
            self.data[section_name] = {}
        
        # 添加更新時間戳
        data["updated_date"] = datetime.now().isoformat()
        
        # 更新數據
        self.data[section_name].update(data)
        self._save_data()
    
    def get_all_data(self) -> Dict[str, Any]:
        """獲取所有數據"""
        return self.data
    
    def reset_section(self, section_name: str):
        """重置特定區塊數據"""
        default_data = self._get_default_structure()
        if section_name in default_data:
            self.data[section_name] = default_data[section_name]
            self._save_data()
    
    def reset_all_data(self):
        """重置所有數據"""
        self.data = self._get_default_structure()
        self._save_data()
    
    def export_data(self) -> str:
        """導出數據為 JSON 字符串"""
        return json.dumps(self.data, ensure_ascii=False, indent=2)
    
    def import_data(self, json_data: str) -> bool:
        """導入 JSON 數據"""
        try:
            imported_data = json.loads(json_data)
            # 驗證數據結構
            if isinstance(imported_data, dict):
                self.data = imported_data
                self._save_data()
                return True
            return False
        except json.JSONDecodeError:
            return False

# 全局數據管理器實例
_data_manager = None

def get_data_manager() -> FinanceKitDataManager:
    """獲取數據管理器實例（單例模式）"""
    global _data_manager
    if _data_manager is None:
        _data_manager = FinanceKitDataManager()
    return _data_manager

def check_data_completeness(dm: FinanceKitDataManager) -> bool:
    """檢查基本數據是否完整"""
    basic_info = dm.get_section("basic_info")
    income = dm.get_section("income")
    
    # 檢查關鍵字段
    if not basic_info.get("name"):
        return False
    
    if basic_info.get("age", 0) < 18:
        return False
    
    if income.get("monthly_salary", 0) <= 0:
        return False
    
    return True

def show_data_status(dm: FinanceKitDataManager):
    """在側邊欄顯示數據狀態"""
    st.write("**📊 數據狀態**")
    
    # 基本資料完整度
    is_complete = check_data_completeness(dm)
    
    if is_complete:
        st.success("✅ 基本資料完整")
    else:
        st.warning("⚠️ 基本資料不完整")
    
    # 各區塊數據狀態
    sections = [
        ("basic_info", "基本資料"),
        ("income", "收入資料"),
        ("expenses", "支出資料"),
        ("assets", "資產資料"),
        ("liabilities", "負債資料")
    ]
    
    for section_key, section_name in sections:
        section_data = dm.get_section(section_key)
        if section_data and any(v for k, v in section_data.items() if k != "updated_date"):
            st.write(f"• {section_name}: ✓")
        else:
            st.write(f"• {section_name}: ○")
    
    # 最後更新時間
    basic_info = dm.get_section("basic_info")
    if basic_info.get("updated_date"):
        try:
            last_update = datetime.fromisoformat(basic_info["updated_date"])
            st.caption(f"最後更新: {last_update.strftime('%Y-%m-%d %H:%M')}")
        except:
            st.caption("最後更新: 未知")

def calculate_financial_summary(dm: FinanceKitDataManager) -> Dict[str, float]:
    """計算財務摘要"""
    assets = dm.get_section("assets")
    liabilities = dm.get_section("liabilities")
    income = dm.get_section("income")
    expenses = dm.get_section("expenses")
    
    # 計算總資產
    total_assets = sum(v for k, v in assets.items() if k != "updated_date" and isinstance(v, (int, float)))
    
    # 計算總負債
    total_liabilities = sum(v for k, v in liabilities.items() if k != "updated_date" and isinstance(v, (int, float)))
    
    # 計算淨資產
    net_worth = total_assets - total_liabilities
    
    # 計算月收入
    monthly_income = sum(v for k, v in income.items() if k not in ["updated_date", "annual_salary", "bonus_annual"] and isinstance(v, (int, float)))
    
    # 計算月支出
    monthly_expenses = sum(v for k, v in expenses.items() if k != "updated_date" and isinstance(v, (int, float)))
    
    # 計算月結餘
    monthly_surplus = monthly_income - monthly_expenses
    
    # 計算儲蓄率
    savings_rate = (monthly_surplus / monthly_income * 100) if monthly_income > 0 else 0
    
    return {
        "total_assets": total_assets,
        "total_liabilities": total_liabilities,
        "net_worth": net_worth,
        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
        "monthly_surplus": monthly_surplus,
        "savings_rate": savings_rate
    }