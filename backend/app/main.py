from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import tools, financials, projections, tax, planners, clients, reports
from app.database import engine, Base

# 初始化資料庫建表
Base.metadata.create_all(bind=engine)

app = FastAPI(title="FinanceKit 3.0 API", description="理財規劃系統後端核心")

# CORS 設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 註冊路由
app.include_router(tools.router)
app.include_router(financials.router)
app.include_router(projections.router)
app.include_router(tax.router, prefix="/tax")
app.include_router(planners.router)
app.include_router(clients.router)
app.include_router(reports.router)

@app.get("/")
def read_root():
    return {"message": "FinanceKit 3.0 API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
