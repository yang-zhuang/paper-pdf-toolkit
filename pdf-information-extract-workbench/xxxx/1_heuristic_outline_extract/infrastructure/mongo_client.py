"""MongoDB数据访问操作"""

from pymongo import MongoClient
from bson import ObjectId
from typing import List, Dict, Any, Optional


def get_parsed_papers(
    mongo_uri: str,
    db_name: str,
    collection_name: str,
    paper_id: Optional[str] = None,
    limit: Optional[int] = None,
    force: bool = False,
) -> List[Dict[str, Any]]:
    """获取已解析的文档列表

    Args:
        mongo_uri: MongoDB连接URI
        db_name: 数据库名
        collection_name: 集合名
        paper_id: 可选，指定_id查询单篇
        limit: 可选，限制返回数量
        force: 是否强制处理已有heuristic_candidates的文档

    Returns:
        文档列表 [{"_id": ObjectId, "parse_result_dir": str}, ...]
    """
    client = MongoClient(mongo_uri)
    collection = client[db_name][collection_name]

    query = {
        "pdf_parse.parsed": True,
        "pdf_parse.parse_result_dir": {"$exists": True, "$ne": None},
    }

    if paper_id:
        query["_id"] = ObjectId(paper_id)

    if not force and not paper_id:
        query["outline.heuristic_candidates"] = {"$exists": False}

    cursor = collection.find(query, {"pdf_parse.parse_result_dir": 1})
    if limit:
        cursor = cursor.limit(limit)

    results = []
    seen = set()
    for doc in cursor:
        path = doc.get("pdf_parse", {}).get("parse_result_dir")
        if path and path not in seen:
            results.append({"_id": doc["_id"], "parse_result_dir": path})
            seen.add(path)

    client.close()
    return results


def save_heuristic_candidates(
    mongo_uri: str,
    db_name: str,
    collection_name: str,
    paper_id: ObjectId,
    heuristic_result: Dict[str, Any],
) -> None:
    """保存启发式候选提纲到MongoDB

    Args:
        mongo_uri: MongoDB连接URI
        db_name: 数据库名
        collection_name: 集合名
        paper_id: 文档_id
        heuristic_result: 启发式提取结果
    """
    client = MongoClient(mongo_uri)
    collection = client[db_name][collection_name]
    collection.update_one(
        {"_id": paper_id},
        {"$set": {"outline.heuristic_candidates": heuristic_result}},
    )
    client.close()
