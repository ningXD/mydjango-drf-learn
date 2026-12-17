# Django 的 path 函数：手写一条 URL → 视图 的映射
from django.urls import path
# DRF 的默认路由器：自动为 ViewSet 生成一整套 URL
from rest_framework.routers import DefaultRouter
# simplejwt 的续期视图：refresh 换新 access
from rest_framework_simplejwt.views import TokenRefreshView
# 从 views 里导入用到的视图类（圆括号可以换行写多个名字）
from .views import (
    BookViewSet, AuthorViewSet, CategoryViewSet, CourseDiscountSet, CourseTopSet,
    CourseViewSet, BrandViewSet, ProductViewSet, ProductCheapestSet,
    MeView, MyTokenObtainPairView,
)

# 创建一个路由器实例
router = DefaultRouter()
# 注册：第一个参数是 URL 前缀，第二个是 ViewSet；自动生成 list/create/retrieve/update/destroy 5 条路由
router.register('books', BookViewSet)            # /api/books/
router.register('authors', AuthorViewSet)        # /api/authors/
router.register('courses', CourseViewSet)        # /api/courses/
router.register('brands', BrandViewSet)          # /api/brands/
router.register('products', ProductViewSet)      # /api/products/
router.register('categories', CategoryViewSet)   # /api/categories/

# urlpatterns 是 Django 要求的 URL 列表，按顺序从上到下匹配，命中就停
urlpatterns = [
    # 登录换 token：POST {"username": "...", "password": "..."}
    # 返回 {"access": "...", "refresh": "...", "username": "...", "roles": [...], "permissions": [...]}
    # 用的是自定义视图 MyTokenObtainPairView，自带 permission_classes=()，不用登录就能调
    path('token/', MyTokenObtainPairView.as_view(), name='token_obtain_pair'),
    # 当前登录用户：GET /api/me/（登录后调，拿角色和权限码）
    path('me/', MeView.as_view(), name='me'),
    # 续期：POST {"refresh": "..."} -> {"access": "新的 access"}（refresh 本身默认不刷新）
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    # 手写的静态路径必须放在 router.urls 前面，否则会被 Router 的 <pk> 正则抢先匹配
    path('courses/top/', CourseTopSet.as_view()),                # GET 课程价格前 3
    path('courses/<int:pk>/discount/', CourseDiscountSet.as_view()),  # POST 给某课程打折；<int:pk> 会传进视图
    path('products/cheapest/', ProductCheapestSet.as_view()),    # GET 最便宜的在售商品前 3（匿名可看）
] + router.urls                                    # 用 + 把手写路由和 Router 自动生成的路由拼起来
