# -*- coding: utf-8 -*-
"""Day3 全接口回归脚本（第 17 格）：用 Django 测试客户端把所有接口跑一遍，输出 PASS/FAIL。"""
import os
import sys
import json
import django

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "mybackend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mybackend.settings")
django.setup()

from rest_framework.test import APIClient  # noqa: E402
from django.contrib.auth import get_user_model  # noqa: E402
from api.models import Product, Book, Category  # noqa: E402

results = []


def check(name, cond, extra=""):
    results.append((name, bool(cond), extra))


anon = APIClient()
anon.defaults["HTTP_HOST"] = "localhost"
authed = APIClient()
authed.defaults["HTTP_HOST"] = "localhost"
user = get_user_model().objects.get(username="mask")
authed.force_authenticate(user=user)

# 0. 数据概况
p = Product.objects.order_by("id").first()
check("data: has at least 1 product", p is not None, f"products={Product.objects.count()}")

# 1. 未登录访问受保护接口 -> 401（JWT 认证带 WWW-Authenticate: Bearer，标准是 401）
r = anon.get("/api/books/")
check("anon GET /api/books/ -> 401", r.status_code == 401, f"got {r.status_code}")

# 2. 登录后图书列表分页结构
r = authed.get("/api/books/")
data = r.json() if r.status_code == 200 else {}
check("auth GET /api/books/ -> 200", r.status_code == 200, f"got {r.status_code}")
check("pagination keys count/next/previous/results",
      all(k in data for k in ("count", "next", "previous", "results")), f"keys={list(data)[:6]}")

# 3. 分类接口
r = authed.get("/api/categories/")
d = r.json() if r.status_code == 200 else {}
check("GET /api/categories/ -> 200 + paginated",
      r.status_code == 200 and "results" in d, f"got {r.status_code} keys={list(d)[:5]}")

# 4. 商品过滤 / 搜索 / 排序
if p:
    brand_id = p.brand_id
    r = authed.get(f"/api/products/?brand={brand_id}")
    d = r.json() if r.status_code == 200 else {}
    ok = r.status_code == 200 and all(x["brand"] == brand_id for x in d.get("results", []))
    check("GET /api/products/?brand={id} filters", ok, f"status={r.status_code} n={len(d.get('results', []))}")

    kw = p.name[:2]
    r = authed.get(f"/api/products/?search={kw}")
    d = r.json() if r.status_code == 200 else {}
    check("GET /api/products/?search=... returns >=1", r.status_code == 200 and d.get("count", 0) >= 1,
          f"kw={kw!r} count={d.get('count')}")

    r = authed.get("/api/products/?ordering=-price")
    d = r.json() if r.status_code == 200 else {}
    prices = [x["price"] for x in d.get("results", [])]
    check("GET /api/products/?ordering=-price sorted desc",
          r.status_code == 200 and prices == sorted(prices, reverse=True), f"prices={prices}")

# 5. low-stock
r = anon.get("/api/products/low-stock/")
check("anon GET /api/products/low-stock/ -> 401", r.status_code == 401, f"got {r.status_code}")
r = authed.get("/api/products/low-stock/")
d = r.json() if r.status_code == 200 else None
if r.status_code == 200 and isinstance(d, list):
    stocks = [x["stock"] for x in d]
    check("low-stock: 200, all stock<5, sorted asc",
          all(s < 5 for s in stocks) and stocks == sorted(stocks), f"stocks={stocks}")
else:
    check("low-stock: 200 + list", False, f"status={r.status_code} body={str(d)[:80]}")

# 6. cheapest
r = anon.get("/api/products/cheapest/")
d = r.json() if r.status_code == 200 else None
if r.status_code == 200 and isinstance(d, list):
    prices = [float(x["price"]) for x in d]
    check("cheapest: anon 200, list, <=3, on_sale, price asc",
          len(d) <= 3 and all(x["is_on_sale"] for x in d) and prices == sorted(prices),
          f"n={len(d)} prices={prices}")
else:
    check("cheapest: anon 200 + list", False, f"status={r.status_code} body={str(d)[:80]}")

