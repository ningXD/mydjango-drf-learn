# 导入 Django 自带的后台管理模块
from django.contrib import admin
# 导入当前 app 的所有模型（把模型注册到后台，才能可视化录入/查看数据）
from .models import Author, Book, Course, Category, Brand, Product

# Register your models here.（把模型登记到 admin 后台）
admin.site.register(Book)       # 注册图书
admin.site.register(Author)     # 注册作者
admin.site.register(Course)     # 注册课程
admin.site.register(Category)   # 注册分类
admin.site.register(Brand)      # 注册品牌
admin.site.register(Product)    # 注册商品
