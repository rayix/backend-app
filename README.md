# FastAPI + SQLite 后端项目

一个真实的 REST 后端：**JWT 鉴权 + 用户/商品 CRUD + 自动 Swagger 文档**（SQLite 持久化）。

## 目录
```
backend-app/
├── app/
│   ├── main.py          # FastAPI 入口（启动建表 + 种子数据）
│   ├── database.py      # SQLite + SQLAlchemy
│   ├── models.py        # User / Product
│   ├── schemas.py       # Pydantic 模型
│   ├── auth.py          # 密码哈希 + JWT + 依赖
│   └── routers/
│       ├── users.py     # /api/register /api/login
│       └── products.py  # /api/products CRUD
├── run.py               # uvicorn 启动（127.0.0.1:8000）
└── requirements.txt
```

## 启动
```bash
pip install -r requirements.txt
python run.py            # 或 uvicorn app.main:app --reload
```

启动后：
- **Swagger 文档**：http://127.0.0.1:8000/docs
- **健康检查**：http://127.0.0.1:8000/health

## 接口一览
| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| POST | /api/register | 无 | 注册用户 |
| POST | /api/login | 无 | 登录拿 token |
| GET | /api/products | 无 | 商品列表（启动有 3 条种子数据） |
| GET | /api/products/{id} | 无 | 单个商品 |
| POST | /api/products | **需 token** | 新建商品 |
| PUT | /api/products/{id} | **需 token** | 更新商品 |
| DELETE | /api/products/{id} | **需 token** | 删除商品 |

## 快速试用（curl）
```bash
# 1. 注册
curl -X POST http://127.0.0.1:8000/api/register -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"123456"}'

# 2. 登录拿 token
curl -X POST http://127.0.0.1:8000/api/login -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"123456"}'
# -> {"access_token":"eyJ...","token_type":"bearer"}

# 3. 带 token 新建商品
curl -X POST http://127.0.0.1:8000/api/products -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" -d '{"name":"耳机","price":299,"stock":20}'
```

## 说明
- 密码用 `pbkdf2_hmac` 哈希（stdlib，无需 bcrypt）
- JWT 有效期默认 24h，可用环境变量 `JWT_SECRET` 覆盖密钥
- 数据库文件 `app.db` 自动创建，含种子商品
