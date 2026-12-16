# 导入 Django 后台管理站点
from django.contrib import admin
# 导入 include（把子路由文件挂进来）和 path（写一条路由）
from django.urls import include, path

# 项目总路由：所有 URL 的入口
urlpatterns = [
    path('admin/', admin.site.urls),   # /admin/ 进 Django 后台管理
    path('api/', include('api.urls')), # 所有以 /api/ 开头的请求，交给 api/urls.py 继续匹配
]
