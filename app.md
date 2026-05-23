│ app.md（本文件,说明整个项目的目录结构及文件归属,是指导AI完成开发的重要框架性帮助文件）
│ app.py（整个程序的主入口,采用tornado框架构建实现,MVC三层经典架构）
│ requirements.md
│ test.py（程序单元测试用脚本文件,主要用于模块/包/方法的测试,可以写入一些临时性的测试用例）
│  
├─app（整个项目的主包）
│ │ **init**.py
│ │  
│ ├─controllers（MVC中的控制模块）
│ │ │ auth.py（鉴权有关的控制层方法，涉及登录、注册、退出）
│ │ │ base.py（控制层 公共基类，提供统一的登录态获取逻辑，供其他Handler继承使用）
│ │ │ home.py（后台首页控制类）
│ │ │ **init**.py
│ │ │  
│ │ └─**pycache**
│ │ auth.cpython-312.pyc
│ │ base.cpython-312.pyc
│ │ home.cpython-312.pyc
│ │ **init**.cpython-312.pyc
│ │  
│ ├─models
│ │ │ db.py（sqlite数据库访问层【model】，后续可在此拓展兼容mysql/pgsql等数据库访问逻辑）
│ │ │ user.py（对应用户相关的model）
│ │ │ **init**.py
│ │ │  
│ │ └─**pycache**
│ │ db.cpython-312.pyc
│ │ user.cpython-312.pyc
│ │ **init**.cpython-312.pyc
│ │  
│ ├─static（view中的静态资源）
│ │ ├─css（样式）
│ │ │ base.css（基础公共样式）
│ │ │  
│ │ ├─dist
│ │ │ bootstrap-5.3.8-dist.zip
│ │ │ fontawesome-free-5.15.4-web.zip
│ │ │ layui-v2.13.6.zip
│ │ │  
│ │ └─js（js脚本）
│ │ base.js（基础公共脚本）
│ │  
│ ├─templates（view视图）
│ │ base.html（基础模板）
│ │ index.html（后台首页）
│ │ login.html（登录页模板）
│ │ register.html（注册页模板）
│ │  
│ └─**pycache**
│ **init**.cpython-312.pyc
│  
├─database（sqlite数据库目录,用于存放sqlite文件或sql脚本文件）
│ app.db（当前自动创建的sqLite数据库,通过init_db()在启动时检查创建）
│  
└─venv（python3.12下创建venv空间,语法:python -m venv venv,后续开发、运行启动需要在此空间中完成）
