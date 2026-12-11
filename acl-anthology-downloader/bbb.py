# 1. 列出所有数据库
from pymongo import MongoClient

client = MongoClient('localhost', 27017)

# 获取数据库名称列表
db_names = client.list_database_names()
print("所有数据库:", db_names)

# 2. 获取某个数据库中的集合列表
db = client['mydatabase']   # 替换为你的数据库名
collection_names = db.list_collection_names()
print("集合列表:", collection_names)