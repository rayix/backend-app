"""FastAPI 后端入口：建表 + 种子数据 + 挂载路由。"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import Base, SessionLocal, engine
from .models import Product, User  # noqa: F401  确保建表前模型已注册
from .routers import products, users

SEED_PRODUCTS = [
    {"name": "无线鼠标", "description": "轻量办公无线鼠标", "price": 99.0, "stock": 50},
    {"name": "机械键盘", "description": "红轴机械键盘", "price": 399.0, "stock": 30},
    {"name": "显示器", "description": "27 寸 2K 显示器", "price": 1599.0, "stock": 10},
]


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    _seed_products()
    yield


def _seed_products():
    db = SessionLocal()
    try:
        if db.query(Product).count() == 0:
            for item in SEED_PRODUCTS:
                db.add(Product(**item))
            db.commit()
    finally:
        db.close()


app = FastAPI(
    title="FastAPI 后端项目",
    description="JWT 鉴权 + 用户/商品 CRUD，自动文档见 /docs",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(users.router)
app.include_router(products.router)


@app.get("/", tags=["meta"])
def root():
    return {"service": "backend-app", "docs": "/docs", "health": "/health"}


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}
