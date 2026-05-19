# FastAPI 示例工程

一个功能完整的 FastAPI 示例项目，展示了现代 Python Web 开发的最佳实践，包括依赖注入、异步任务、数据库 CRUD、模块化路由等核心特性。

---

## 项目结构

```
fast-api-test/
├── README.md                    # 本文件
├── pyproject.toml               # 项目配置和依赖
├── .gitignore                   # Git 忽略规则
│
└── app/                         # 应用主目录
    ├── __init__.py
    ├── main.py                  # FastAPI 应用入口
    ├── config.py                # 配置管理 (pydantic-settings)
    ├── database.py              # 数据库连接和会话管理
    ├── models.py                # SQLAlchemy 数据模型
    ├── schemas.py               # Pydantic 数据验证模型
    ├── dependencies.py          # 依赖注入系统
    │
    ├── routers/                 # 路由模块
    │   ├── __init__.py
    │   ├── users.py             # 用户 CRUD 路由
    │   ├── items.py             # 物品 CRUD 路由
    │   └── tasks.py             # 异步任务路由
    │
    └── services/                # 业务服务层
        ├── __init__.py
        └── task_service.py      # 异步任务服务
```

---

## 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| **Python** | >=3.12 | 编程语言 |
| **FastAPI** | >=0.115.0 | Web 框架 |
| **Uvicorn** | >=0.34.0 | ASGI 服务器 |
| **SQLAlchemy** | >=2.0.0 | ORM |
| **aiosqlite** | >=0.20.0 | 异步 SQLite 驱动 |
| **Pydantic** | >=2.0.0 | 数据验证 |
| **pydantic-settings** | >=2.0.0 | 配置管理 |

---

## 快速开始

### 1. 创建虚拟环境

```bash
# 进入项目目录
cd fast-api-test

# 创建虚拟环境
python3.12 -m venv .venv

# 激活虚拟环境
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate   # Windows
```

### 2. 安装依赖

```bash
pip install -e ".[dev]"
```

### 3. 运行应用

```bash
# 方式一: 直接运行
python -m app.main

# 方式二: 使用 uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. 访问 API 文档

启动后访问：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

---

## 功能特性

### 1. 依赖注入 (Dependency Injection)

```python
# 数据库会话依赖
DbSession = Annotated[AsyncSession, Depends(get_db_session)]

# 在路由中使用
@router.get("/users")
async def list_users(db: DbSession, pagination: Pagination):
    ...
```

**提供的依赖**:
- `DbSession` - 数据库会话
- `Pagination` - 分页参数 (`page`, `page_size`)
- `SearchQuery` - 搜索参数 (`keyword`, `sort_by`, `sort_order`)
- `AppSettings` - 应用配置
- `ApiKeyAuth` - API Key 认证

### 2. 异步数据库 CRUD

使用 **SQLAlchemy 2.0 + aiosqlite** 实现全异步数据库操作：

| 操作 | 接口 | 说明 |
|------|------|------|
| **CREATE** | `POST /users` | 创建用户/物品 |
| **READ** | `GET /users` | 分页列表 + 搜索 |
| **READ** | `GET /users/{id}` | 单条详情 |
| **UPDATE** | `PATCH /users/{id}` | 部分更新 |
| **UPDATE** | `PUT /users/{id}` | 全量更新 |
| **DELETE** | `DELETE /users/{id}` | 删除 |

**数据模型**:
- **User** (`users` 表): 用户管理
- **Item** (`items` 表): 物品管理，外键关联 User

### 3. GET / POST 类型接口

**用户管理** (`/users`):
```
GET    /users              # 获取用户列表 (分页、搜索)
POST   /users              # 创建用户
GET    /users/{id}         # 获取用户详情
PATCH  /users/{id}         # 部分更新用户
PUT    /users/{id}         # 全量更新用户
DELETE /users/{id}         # 删除用户
```

**物品管理** (`/items`):
```
GET    /items              # 获取物品列表 (分页、过滤)
POST   /items              # 创建物品
GET    /items/{id}         # 获取物品详情
PATCH  /items/{id}         # 更新物品
DELETE /items/{id}         # 删除物品
```

**嵌套路由**:
```
GET    /users/{id}/items   # 获取用户的所有物品
```

**异步任务** (`/tasks`):
```
GET    /tasks              # 获取所有任务
POST   /tasks              # 创建异步任务 (asyncio)
POST   /tasks/simple       # 创建简单后台任务 (BackgroundTasks)
POST   /tasks/batch        # 批量创建任务
GET    /tasks/{task_id}    # 查询任务状态
```

### 4. 异步任务处理

**方式一: asyncio.create_task (推荐)**

适合长时间运行的任务，任务状态可查询：

```python
# POST /tasks
{
  "task_type": "report",
  "payload": {"report_type": "monthly", "count": 500}
}

