# 导入 DRF 的 serializers 模块（ModelSerializer、CharField、ValidationError 都在这里）
from rest_framework import serializers
# 导入当前 app 的模型（序列化器要绑定到某个模型上）
from .models import Book, Brand, Course, Category, Product
from .models import Author
# simplejwt 的登录序列化器：自定义登录响应时拿它当父类
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer



# 序列化器干两件事：① 把模型对象 → JSON（读出去）；② 校验前端传来的 JSON → 保存（写进来）
class BookSerializer(serializers.ModelSerializer):   # 图书的序列化器
    # 只读的附加字段：直接取 category.name，前端能读到分类名而不用再查一次
    category_name = serializers.CharField(source='category.name', read_only=True, default=None)
    class Meta:                                       # Meta 里声明这个序列化器关联谁、暴露哪些字段
        model = Book                                 # 绑定的模型
        fields = ['id', 'name', 'author', 'price', 'category', 'category_name']  # 输出/输入哪些字段

    def validate_price(self, value):                 # 字段级校验：名字必须是 validate_<字段名>
        if value <= 0:                               # 价格小于等于 0 时
            raise serializers.ValidationError("价格必须大于0")  # 抛校验错，DRF 自动返回 400
        return value                                 # 校验通过必须返回 value，否则该字段会变 None


class AuthorSerializer(serializers.ModelSerializer):  # 作者的序列化器
    class Meta:
        model = Author                              # 绑定 Author
        fields = '__all__'                          # 暴露模型里的全部字段


class CourseSerializer(serializers.ModelSerializer):  # 课程的序列化器
    class Meta:
        model = Course                              # 绑定 Course
        fields = ['id', 'name', 'teacher', 'price', 'lessons']  # 只暴露这几个（rate、created_at 不对外）

    def validate_price(self, value):                 # 校验价格
        if value <= 0:                               # 小于等于 0 不行
            raise serializers.ValidationError("价格必须大于0")
        return value                                 # 必须返回

    def validate_lessons(self, value):               # 校验课时
        if value <= 0:                               # 小于等于 0 不行
            raise serializers.ValidationError("课时必须大于0")
        return value                                 # 必须返回

    def validate_rate(self, value):                  # 校验折扣（注意：fields 里没有 rate，这个校验实际不会触发）
        if value < 0 or value > 1:                   # 必须落在 0~1
            raise serializers.ValidationError("折扣比例必须在0到1之间")
        return value                                 # 必须返回


class CategorySerializer(serializers.ModelSerializer):  # 分类的序列化器
    class Meta:
        model = Category                            # 绑定 Category
        fields = ['id', 'name']                     # 暴露 id 和分类名


class BrandSerializer(serializers.ModelSerializer):   # 品牌的序列化器
    class Meta:
        model = Brand                               # 绑定 Brand
        fields = ['id', 'name', 'country']          # 暴露 id、名字、国家


class ProductSerializer(serializers.ModelSerializer):  # 商品的序列化器
    # 只读附加字段：取 brand.name，输出品牌名方便前端展示
    brand_name = serializers.CharField(source='brand.name', read_only=True, default=None)
    class Meta:
        model = Product                             # 绑定 Product
        fields = ['id', 'name', 'brand', 'brand_name', 'price', 'stock', 'is_on_sale']  # 暴露的字段

    def validate_price(self, value):                # 校验价格
        if value <= 0:                              # 小于等于 0 不行
            raise serializers.ValidationError('价格必须大于0')
        return value                                # 必须返回

    def validate_stock(self, value):                # 校验库存
        if value < 0:                               # 小于 0 不行（0 是合法的，卖光了）
            raise serializers.ValidationError('库存不能为负')
        return value                                # 必须返回

# ============== 登录返回角色 / 权限（simplejwt 自定义） ==============
# 父类 TokenObtainPairSerializer 只返回 access、refresh；继承并覆写 validate，多塞 3 个字段
class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):                      # attrs 是 {"username": ..., "password": ...}
        data = super().validate(attrs)              # 让父类完成「校验账号密码 + 签发 access / refresh」
        user = self.user                            # 校验通过后父类会把用户对象放在 self.user
        data['username'] = user.username            # 附带用户名，前端欢迎页直接显示
        data['roles'] = list(user.groups.values_list('name', flat=True))  # 所属组名 = 角色
        data['permissions'] = sorted(user.get_all_permissions())          # 权限码清单
        return data
