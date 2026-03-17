from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import tools

app = FastAPI(title="FinanceKit 3.0 API", description="理財規劃系統後端核心")

# CORS 設定，允許前端跨域存取
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 開發環境允許所有來源，正式環境應限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 註冊路由
app.include_router(tools.router)

@app.get("/")
def read_root():
    return {"message": "FinanceKit 3.0 API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
