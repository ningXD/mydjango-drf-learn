# 从当前 app 的 models 里导入模型（开头的 . 表示当前目录 api/）
from .models import Book, Category, Course, Brand, Product
from .models import Author
# 从当前 app 的 serializers 里导入序列化器（负责 对象 ↔ JSON + 校验）
from .serializers import BookSerializer, CategorySerializer, CourseSerializer, BrandSerializer, ProductSerializer
from .serializers import AuthorSerializer
# DRF 的视图集模块：ModelViewSet 在里面
from rest_framework import viewsets
# DRF 最基础的视图类：手写单个接口时用（继承它，自己写 get/post）
from rest_framework.views import APIView
# DRF 的响应类：把数据转成 JSON 并返回，替代 Django 的 render
from rest_framework.response import Response
# Decimal 精确小数 / InvalidOperation 字符串转小数失败时的异常
from decimal import Decimal, InvalidOperation
# HTTP 状态码常量（200 OK、201 Created、400 Bad Request、404 等）
from rest_framework import status
# 按主键查对象，查不到自动返回 404
from django.shortcuts import get_object_or_404
# AllowAny 权限：允许任何人访问，不要求登录
from rest_framework.permissions import AllowAny
# 导入 action 装饰器：给 ViewSet 挂自定义动作（Router 会自动生成 URL）
from rest_framework.decorators import action

from .permissions import GroupModelPermissions
# IsAuthenticated：只要求登录（给没有 queryset 的 APIView 用，全局的模型权限类套不上）
from rest_framework.permissions import IsAuthenticated
# simplejwt 的登录视图基类：换掉 serializer_class 后，登录响应会多带角色/权限
from rest_framework_simplejwt.views import TokenObtainPairView
# 自定义登录序列化器（定义在 serializers.py 末尾）
from .serializers import MyTokenObtainPairSerializer




# Create your views here.（Django 自动生成的占位注释）

# ============== 图书 ==============
class BookViewSet(viewsets.ModelViewSet):        # ModelViewSet 自带 增删改查 list/create/retrieve/update/destroy
    queryset = Book.objects.all()                 # 这个接口操作哪张表的数据（查询起点）
    serializer_class = BookSerializer             # 用哪个序列化器（查询时转 JSON，写入时校验）
    ordering = ['id']                             # 默认排序：按 id 升序（分页时顺序固定，翻页不乱）
    permission_classes = [GroupModelPermissions]   # 按组权限校验：读/增/改/删各自要对应权限

    filterset_fields = ['author']                 # 允许 ?author=值 精确过滤（django-filter 负责）
    search_fields = ['name', 'author']            # 允许 ?search=值 在书名、作者里模糊匹配
    ordering_fields = ['price', 'created_at']     # 允许 ?ordering=price / -price 的字段白名单

# ============== 作者 ==============
class AuthorViewSet(viewsets.ModelViewSet):      # 作者表的增删改查
    queryset = Author.objects.all()               # 操作 Author
    serializer_class = AuthorSerializer           # 用 AuthorSerializer
    ordering = ['id']                             # 默认按 id 升序
    permission_classes = [GroupModelPermissions]   # 按组权限校验：读/增/改/删各自要对应权限

# ============== 课程 ==============
class CourseViewSet(viewsets.ModelViewSet):      # 课程表的增删改查
    queryset = Course.objects.all()               # 操作 Course
    serializer_class = CourseSerializer           # 用 CourseSerializer
    ordering = ['id']                             # 默认按 id 升序
    permission_classes = [GroupModelPermissions]   # 按组权限校验：读/增/改/删各自要对应权限

# ============== 课程 TOP3（手写 APIView，不走 Router 的增删改查）==============
class CourseTopSet(APIView):                      # 只暴露 GET 一个接口
    permission_classes = [AllowAny]               # 不要求登录（覆盖全局的 IsAuthenticated）
    def get(self, request):                       # 处理 GET /api/courses/top/ 请求
        courses = Course.objects.all().order_by('-price')[:3]   # 按价格降序取前 3 条（切片后不能再 filter）
        serializer = CourseSerializer(courses, many=True)       # 多条数据要写 many=True 才能解析
        return Response(serializer.data)          # 返回序列化后的数据，自动转 JSON，状态码 200

# ============== 课程打折（手写 APIView）==============
class CourseDiscountSet(APIView):                 # 只暴露 POST 一个接口
    permission_classes = [IsAuthenticated]        # 显式指定：只要求登录（全局的 GroupModelPermissions 需要 queryset，APIView 没有）
    def post(self, request, pk):                  # 处理 POST /api/courses/{pk}/discount/；pk 来自 URL
        course = get_object_or_404(Course, pk=pk)          # 按 pk 找课程，找不到直接返回 404

        error = {"rate": ["折扣比例需在 0 到 1 之间"]}     # 统一的错误响应结构（DRF 的口径：字段名: [消息]）
        try:                                                 # try 里放可能出错的代码
            rate = Decimal(str(request.data.get('rate')))    # 取请求体里的 rate，转成精确小数；缺参数或乱传会报错
        except (InvalidOperation, TypeError):                # 转小数失败（比如传了 abc / 没传）时
            return Response(error, status=status.HTTP_400_BAD_REQUEST)  # 返回 400 + 错误结构

        if not (0 < rate <= 1):                              # 折扣必须大于 0 且不超过 1
            return Response(error, status=status.HTTP_400_BAD_REQUEST)  # 不合法 → 400

        course.price = (course.price * rate).quantize(Decimal('0.01'))  # 乘折扣后保留 2 位小数
        course.save()                                        # 写回数据库
        return Response(CourseSerializer(course).data)       # 把改完的课程转 JSON 返回（200）

