# AI智能瞭望与智能问数系统

## 项目概述

本项目是一个基于 **Tornado 框架**构建的 **B/S 架构** Web 应用系统，采用经典的 **MVC (Model-View-Controller)** 三层架构设计。系统定位为 **AI智能瞭望与智能问数系统**，当前已完成基础框架搭建和用户认证模块（登录/注册/退出）的开发与验证。

---

## 技术栈

| 技术层     | 技术选型                 | 版本  |
| ---------- | ------------------------ | ----- |
| 后端框架   | Python Tornado           | 6.5.5 |
| 数据库     | SQLite3                  | 内置  |
| 前端模板   | Tornado Template         | 内置  |
| 前端技术   | HTML5 + CSS + JavaScript | 原生  |
| Python版本 | Python                   | 3.12  |

---

## 项目目录结构

```
cnAgentOS/
├── app.md                          # 项目目录结构说明文件（指导AI开发的重要框架性帮助文件）
├── app.py                          # 程序主入口（Tornado服务器容器+应用配置）
├── requirements.md                 # 需求文档
├── test.py                         # 单元测试脚本（用于模块/包/方法的测试）
│
├── app/                            # 主包（核心业务代码）
│   ├── __init__.py
│   │
│   ├── controllers/                # 控制层（MVC中的C）
│   │   ├── auth.py                 # 鉴权控制器（登录、注册、退出）
│   │   ├── base.py                 # 控制器公共基类（统一登录态获取逻辑）
│   │   ├── home.py                 # 后台首页控制类
│   │   └── __init__.py
│   │
│   ├── models/                     # 模型层（MVC中的M）
│   │   ├── db.py                   # 数据库访问层（SQLite连接与建表）
│   │   ├── user.py                 # 用户数据模型（用户CRUD操作）
│   │   └── __init__.py
│   │
│   ├── static/                     # 静态资源目录（View层公共资源）
│   │   ├── css/                    # 样式文件
│   │   │   └── base.css            # 基础公共样式
│   │   ├── dist/                   # 第三方库压缩包（待解压使用）
│   │   │   ├── bootstrap-5.3.8-dist.zip
│   │   │   ├── fontawesome-free-5.15.4-web.zip
│   │   │   └── layui-v2.13.6.zip
│   │   └── js/                     # JavaScript脚本
│   │       └── base.js             # 基础公共脚本
│   │
│   ├── templates/                  # 视图模板目录（MVC中的V）
│   │   ├── base.html               # 基础模板（所有页面继承此模板）
│   │   ├── index.html              # 后台首页模板
│   │   ├── login.html              # 登录页模板
│   │   └── register.html           # 注册页模板
│   │
│   └── __pycache__/                # Python编译缓存（自动生成）
│
├── database/                       # 数据库目录
│   └── app.db                      # SQLite数据库文件（程序启动时自动创建）
│
└── venv/                           # Python虚拟环境（python -m venv venv）
```

---

## 架构设计详解

### 1. MVC 三层架构

#### Controller 层（控制层）

- **位置**: `app/controllers/`
- **职责**: 接收HTTP请求、校验输入、调用Model层处理业务、渲染View或跳转
- **实现方式**: 继承 `tornado.web.RequestHandler`

**核心控制器说明**:

| 文件      | 类名            | 路由           | 功能                                  |
| --------- | --------------- | -------------- | ------------------------------------- |
| `base.py` | `BaseHandler`   | -              | 基础控制器，提供统一登录态认证        |
| `auth.py` | `LoginHandler`  | `/auth/login`  | 登录处理（GET渲染页面，POST验证登录） |
| `auth.py` | `LogoutHandler` | `/auth/logout` | 退出登录（清除Cookie并跳转）          |
| `home.py` | `IndexHandler`  | `/`            | 后台首页（需登录访问）                |

#### Model 层（模型层）

- **位置**: `app/models/`
- **职责**: 数据库连接、数据表操作、业务数据封装

**核心模型说明**:

| 文件      | 类/函数            | 功能                                 |
| --------- | ------------------ | ------------------------------------ |
| `db.py`   | `get_connection()` | 获取数据库连接                       |
| `db.py`   | `init_db()`        | 初始化数据库表（程序启动时调用）     |
| `user.py` | `UserRepository`   | 用户数据访问对象（创建、查询、验证） |
| `user.py` | `hash_password()`  | 密码加密（PBKDF2-HMAC-SHA256）       |

