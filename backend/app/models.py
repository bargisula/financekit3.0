from sqlalchemy import Column, Integer, String, JSON, DateTime, Float, ForeignKey
from sqlalchemy.sql import func
from .database import Base

class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    
    # 儲存客戶的財務結構 (Assets, Liabilities, etc.)
    financial_data = Column(JSON, nullable=True)
    
    # 儲存客戶的規劃參數 (Retirement, Education, Insurance)
    retirement_plan = Column(JSON, nullable=True)
    education_plan = Column(JSON, nullable=True)
    insurance_plan = Column(JSON, nullable=True)
    
    # 儲存 TVM、資產增值、稅務試算參數
    tvm_plan      = Column(JSON, nullable=True)
    asset_plan    = Column(JSON, nullable=True)
    tax_plan      = Column(JSON, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class ClientEducationGoal(Base):
    __tablename__ = "client_education_goals"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    child_name = Column(String, default="孩子")
    current_age = Column(Integer, default=0)
    start_college_age = Column(Integer, default=18)
    years_in_college = Column(Integer, default=4)
    annual_cost_today = Column(Float, default=300000)
    education_inflation = Column(Float, default=3.5)
    investment_return_rate = Column(Float, default=6.0)
    current_savings = Column(Float, default=0)
    sort_order = Column(Integer, default=0)   # 顯示順序
