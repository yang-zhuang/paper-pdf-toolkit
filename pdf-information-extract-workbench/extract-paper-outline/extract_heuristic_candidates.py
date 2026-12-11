# -*- coding: utf-8 -*-
"""从 MongoDB 读取已解析文档，通过启发式规则提取候选提纲，结果保存回 MongoDB"""
import argparse
import os.path
import json
import glob
from pymongo import MongoClient
from bson import ObjectId
from heuristic_batch_builder import run


DEFAULT_MONGO_URI = "mongodb://localhost:27017"
DEFAULT_DB_NAME = "acl_anthology"
DEFAULT_COLLECTION_NAME = "papers"
DEFAULT_ROOT_DIR = r"D:\papers"


def get_parsed_papers(
    mongo_uri: str,
    db_name: str,
    collection_name: str,
    paper_id: str = None,
    limit: int = None,
    force: bool = False,
) -> list[dict]:
    """
    获取已解析文档的 _id 和 parse_result_dir 路径

    Args:
        mongo_uri: MongoDB 连接 URI
        db_name: 数据库名
        collection_name: 集合名
        paper_id: 可选，指定 _id 查询单篇
        limit: 可选，限制返回数量
        force: 是否强制处理已有 heuristic_candidates 的文档

    Returns:
        list[dict]: [{"_id": ObjectId, "parse_result_dir": str}, ...]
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
    heuristic_result: dict,
) -> None:
    """将启发式候选提纲保存到 MongoDB 对应 paper 文档"""
    client = MongoClient(mongo_uri)
    collection = client[db_name][collection_name]
    collection.update_one(
        {"_id": paper_id},
        {"$set": {"outline.heuristic_candidates": heuristic_result}},
    )
    client.close()


def find_json_files_in_folder(folder_path: str) -> list[str]:
    if os.name == "nt" and not folder_path.startswith("\\\\?\\"):
        folder_path = f"\\\\?\\{folder_path}"

    if not os.path.isdir(folder_path):
        return []

    json_files = glob.glob(os.path.join(folder_path, "**/*.json"), recursive=True)
    return json_files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="从已解析文档中提取启发式候选提纲并保存到 MongoDB"
    )
    parser.add_argument("--paper-id", type=str, default=None, help="指定单篇 paper_id 处理")
    parser.add_argument("--limit", type=int, default=None, help="限制处理数量")
    parser.add_argument("--force", action="store_true", help="强制重新处理已有结果的文档")
    parser.add_argument("--mongo-uri", type=str, default=DEFAULT_MONGO_URI, help="MongoDB URI")
    parser.add_argument("--db", type=str, default=DEFAULT_DB_NAME, help="数据库名")
    parser.add_argument("--root-dir", type=str, default=DEFAULT_ROOT_DIR, help="解析结果根目录")
    args = parser.parse_args()

    enabled_heuristic_rules = ["number_rule", "markdown_sharp", "length_limit"]
    prompt_template = open("extract_outline_prompt.txt", encoding="utf-8").read().strip()

    papers = get_parsed_papers(
        mongo_uri=args.mongo_uri,
        db_name=args.db,
        collection_name=DEFAULT_COLLECTION_NAME,
        paper_id=args.paper_id,
        limit=args.limit,
        force=args.force,
    )
    print(f"找到 {len(papers)} 条待处理文档\n")

    for idx, paper in enumerate(papers, 1):
        paper_id = paper["_id"]
        parse_dir = paper["parse_result_dir"]

        print(f"\n===== [{idx}/{len(papers)}] 处理中 =====")
        print(f"paper_id: {paper_id}")
        print(f"目录: {parse_dir}")

        full_folder_path = os.path.join(args.root_dir, parse_dir)

        json_files = find_json_files_in_folder(full_folder_path)
        if not json_files:
            print("跳过：未找到 JSON 文件")
            continue

        pdf_metadata = json.load(open(json_files[0], encoding="utf-8"))

        pages = []
        for page_info_list in pdf_metadata["pages"]:
            for page_info in page_info_list:
                if "page_content" in page_info and "page_index" in page_info:
                    page_info["page_number"] = page_info["page_index"] + 1
                    pages.append(page_info)

        heuristic_result = run(
            pages,
            prompt_template=prompt_template,
            max_chars=3000,
            max_preview=500,
            enable=enabled_heuristic_rules,
        )

        save_heuristic_candidates(
            mongo_uri=args.mongo_uri,
            db_name=args.db,
            collection_name=DEFAULT_COLLECTION_NAME,
            paper_id=paper_id,
            heuristic_result=heuristic_result,
        )
        print(f"已保存到 MongoDB (outline.heuristic_candidates)")