#### View 层（视图层）

- **位置**: `app/templates/` + `app/static/`
- **职责**: 页面展示、静态资源管理
- **模板引擎**: Tornado Template（支持模板继承、变量渲染、控制流）

**模板继承关系**:

```
base.html（基础模板）
├── login.html（继承base.html）
├── index.html（继承base.html）
└── register.html（继承base.html）
```

---

### 2. 路由配置

路由在 `app.py` 的 `make_app()` 函数中配置：

| 路由路径       | 处理器          | 方法 | 说明     | 是否需要登录 |
| -------------- | --------------- | ---- | -------- | ------------ |
| `/`            | `IndexHandler`  | GET  | 后台首页 | 是           |
| `/auth/login`  | `LoginHandler`  | GET  | 登录页面 | 否           |
| `/auth/login`  | `LoginHandler`  | POST | 登录提交 | 否           |
| `/auth/logout` | `LogoutHandler` | POST | 退出登录 | 是           |

---

### 3. 认证与授权机制

#### 登录态管理

- **存储方式**: `Secure Cookie`（Tornado加密Cookie）
- **Cookie名称**: `username`
- **认证基类**: `BaseHandler.get_current_user()`
- **装饰器**: `@tornado.web.authenticated`（用于需要登录的Handler）

#### 认证流程

```
用户请求 → BaseHandler.get_current_user() → 返回username或None
                                              ↓
                                        是否已登录？
                                        ↓          ↓
                                       是          否
                                        ↓          ↓
                                   正常执行    跳转到login_url
```

#### 密码安全

- **加密算法**: PBKDF2-HMAC-SHA256
- **迭代次数**: 100,000 次
- **盐值**: 16字节随机盐（`secrets.token_bytes(16)`）
- **存储格式**: `password_hash`（十六进制字符串）+ `salt`（十六进制字符串）

---

### 4. 数据库设计

#### 数据库信息

- **类型**: SQLite3
- **文件位置**: `database/app.db`
- **初始化**: 程序启动时自动检查并创建（`init_db()`）

#### 数据表结构

**users 表**:
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | 主键，自增 |
| `username` | TEXT | NOT NULL, UNIQUE | 用户名，唯一 |
| `password_hash` | TEXT | NOT NULL | 密码哈希值 |
| `salt` | TEXT | NOT NULL | 加密盐值 |
| `created_at` | TEXT | NOT NULL DEFAULT (datetime('now')) | 创建时间 |

---

### 5. 安全机制

| 安全特性      | 实现方式                                              |
| ------------- | ----------------------------------------------------- |
| XSRF/CSRF防护 | `xsrf_cookies=True` + `{% module xsrf_form_html() %}` |
| Cookie加密    | `cookie_secret` 配置                                  |
| 密码加密      | PBKDF2-HMAC-SHA256 + 随机盐                           |
| 登录态验证    | `@tornado.web.authenticated` 装饰器                   |
| SQL注入防护   | 参数化查询（`?` 占位符）                              |

---

### 6. 应用配置

在 `app.py` 的 `make_app()` 中配置：

```python
settings = dict(
    template_path=os.path.join(base_url, "app", "templates"),  # 模板路径
    static_path=os.path.join(base_url, "app", "static"),       # 静态资源路径
    cookie_secret="demo-cookie-secret-change-me",              # Cookie加密密钥
    login_url="/",                                             # 登录页URL
    xsrf_cookies=True,                                         # 开启XSRF防护
    debug=True,                                                # 调试模式
    autoreload=True                                            # 自动重载
)
```

**服务配置**:

- **端口**: `10086`
- **进程模式**: 多进程（`server.start()` 自动根据CPU核心数启动）

---

## 已实现功能

### 1. 用户登录

- **访问路径**: `/auth/login`
- **功能**: 用户名+密码验证，通过后写入Secure Cookie并跳转到首页
- **验证状态**: ✅ 已验证通过

### 2. 用户退出

- **访问路径**: `/auth/logout`
- **功能**: 清除登录Cookie并跳转回登录页

### 3. 后台首页

- **访问路径**: `/`
- **功能**: 显示当前登录用户名，提供退出按钮
- **权限**: 需要登录才能访问（未登录自动跳转登录页）