# 响应 (202 Accepted)
{
  "task_id": "uuid-string",
  "status": "pending",
  "created_at": "2024-..."
}

# GET /tasks/{task_id}
{
  "task_id": "uuid-string",
  "status": "completed",
  "result": {"records_processed": 500, ...},
  "completed_at": "2024-..."
}
```

**方式二: FastAPI BackgroundTasks**

适合简单的后台操作：

```python
# POST /tasks/simple
{
  "task_type": "cleanup",
  "payload": {"tables": ["logs"]}
}
```

### 5. 路由表组织

```python
# main.py
app.include_router(users.router)      # prefix="/users"
app.include_router(items.router)      # prefix="/items"
app.include_router(tasks.router)      # prefix="/tasks"
app.include_router(user_items_router) # /users/{id}/items
```

---

## 请求示例

### 创建用户

```bash
curl -X POST "http://localhost:8000/users" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "password": "secret123"
  }'
```

### 获取用户列表（分页+搜索）

```bash
curl "http://localhost:8000/users?page=1&page_size=10&keyword=john&sort_by=created_at&sort_order=desc"
```

### 创建物品

```bash
curl -X POST "http://localhost:8000/items" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "MacBook Pro",
    "description": "14 inch M3",
    "price": 14999.00,
    "owner_id": 1
  }'
```

### 创建异步任务

```bash
curl -X POST "http://localhost:8000/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "report",
    "payload": {"report_type": "sales", "count": 1000}
  }'
```

### 查询任务状态

```bash
curl "http://localhost:8000/tasks/{task_id}"
```

---

## 核心设计说明

### 依赖注入系统

```python
# dependencies.py

# 类型别名方式，简化路由函数签名
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
Pagination = Annotated[PaginationParams, Depends()]

# 路由中使用
@router.get("/users")
async def list_users(db: DbSession, pagination: Pagination):
    query = select(User).offset(pagination.offset).limit(pagination.page_size)
    ...
```

### 生命周期管理

```python
# main.py
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动: 创建数据库表
    await init_db()
    yield
    # 关闭: 释放连接
    await close_db()
```

### 数据验证流程

```
HTTP Request JSON
      │
      ▼
Pydantic Schema (请求模型)
      │ 自动验证类型、约束
      ▼
FastAPI Handler
      │
      ▼
SQLAlchemy Model (数据库操作)
      │
      ▼
Pydantic Schema (响应模型)
      │ 自动序列化
      ▼
HTTP Response JSON
```

---

## 环境变量

创建 `.env` 文件覆盖默认配置：

```env
# 应用配置
APP_NAME="My FastAPI App"
DEBUG=false

# 数据库
DATABASE_URL="sqlite+aiosqlite:///./production.db"

# 服务器
HOST="0.0.0.0"
PORT=8080
```

---

## 开发

### 代码格式化

```bash
ruff format app/
ruff check app/
```

### 运行测试

```bash
pytest
```

---

## 扩展建议

1. **认证**: 集成 JWT / OAuth2 完整认证流程
2. **缓存**: 添加 Redis 缓存层
3. **任务队列**: 使用 Celery / RQ 替代内存任务存储
4. **数据库**: 迁移到 PostgreSQL / MySQL
5. **部署**: 使用 Docker + docker-compose
6. **监控**: 集成 Prometheus + Grafana
7. **日志**: 使用 structlog 结构化日志

---

*项目创建时间: 2026-05-14*
