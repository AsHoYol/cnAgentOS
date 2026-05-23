# 后台管理控制器

import json
import tornado.web

from app.controllers.base import BaseHandler
from app.models.user import UserRepository


class AdminLoginHandler(BaseHandler):
    def get(self):
        if self.current_user and UserRepository.is_admin(self.current_user):
            return self.redirect("/admin")
        self.render("admin_login.html", title="后台登录", error=None)

    def post(self):
        username = (self.get_body_argument("username", "") or "").strip()
        password = self.get_body_argument("password", "")
        
        if not username or not password:
            return self.render("admin_login.html", title="后台登录", error="用户名或密码不能为空")

        user = UserRepository.get_user_by_username(username)
        if not user or user["role"] != "admin":
            return self.render("admin_login.html", title="后台登录", error="非管理员账号，请使用普通账号登录")

        if not UserRepository.verify_user(username, password):
            return self.render("admin_login.html", title="后台登录", error="用户名或密码错误")

        self.set_secure_cookie("username", username)
        self.redirect("/admin")


class AdminLogoutHandler(BaseHandler):
    def post(self):
        self.clear_cookie("username")
        self.redirect("/admin/auth/login")


class AdminIndexHandler(BaseHandler):
    def get(self):
        if not self.current_user or not UserRepository.is_admin(self.current_user):
            return self.redirect("/admin/auth/login")
        self.render("admin_dashboard.html", title="后台首页", username=self.current_user)


class AdminUserListHandler(BaseHandler):
    def get(self):
        if not self.current_user or not UserRepository.is_admin(self.current_user):
            return self.redirect("/admin/auth/login")
        self.render("admin_user_list.html", title="用户管理", username=self.current_user)


class AdminUserListApiHandler(BaseHandler):
    def get(self):
        if not self.current_user or not UserRepository.is_admin(self.current_user):
            return self.write({"code": 401, "msg": "未登录或无权限"})
        
        page = int(self.get_argument("page", 1))
        limit = int(self.get_argument("limit", 20))
        keyword = self.get_argument("keyword", None)
        
        result = UserRepository.get_user_list(page=page, limit=limit, keyword=keyword)
        
        return self.write({
            "code": 0,
            "msg": "success",
            "data": {
                "total": result["total"],
                "list": result["data"]
            }
        })


class AdminUserAddApiHandler(BaseHandler):
    def post(self):
        if not self.current_user or not UserRepository.is_admin(self.current_user):
            return self.write({"code": 401, "msg": "未登录或无权限"})
        
        username = (self.get_body_argument("username", "") or "").strip()
        password = self.get_body_argument("password", "")
        role = self.get_body_argument("role", "user")
        status = int(self.get_body_argument("status", 1))
        
        if not username or not password:
            return self.write({"code": 1, "msg": "用户名和密码不能为空"})
        
        if UserRepository.get_user_by_username(username):
            return self.write({"code": 1, "msg": "用户名已存在"})
        
        success = UserRepository.create_user(username, password, role, status)
        if success:
            return self.write({"code": 0, "msg": "新增成功"})
        else:
            return self.write({"code": 1, "msg": "新增失败，用户名可能已存在"})


class AdminUserUpdateApiHandler(BaseHandler):
    def post(self):
        if not self.current_user or not UserRepository.is_admin(self.current_user):
            return self.write({"code": 401, "msg": "未登录或无权限"})
        
        user_id = int(self.get_body_argument("user_id", 0))
        password = self.get_body_argument("password", "")
        role = self.get_body_argument("role", "user")
        status = int(self.get_body_argument("status", 1))
        
        if not user_id:
            return self.write({"code": 1, "msg": "用户ID不能为空"})
        
        updates = {"role": role, "status": status}
        if password:
            updates["password"] = password
        
        success = UserRepository.update_user(user_id, **updates)
        if success:
            return self.write({"code": 0, "msg": "更新成功"})
        else:
            return self.write({"code": 1, "msg": "更新失败"})


class AdminUserDeleteApiHandler(BaseHandler):
    def post(self):
        if not self.current_user or not UserRepository.is_admin(self.current_user):
            return self.write({"code": 401, "msg": "未登录或无权限"})
        
        user_id = int(self.get_body_argument("id", 0))
        
        if not user_id:
            return self.write({"code": 1, "msg": "用户ID不能为空"})
        
        current_user_data = UserRepository.get_user_by_username(self.current_user)
        if current_user_data and current_user_data["id"] == user_id:
            return self.write({"code": 1, "msg": "不能删除当前登录管理员账号"})
        
        success = UserRepository.delete_user(user_id)
        if success:
            return self.write({"code": 0, "msg": "删除成功"})
        else:
            return self.write({"code": 1, "msg": "删除失败"})


class AdminUserBatchDeleteApiHandler(BaseHandler):
    def post(self):
        if not self.current_user or not UserRepository.is_admin(self.current_user):
            return self.write({"code": 401, "msg": "未登录或无权限"})
        
        ids_str = self.get_body_argument("ids", "")
        try:
            user_ids = json.loads(ids_str)
        except:
            return self.write({"code": 1, "msg": "参数格式错误"})
        
        if not user_ids:
            return self.write({"code": 1, "msg": "请选择要删除的用户"})
        
        current_user_data = UserRepository.get_user_by_username(self.current_user)
        if current_user_data and current_user_data["id"] in user_ids:
            return self.write({"code": 1, "msg": "不能删除当前登录管理员账号"})
        
        success = UserRepository.batch_delete_users(user_ids)
        if success:
            return self.write({"code": 0, "msg": "批量删除成功"})
        else:
            return self.write({"code": 1, "msg": "批量删除失败"})