# 7. restock（detail 动作）
if p:
    before = p.stock
    r = anon.post(f"/api/products/{p.id}/restock/", {"count": 2}, format="json")
    check("anon POST restock -> 401", r.status_code == 401, f"got {r.status_code}")
    r = authed.post(f"/api/products/{p.id}/restock/", {"count": 2}, format="json")
    p.refresh_from_db()
    check("auth POST restock count=2 -> 200 & stock+2",
          r.status_code == 200 and p.stock == before + 2, f"status={r.status_code} stock {before}->{p.stock}")
    r = authed.post(f"/api/products/{p.id}/restock/", {"count": 0}, format="json")
    check("POST restock count=0 -> 400", r.status_code == 400, f"got {r.status_code}")
    r = authed.post(f"/api/products/{p.id}/restock/", {"count": "abc"}, format="json")
    check("POST restock count=abc -> 400", r.status_code == 400, f"got {r.status_code}")
    r = authed.get(f"/api/products/{p.id}/restock/")
    check("GET restock -> 405", r.status_code == 405, f"got {r.status_code}")
    r = authed.post("/api/products/999999/restock/", {"count": 1}, format="json")
    check("POST restock unknown pk -> 404", r.status_code == 404, f"got {r.status_code}")
    p.stock = before
    p.save(update_fields=["stock"])

# 8. 课程 top（AllowAny APIView）
r = anon.get("/api/courses/top/")
d = r.json() if r.status_code == 200 else None
check("anon GET /api/courses/top/ -> 200 list", r.status_code == 200 and isinstance(d, list),
      f"status={r.status_code} n={len(d) if isinstance(d, list) else '-'}")

# 9. 课程打折（APIView）
from api.models import Course  # noqa: E402
c = Course.objects.order_by("id").first()
if c:
    r = anon.post(f"/api/courses/{c.id}/discount/", {"rate": "0.9"}, format="json")
    check("anon POST discount -> 401", r.status_code == 401, f"got {r.status_code}")
    r = authed.post(f"/api/courses/{c.id}/discount/", {"rate": "abc"}, format="json")
    check("auth POST discount rate=abc -> 400", r.status_code == 400, f"got {r.status_code}")
    r = authed.post(f"/api/courses/999999/discount/", {"rate": "0.9"}, format="json")
    check("auth POST discount unknown pk -> 404", r.status_code == 404, f"got {r.status_code}")

# 9.5 JWT 认证链路（/api/token/ 换票 -> Bearer 访问 -> 续期）
tok_client = APIClient()
tok_client.defaults["HTTP_HOST"] = "localhost"
r = tok_client.post("/api/token/", {"username": "mask", "password": "mask123456"}, format="json")
d = r.json() if r.status_code == 200 else {}
check("POST /api/token/ -> 200 access+refresh",
      r.status_code == 200 and d.get("access") and d.get("refresh"), f"status={r.status_code}")
access, refresh = d.get("access", ""), d.get("refresh", "")
if access:
    r = tok_client.get("/api/books/", HTTP_AUTHORIZATION=f"Bearer {access}")
    check("Bearer access GET /api/books/ -> 200", r.status_code == 200, f"got {r.status_code}")
    r = tok_client.get("/api/books/", HTTP_AUTHORIZATION="Bearer bad.token.here")
    check("bad Bearer -> 401", r.status_code == 401, f"got {r.status_code}")
if refresh:
    r = tok_client.post("/api/token/refresh/", {"refresh": refresh}, format="json")
    d = r.json() if r.status_code == 200 else {}
    check("POST /api/token/refresh/ -> 200 new access",
          r.status_code == 200 and d.get("access") and d.get("access") != access, f"status={r.status_code}")
r = tok_client.post("/api/token/", {"username": "mask", "password": "wrong"}, format="json")
check("POST /api/token/ wrong password -> 401", r.status_code == 401, f"got {r.status_code}")

# 9.6 阶段8：权限收口（全局 GroupModelPermissions）+ /api/me/ + 登录响应带角色/权限
member = APIClient()
member.defaults["HTTP_HOST"] = "localhost"

# reader 登录：响应里带 roles / permissions
r = member.post("/api/token/", {"username": "reader", "password": "reader123456"}, format="json")
rd = r.json() if r.status_code == 200 else {}
reader_access = rd.get("access", "")
check("reader token: roles=[只读] & 6 permissions",
      r.status_code == 200 and rd.get("roles") == ["只读"] and len(rd.get("permissions", [])) == 6,
      f"status={r.status_code} roles={rd.get('roles')} perms={len(rd.get('permissions', []))}")

