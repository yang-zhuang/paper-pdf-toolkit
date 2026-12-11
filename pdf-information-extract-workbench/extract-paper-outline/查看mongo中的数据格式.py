# -*- coding: utf-8 -*-
"""快速查看 MongoDB 文档结构"""

from pymongo import MongoClient
from bson import ObjectId, Decimal128
import json

# --- 配置 ---
MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "acl_anthology"
COLLECTION_NAME = "papers"
LIMIT = 1  # 采样几条数据


def serialize(val):
    """BSON 转可打印格式"""
    if isinstance(val, ObjectId):
        return f"<ObjectId: {val}>"
    if isinstance(val, Decimal128):
        return float(val.to_decimal())
    if isinstance(val, dict):
        return {k: serialize(v) for k, v in list(val.items())[:10]}  # 嵌套对象只取前10字段
    if isinstance(val, list):
        return [serialize(v) for v in val[:3]]  # 数组只取前3项
    if isinstance(val, str) and len(val) > 200:
        return val[:200] + "..."
    return val


def get_type(val):
    if val is None: return "null"
    if isinstance(val, bool): return "bool"
    if isinstance(val, int): return "int"
    if isinstance(val, float): return "float"
    if isinstance(val, str): return "str"
    if isinstance(val, list): return "list"
    if isinstance(val, dict): return "dict"
    return type(val).__name__


def show_structure(doc, indent=0, show_content=True):
    """递归打印文档结构"""
    prefix = "  " * indent
    if not isinstance(doc, dict):
        if show_content:
            print(f"{prefix}{get_type(doc)}: {serialize(doc)}")
        else:
            print(f"{prefix}{get_type(doc)}")
        return

    for k, v in doc.items():
        if isinstance(v, dict):
            print(f"{prefix}{k}: <dict>")
            show_structure(v, indent + 1, show_content=show_content)
        elif isinstance(v, list):
            item = v[0] if v else None
            print(f"{prefix}{k}: <list[{len(v)}]> of {get_type(item)}")
            if isinstance(item, dict):
                show_structure(item, indent + 1, show_content=show_content)
        else:
            if show_content:
                print(f"{prefix}{k}: <{get_type(v)}> {serialize(v)}")
            else:
                print(f"{prefix}{k}: <{get_type(v)}>")

# --- 主逻辑 ---
client = MongoClient(MONGO_URI)
collection = client[DB_NAME][COLLECTION_NAME]

print(f"📦 采样 {LIMIT} 条文档分析结构:\n")

for i, doc in enumerate(collection.find().limit(LIMIT), 1):
    print(f"\n{'=' * 50}\n📄 文档 #{i}\n{'=' * 50}")
    show_structure(doc, show_content=False)

client.close()
print("\n✅ 完成")