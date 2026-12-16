# 导入 DRF 的分页器基类：按页码分页（page=1&size=10）
from rest_framework.pagination import PageNumberPagination

class StandardPagination(PageNumberPagination):   # 自定义分页器，全局在 settings.py 里启用
    page_size = 2                                 # 默认每页 2 条
    page_size_query_param = 'size'                # 允许前端用 ?size=5 临时改每页条数
    max_page_size = 20                            # 每页最多 20 条（防止 size=99999 拖垮服务）
