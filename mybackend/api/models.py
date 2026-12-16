# 从 Django 的数据库模块导入 models（CharField、ForeignKey 等字段类型都在这里）
from django.db import models

# 模型 = 数据库表：一个类一张表，一个属性一个字段。
# Django 默认表名规则：app名_类名小写，如 Category → api_category


class Category(models.Model):                        # 分类表
    name = models.CharField(max_length=30)           # 分类名：字符串，最多 30 个字符

    def __str__(self):                               # 打印对象时转成字符串（admin、终端里显示用）
        return self.name                             # 显示分类名，否则显示 "Category object (1)"


class Book(models.Model):                            # 图书表
    name = models.CharField(max_length=100)          # 书名
    author = models.CharField(max_length=100)        # 作者（先用普通字符串，不是外键）
    category = models.ForeignKey(                    # 外键：一本书属于一个分类
        Category,                                    # 指向 Category 表；被引用的类必须定义在 Book 前面
        on_delete=models.CASCADE,                    # 删分类时，连带删掉它下面的书
        null=True, blank=True,                       # 允许"暂时没有分类"（数据库层 null、表单层 blank）
        related_name='books',                        # 反向取名：category.books.all() 拿到该分类下的书
    )

    price = models.DecimalField(max_digits=6, decimal_places=2)  # 价格：总位数 6、小数 2 位（最大 9999.99）
    created_at = models.DateTimeField(auto_now_add=True)         # 创建时间：新增时自动填当前时间，之后不改

    def __str__(self):                               # 打印对象时显示
        return self.name                             # 显示书名


class Author(models.Model):                          # 作者表
    name = models.CharField(max_length=50)           # 作者名
    nationality = models.CharField(max_length=30)    # 国籍（字符串）

    def __str__(self):                               # 打印对象时显示
        return self.name                             # 显示作者名


class Course(models.Model):                          # 课程表
    name = models.CharField(max_length=80)           # 课程名
    teacher = models.CharField(max_length=40)        # 讲师
    price = models.DecimalField(max_digits=6, decimal_places=2)   # 价格
    lessons = models.IntegerField(default=0)         # 课时数：整数，默认 0
    created_at = models.DateTimeField(auto_now_add=True)          # 创建时间：自动填充
    rate = models.DecimalField(max_digits=3, decimal_places=1, default=0.0)  # 折扣（0~1，默认 0.0）

    def __str__(self):                               # 打印对象时显示
        return self.name                             # 显示课程名


class Brand(models.Model):                           # 品牌表
    name = models.CharField(max_length=80)           # 品牌名
    country = models.CharField(max_length=80)        # 所属国家

    def __str__(self):                               # 打印对象时显示
        return self.name                             # 显示品牌名


class Product(models.Model):                         # 商品表
    name = models.CharField(max_length=80)           # 商品名
    brand = models.ForeignKey(                       # 外键：一个商品属于一个品牌
        Brand,                                       # 指向 Brand 表
        on_delete=models.CASCADE,                    # 删品牌时，连带删掉它的商品
        related_name='products',                     # 反向：brand.products.all() 拿到该品牌的商品
    )
    price = models.DecimalField(max_digits=6, decimal_places=2)   # 价格
    stock = models.IntegerField(default=0)           # 库存：整数，默认 0
    is_on_sale = models.BooleanField(default=False)  # 是否在售：布尔值，默认否
    created_at = models.DateTimeField(auto_now_add=True)          # 创建时间：自动填充

    def __str__(self):                               # 打印对象时显示
        return self.name                             # 显示商品名