### 4. 数据库自动初始化

- **触发时机**: 程序启动时
- **功能**: 自动检查并创建users表

---

## 开发环境配置

### 1. 创建虚拟环境

```bash
python -m venv venv
```

### 2. 激活虚拟环境

```bash
# Windows PowerShell
.\venv\Scripts\Activate.ps1

# Windows CMD
venv\Scripts\activate.bat
```

### 3. 安装依赖

```bash
pip install tornado==6.5.5
```

### 4. 运行程序

```bash
python app.py
```

### 5. 访问系统

浏览器访问: `http://localhost:10086`

---

## 测试方法

### 单元测试

运行 `test.py` 进行模块测试：

```bash
python test.py
```

**测试内容**:

- 数据库初始化
- 用户创建
- 用户查询
- 登录验证

---

## 扩展开发指南

### 1. 添加新页面/功能

**步骤**:

1. 在 `app/controllers/` 创建新的控制器文件
2. 继承 `BaseHandler` 获得统一登录态
3. 在 `app/models/` 创建对应的数据模型
4. 在 `app/templates/` 创建对应的模板文件
5. 在 `app.py` 的 `make_app()` 中注册路由

**示例**:

```python
# app/controllers/example.py
from app.controllers.base import BaseHandler

class ExampleHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        self.render("example.html", title="示例页面")
```

```python
# app.py 中注册路由
from app.controllers.example import ExampleHandler

# 在 make_app() 的 handlers 列表中添加
(r"/example", ExampleHandler)
```

### 2. 添加新数据表

**步骤**:

1. 在 `app/models/db.py` 的 `init_db()` 中添加建表语句
2. 在 `app/models/` 创建对应的数据访问类

**示例**:

```python
# app/models/db.py 的 init_db() 中添加
conn.execute("""
    CREATE TABLE IF NOT EXISTS example_table(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT (datetime('now'))
    )
""")
```

### 3. 使用第三方UI框架

项目已准备好以下第三方库的压缩包，解压后可使用：

- **Bootstrap 5.3.8**: 现代化UI组件库
- **Font Awesome 5.15.4**: 图标库
- **Layui 2.13.6**: 经典前端框架

---

## 注意事项

1. **安全配置**: 生产环境需修改 `cookie_secret` 为强随机字符串
2. **调试模式**: 生产环境需关闭 `debug=True` 和 `autoreload=True`
3. **数据库**: 当前使用SQLite，后续可拓展兼容MySQL/PostgreSQL
4. **端口**: 服务监听 `10086` 端口，如需修改请更改 `server.bind()` 参数
5. **虚拟环境**: 开发、运行、安装依赖都必须在 `venv` 虚拟环境中进行

---

## 后续开发计划

系统定位为 **AI智能瞭望与智能问数系统**，后续开发将围绕以下方向展开：

- 数据看板与可视化
- AI智能分析功能
- 智能问数（自然语言查询）
- 数据报表与导出
- 权限管理扩展
- 日志与审计

---

## 文件说明汇总

| 文件路径                      | 说明                                   |
| ----------------------------- | -------------------------------------- |
| `app.md`                      | 项目目录结构说明文件（AI开发指导框架） |
| `app.py`                      | 程序主入口（Tornado服务器+应用配置）   |
| `requirements.md`             | 需求文档                               |
| `test.py`                     | 单元测试脚本                           |
| `app/__init__.py`             | 主包初始化文件                         |
| `app/controllers/base.py`     | 控制器公共基类（登录态认证）           |
| `app/controllers/auth.py`     | 鉴权控制器（登录/注册/退出）           |
| `app/controllers/home.py`     | 后台首页控制器                         |
| `app/models/db.py`            | 数据库连接与建表                       |
| `app/models/user.py`          | 用户数据模型                           |
| `app/templates/base.html`     | 基础模板                               |
| `app/templates/login.html`    | 登录页模板                             |
| `app/templates/index.html`    | 后台首页模板                           |
| `app/templates/register.html` | 注册页模板                             |
| `app/static/css/base.css`     | 基础样式                               |
| `app/static/js/base.js`       | 基础脚本                               |
| `database/app.db`             | SQLite数据库文件                       |

---

> **文档版本**: v1.0  
> **生成时间**: 2026-05-23  
> **项目状态**: 基础框架已完成，登录功能已验证通过，等待后续开发需求
