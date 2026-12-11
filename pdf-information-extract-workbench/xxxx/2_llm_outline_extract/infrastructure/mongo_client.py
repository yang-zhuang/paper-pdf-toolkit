"""MongoDB数据访问操作"""

from pymongo import MongoClient
from bson import ObjectId
from typing import List, Dict, Any, Optional


def get_papers_for_llm_filter(
    mongo_uri: str,
    db_name: str,
    collection_name: str,
    paper_id: Optional[str] = None,
    limit: Optional[int] = None,
    force: bool = False,
) -> List[Dict[str, Any]]:
    """获取需要进行LLM筛选的文档列表

    Args:
        mongo_uri: MongoDB连接URI
        db_name: 数据库名
        collection_name: 集合名
        paper_id: 可选，指定_id查询单篇
        limit: 可选，限制返回数量
        force: 是否强制处理已完成的文档

    Returns:
        文档列表 [{"_id": ObjectId, "heuristic_candidates": dict, "llm_filtered": dict}, ...]
    """
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    collection = client[db_name][collection_name]

    query = {"outline.heuristic_candidates": {"$exists": True}}
    if paper_id:
        query["_id"] = ObjectId(paper_id)

    projection = {
        "outline.heuristic_candidates": 1,
        "outline.llm_filtered": 1,
    }
    cursor = collection.find(query, projection)
    if limit:
        cursor = cursor.limit(limit)

    results = []
    for doc in cursor:
        heuristic = doc.get("outline", {}).get("heuristic_candidates", {})
        llm_filtered = doc.get("outline", {}).get("llm_filtered") or {
            "completed": False,
            "total_batches": 0,
            "processed_count": 0,
            "batches": [],
        }
        if not heuristic:
            continue
        # 非force模式下跳过已完成的文档
        if not force and not paper_id and llm_filtered.get("completed"):
            continue
        results.append({
            "_id": doc["_id"],
            "heuristic_candidates": heuristic,
            "llm_filtered": llm_filtered,
        })

    client.close()
    return results


def save_llm_filtered_batch(
    mongo_uri: str,
    db_name: str,
    collection_name: str,
    paper_id: ObjectId,
    total_batches: int,
    batch_result: Dict[str, Any],
) -> None:
    """保存单个批次的LLM筛选结果

    Args:
        mongo_uri: MongoDB连接URI
        db_name: 数据库名
        collection_name: 集合名
        paper_id: 文档_id
        total_batches: 总批次数
        batch_result: 批次结果
    """
    client = MongoClient(mongo_uri)
    collection = client[db_name][collection_name]

    # 读取当前processed_count
    doc = collection.find_one(
        {"_id": paper_id},
        {"outline.llm_filtered.processed_count": 1},
    )
    new_count = (doc.get("outline", {}).get("llm_filtered", {}).get("processed_count", 0)) + 1
    completed = new_count >= total_batches

    collection.update_one(
        {"_id": paper_id},
        {
            "$push": {"outline.llm_filtered.batches": batch_result},
            "$set": {
                "outline.llm_filtered.total_batches": total_batches,
                "outline.llm_filtered.processed_count": new_count,
                "outline.llm_filtered.completed": completed,
            },
        },
    )
    client.close()


def remove_llm_filtered_batch(
    mongo_uri: str,
    db_name: str,
    collection_name: str,
    paper_id: ObjectId,
    batch_index: int,
    total_batches: int,
) -> None:
    """删除指定批次的结果（用于强制重新处理）

    Args:
        mongo_uri: MongoDB连接URI
        db_name: 数据库名
        collection_name: 集合名
        paper_id: 文档_id
        batch_index: 批次索引
        total_batches: 总批次数
    """
    client = MongoClient(mongo_uri)
    collection = client[db_name][collection_name]

    doc = collection.find_one(
        {"_id": paper_id},
        {"outline.llm_filtered.processed_count": 1},
    )
    new_count = max(0, (doc.get("outline", {}).get("llm_filtered", {}).get("processed_count", 1)) - 1)

    collection.update_one(
        {"_id": paper_id},
        {
            "$pull": {"outline.llm_filtered.batches": {"batch_index": batch_index}},
            "$set": {
                "outline.llm_filtered.processed_count": new_count,
                "outline.llm_filtered.completed": False,
            },
        },
    )
    client.close()