# ============== 品牌 ==============
class BrandViewSet(viewsets.ModelViewSet):        # 品牌表的增删改查
    queryset = Brand.objects.all()                # 操作 Brand
    serializer_class = BrandSerializer            # 用 BrandSerializer
    ordering = ['id']                             # 默认按 id 升序
    permission_classes = [GroupModelPermissions]   # 按组权限校验：读/增/改/删各自要对应权限

# ============== 商品 ==============
class ProductViewSet(viewsets.ModelViewSet):      # 商品表的增删改查
    queryset = Product.objects.all()              # 操作 Product
    serializer_class = ProductSerializer          # 用 ProductSerializer
    ordering = ['id']                             # 默认按 id 升序
    permission_classes = [GroupModelPermissions]   # 按组权限校验：读/增/改/删各自要对应权限
    filterset_fields = ['brand', 'is_on_sale']    # 允许 ?brand=1、?is_on_sale=true 精确过滤
    search_fields = ['name']                      # 允许 ?search=关键词 模糊搜商品名
    ordering_fields = ['price', 'stock']          # 允许 ?ordering=price / -price、?ordering=stock 排序

    @action(detail=True, methods=['post'])        # 挂在 /api/products/{pk}/restock/ 上，只接受 POST
    def restock(self, request, pk=None):          # pk 由 Router 从 URL 传进来，所以要接住
        product = self.get_object()               # 按 pk 从 queryset 取对象，取不到自动 404

        try:
            count = int(request.data.get('count'))  # 取请求体里的 count 并转成整数
        except (TypeError, ValueError):             # 没传 / 传了 "abc" / 传了 null
            return Response({'count': ['补货数量必须是正整数']}, status=status.HTTP_400_BAD_REQUEST)

        if count <= 0:                              # 0 和负数都不行
            return Response({'count': ['补货数量必须是正整数']}, status=status.HTTP_400_BAD_REQUEST)

        product.stock += count                      # 在原库存上加
        product.save()                              # 写回数据库
        return Response(self.get_serializer(product).data)   # 返回更新后的商品 JSON

    @action(detail=False, methods=['get'], url_path='low-stock')  # 挂在 /api/products/low-stock/ 上（集合级，不带 pk），只接受 GET
    def low_stock(self, request):                  # 不接 pk，因为没有具体记录
        products = Product.objects.filter(stock__lt=5).order_by('stock')  # stock < 5（__lt 是"小于"），按库存升序
        serializer = self.get_serializer(products, many=True)  # 多条数据要写 many=True
        return Response(serializer.data)          # 返回 JSON 列表（不走分页，就是普通 list）

# ============== 分类 ==============
class CategoryViewSet(viewsets.ModelViewSet):     # 分类表的增删改查（补上后 /api/categories/ 才有接口）
    queryset = Category.objects.all()             # 操作 Category
    serializer_class = CategorySerializer         # 用 CategorySerializer
    ordering = ['id']                             # 默认按 id 升序
    permission_classes = [GroupModelPermissions]   # 按组权限校验：读/增/改/删各自要对应权限

# ============== 最便宜的在售商品 TOP3（手写 APIView，允许匿名）==============
class ProductCheapestSet(APIView):                # 只暴露 GET 一个接口
    permission_classes = [AllowAny]               # 不要求登录（覆盖全局的 IsAuthenticated）
    def get(self, request):                       # 处理 GET /api/products/cheapest/ 请求
        products = Product.objects.filter(is_on_sale=True).order_by('price')[:3]  # 在售的，按价格升序取前 3 条
        serializer = ProductSerializer(products, many=True)   # 多条数据要写 many=True
        return Response(serializer.data)          # 返回 JSON 列表（200）
    
# ============== 当前登录用户（/api/me/）==============
class MeView(APIView):
    permission_classes = [IsAuthenticated]         # APIView 没有 queryset，必须显式指定；否则全局 GroupModelPermissions 会报错
    def get(self, request):                        # GET /api/me/：认证阶段已确定 request.user 是谁
        user = request.user
        return Response({
            'id': user.id,                         # 用户 id
            'username': user.username,             # 用户名
            'is_staff': user.is_staff,             # 能否进 admin 后台
            'is_superuser': user.is_superuser,     # 超管：所有权限恒为 True，所以下面 permissions 会是全部
            'roles': list(user.groups.values_list('name', flat=True)),  # 所属组名 = 角色（一个用户可多组）
            'permissions': sorted(user.get_all_permissions()),          # 权限码：组权限 + 个人权限
        })

# ============== 登录（自定义响应）==============
class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer   # 父类默认用 TokenObtainPairSerializer，这里换成我们的
