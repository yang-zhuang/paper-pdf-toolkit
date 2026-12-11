import json
from pathlib import Path

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, PyMongoError

DEFAULT_MONGO_URI = "mongodb://localhost:27017"
DEFAULT_DB_NAME = "acl_anthology"
DEFAULT_COLLECTION_NAME = "papers"


def fetch_completed_papers(limit=10, uri=None, db_name=None, collection_name=None):
    """
    从 MongoDB 查询 completed=True 的论文，返回文档列表。
    """
    uri = uri or DEFAULT_MONGO_URI
    db_name = db_name or DEFAULT_DB_NAME
    collection_name = collection_name or DEFAULT_COLLECTION_NAME

    client = None
    try:
        client = MongoClient(uri)
        client.admin.command('ping')
        print("MongoDB 连接成功")

        db = client[db_name]
        collection = db[collection_name]
        cursor = collection.find()
        if limit is not None:
            cursor = cursor.limit(limit)
        papers = list(cursor)

        if not papers:
            print("集合中没有数据")
            return []

        # 只保留 completed=True 的论文
        completed = []
        for paper in papers:
            llm_filtered = paper.get('outline', {}).get('llm_filtered', {})
            if llm_filtered.get('completed'):
                completed.append(paper)

        print(f"共读取到 {len(completed)} 条已完成的论文")
        return completed

    except ConnectionFailure:
        print("连接失败：请检查MongoDB是否启动")
        return []
    except PyMongoError as e:
        print(f"MongoDB 操作出错：{str(e)}")
        return []
    finally:
        if client:
            client.close()


def load_ocr_pages(pdf_file, paper_root_dir):
    """
    从本地 JSON 文件加载 OCR 页面数据。
    """
    paper_full_path = Path(paper_root_dir, pdf_file)
    file_name = paper_full_path.stem
    paper_parent = paper_full_path.parent

    json_path = Path(paper_parent, file_name, 'paddle_ocr_vl_1_5', f'{file_name}.json')
    # Windows MAX_PATH 260 字符限制
    long_path = '\\\\?\\' + str(json_path.resolve())

    with open(long_path, encoding='utf-8') as f:
        data = json.load(f)

    return data['pages']
