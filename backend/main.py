from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from API.chat import router as chat_router

app = FastAPI(title="校园智能问答系统")

# 允许前端跨域访问（前后端分离必备）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # 生产环境改成具体的前端地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)