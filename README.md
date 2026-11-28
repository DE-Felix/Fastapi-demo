# 闻天下新闻（Wen Tian Xia News）

一个移动端新闻资讯应用：**FastAPI** 提供 REST API，**Vue 3 + Vant 4** 构建移动端界面，支持新闻浏览、分类、收藏、浏览历史、用户系统，并接入**通义千问（DashScope）** 实现流式 AI 问答。

## 功能特性

- **新闻**：分类列表、分页新闻列表、新闻详情（自动累计浏览量、附带相关推荐）
- **用户**：注册、登录、获取/修改资料、修改密码，基于 Bearer Token 鉴权
- **收藏**：添加、取消、列表、清空；同一用户对同一新闻只能收藏一次
- **历史**：浏览时记录、分页列表、单条删除、清空
- **AI 问答**：后端代理 DashScope，SSE 流式返回；API Key 只保存在后端 `.env`，不会打包进前端
- **前端体验**：Vant 移动端组件、Pinia 状态持久化、中英双语（vue-i18n）、主题切换

## 技术栈

| 层 | 技术 |
|---|---|
| 后端框架 | FastAPI 0.142、Uvicorn |
| 数据访问 | SQLAlchemy 2.1（async）、aiomysql、MySQL 8 |
| 数据校验 | Pydantic v2、pydantic-settings |
| AI 接入 | httpx + 通义千问 DashScope（流式 SSE） |
| 前端框架 | Vue 3、Vite 7、Vue Router 4、Pinia 3 |
| UI 组件 | Vant 4 |
| 其他 | Axios、vue-i18n、marked + DOMPurify、pinia-plugin-persistedstate |

## 目录结构

```
toutiao/
├── backend/
│   ├── main.py                # FastAPI 入口，注册路由与 CORS
│   ├── config/                # 数据库、AI、缓存配置
│   ├── models/                # SQLAlchemy ORM 模型（6 张表）
│   ├── schemas/               # Pydantic 请求/响应模型
│   ├── crud/                  # 数据访问层
│   ├── routers/               # 路由：news / users / favorite / history / ai
│   ├── utils/                 # 鉴权、密码加密、异常处理、统一响应
│   ├── .env.example           # 环境变量模板
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── views/             # 页面
│   │   ├── components/        # 通用组件
│   │   ├── store/             # Pinia 状态
│   │   ├── router/            # 路由
│   │   ├── i18n/              # 中英文文案
│   │   └── config/api.js      # 后端接口地址
│   ├── package.json
│   └── vite.config.js
├── db/
│   └── schema.sql             # 数据库表结构（仅结构，无数据）
└── README.md
```

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 20.19+ 或 22.12+（Vite 7 要求）
- MySQL 8.0+

### 1. 初始化数据库

```bash
mysql -u root -p < db/schema.sql
```

脚本会创建 `news_app` 数据库和 6 张表（`user`、`user_token`、`news_category`、`news`、`favorite`、`history`），**不包含任何业务数据**。

新闻内容需要自行导入。分类表可以先插入几条示例数据，否则前端分类页为空：

```sql
USE news_app;
INSERT INTO news_category (name, sort_order) VALUES
  ('推荐', 1), ('热点', 2), ('科技', 3), ('体育', 4), ('娱乐', 5);
```

### 2. 启动后端

```bash
cd backend
python -m venv .venv

# Windows (Git Bash)
source .venv/Scripts/activate
# Windows (CMD/PowerShell) 用 .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env   # 然后编辑 .env，填写数据库账号密码和 DASHSCOPE_API_KEY
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

启动后访问 <http://127.0.0.1:8000/docs> 查看 Swagger 接口文档。

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端默认请求 `http://127.0.0.1:8000`，如需修改见 `frontend/src/config/api.js`。

## 环境变量（backend/.env）

复制 `backend/.env.example` 后填写，`.env` 已被 `.gitignore` 忽略，不会提交。

| 变量 | 说明 |
|---|---|
| `DB_USER` | MySQL 用户名 |
| `DB_PASSWORD` | MySQL 密码 |
| `DB_HOST` | MySQL 地址，默认 `localhost` |
| `DB_PORT` | MySQL 端口，默认 `3306` |
| `DB_NAME` | 数据库名，默认 `news_app` |
| `DASHSCOPE_API_KEY` | 通义千问 DashScope API Key；不填时 AI 接口返回 503 |
| `DASHSCOPE_MODEL` | 使用的模型，例如 `qwen3-max-preview` |

## 接口一览

除新闻和 AI 接口外，其余接口都需要请求头：

```
Authorization: Bearer <登录或注册返回的 token>
```

| 方法 | 路径 | 鉴权 | 说明 |
|---|---|:---:|---|
| GET | `/api/news/categories` | 否 | 新闻分类列表 |
| GET | `/api/news/list?categoryId=1&page=1&pageSize=10` | 否 | 分类下的新闻列表 |
| GET | `/api/news/detail?id=1` | 否 | 新闻详情（含相关推荐） |
| POST | `/api/users/register` | 否 | 注册 |
| POST | `/api/users/login` | 否 | 登录 |
| GET | `/api/users/info` | 是 | 当前用户信息 |
| PUT | `/api/users/update` | 是 | 修改资料 |
| PUT | `/api/users/password` | 是 | 修改密码 |
| GET | `/api/favorite/check?newsId=1` | 是 | 是否已收藏 |
| POST | `/api/favorite/add` | 是 | 添加收藏 |
| DELETE | `/api/favorite/remove?newsId=1` | 是 | 取消收藏 |
| GET | `/api/favorite/list?page=1&pageSize=10` | 是 | 收藏列表 |
| DELETE | `/api/favorite/clear` | 是 | 清空收藏 |
| POST | `/api/history/add` | 是 | 添加浏览记录 |
| GET | `/api/history/list?page=1&pageSize=10` | 是 | 浏览历史列表 |
| DELETE | `/api/history/delete/{news_id}` | 是 | 删除单条历史 |
| DELETE | `/api/history/clear` | 是 | 清空历史 |
| POST | `/api/ai/chat` | 否 | AI 问答（SSE 流式） |

## 数据库说明

`db/schema.sql` 根据 `backend/models/` 下的 SQLAlchemy 模型生成，只包含表结构，不含用户密码、新闻内容等数据。

| 表 | 说明 |
|---|---|
| `user` | 用户信息（密码 bcrypt 加密存储） |
| `user_token` | 登录令牌及过期时间 |
| `news_category` | 新闻分类 |
| `news` | 新闻正文 |
| `favorite` | 收藏关系（`user_id + news_id` 唯一） |
| `history` | 浏览历史 |

如果你的数据库里已经有数据，想导出一份与线上一致的结构，可以执行：

```bash
mysqldump -u root -p --no-data --skip-comments news_app > db/schema.sql
```

## 注意事项

- `backend/.env` 含数据库密码和 API Key，**不要提交到仓库**；仓库里只保留 `.env.example`。
- AI 接口的密钥只在后端使用，前端调用的 `/api/ai/chat` 由后端转发到 DashScope。
- `backend/config/cache_conf.py` 提供了基于 Redis 的缓存工具，但当前路由没有使用，不安装 Redis 也能正常运行。