# editor 登录：响应里带 roles / permissions
r = member.post("/api/token/", {"username": "editor", "password": "editor123456"}, format="json")
ed = r.json() if r.status_code == 200 else {}
editor_access = ed.get("access", "")
check("editor token: roles=[编辑] & 7 permissions",
      r.status_code == 200 and "编辑" in ed.get("roles", []) and len(ed.get("permissions", [])) == 7,
      f"status={r.status_code} roles={ed.get('roles')} perms={len(ed.get('permissions', []))}")

# /api/me/
r = member.get("/api/me/", HTTP_AUTHORIZATION=f"Bearer {reader_access}")
d = r.json() if r.status_code == 200 else {}
check("reader GET /api/me/ -> 200 + roles/permissions",
      r.status_code == 200 and d.get("username") == "reader" and d.get("roles") == ["只读"]
      and len(d.get("permissions", [])) == 6, f"status={r.status_code} keys={list(d)[:6]}")
r = member.get("/api/me/")
check("anon GET /api/me/ -> 401", r.status_code == 401, f"got {r.status_code}")

# 读放开、写拦截（全局权限对其它 ViewSet 生效）
r = member.get("/api/products/", HTTP_AUTHORIZATION=f"Bearer {reader_access}")
check("reader GET /api/products/ -> 200", r.status_code == 200, f"got {r.status_code}")
r = member.post("/api/products/", {"name": "权限测试商品", "brand": p.brand_id if p else 1,
                                   "price": "10.00", "stock": 1}, format="json",
                HTTP_AUTHORIZATION=f"Bearer {reader_access}")
check("reader POST /api/products/ -> 403", r.status_code == 403, f"got {r.status_code}")

# editor：商品可增改、不可删
r = member.post("/api/products/", {"name": "阶段8测试商品", "brand": p.brand_id if p else 1,
                                   "price": "10.00", "stock": 1, "is_on_sale": True}, format="json",
                HTTP_AUTHORIZATION=f"Bearer {editor_access}")
ed_new = r.json() if r.status_code == 201 else {}
new_pid = ed_new.get("id")
check("editor POST /api/products/ -> 201", r.status_code == 201 and new_pid, f"got {r.status_code}")
if new_pid:
    r = member.patch(f"/api/products/{new_pid}/", {"price": "12.50"}, format="json",
                     HTTP_AUTHORIZATION=f"Bearer {editor_access}")
    check("editor PATCH /api/products/{id}/ -> 200", r.status_code == 200, f"got {r.status_code}")
    r = member.delete(f"/api/products/{new_pid}/", HTTP_AUTHORIZATION=f"Bearer {editor_access}")
    check("editor DELETE /api/products/{id}/ -> 403", r.status_code == 403, f"got {r.status_code}")
    Product.objects.filter(pk=new_pid).delete()  # 清理测试数据

# 没在组里的模型：editor 连读课程都不行；reader 不能增分类
r = member.get("/api/courses/", HTTP_AUTHORIZATION=f"Bearer {editor_access}")
check("editor GET /api/courses/ -> 403 (无 view_course)", r.status_code == 403, f"got {r.status_code}")
r = member.post("/api/categories/", {"name": "测试分类"}, format="json",
                HTTP_AUTHORIZATION=f"Bearer {reader_access}")
check("reader POST /api/categories/ -> 403", r.status_code == 403, f"got {r.status_code}")

# 打折接口（APIView + 显式 IsAuthenticated）：reader 能过权限关（用非法 rate 验证 400，而非 403/500）
if c:
    r = member.post(f"/api/courses/{c.id}/discount/", {"rate": "abc"}, format="json",
                    HTTP_AUTHORIZATION=f"Bearer {reader_access}")
    check("reader POST discount rate=abc -> 400 (IsAuthenticated 生效，非 500)", r.status_code == 400,
          f"got {r.status_code}")

# 10. 404 兜底
r = authed.get("/api/nope/")
check("GET /api/nope/ -> 404", r.status_code == 404, f"got {r.status_code}")

# 输出
passed = sum(1 for _, ok, _ in results if ok)
print("=" * 60)
for name, ok, extra in results:
    line = ("PASS  " if ok else "FAIL  ") + name + ((" | " + extra) if extra else "")
    print(line.encode("ascii", "backslashreplace").decode("ascii"))
print("=" * 60)
print(f"TOTAL {passed}/{len(results)} passed")
sys.exit(0 if passed == len(results) else 1)
