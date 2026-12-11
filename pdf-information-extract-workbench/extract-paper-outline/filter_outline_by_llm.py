# -*- coding: utf-8 -*-
"""从 MongoDB 读取启发式候选提纲，逐 batch 调用 LLM 筛选真正提纲，结果保存回 MongoDB"""
import argparse
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, PyMongoError
from bson import ObjectId
from langchain.messages import HumanMessage
from langchain_openai import ChatOpenAI
from tqdm import tqdm


DEFAULT_MONGO_URI = "mongodb://localhost:27017"
DEFAULT_DB_NAME = "acl_anthology"
DEFAULT_COLLECTION_NAME = "papers"
DEFAULT_BASE_URL = "http://localhost:8000/v1"
DEFAULT_MODEL = "Qwen3-4B-Instruct-2507-outline-sft"
DEFAULT_API_KEY = "empty"
DEFAULT_MAX_TOKENS = 10240 + 512
DEFAULT_TEMPERATURE = 0.1


def get_papers_for_llm_filter(
    mongo_uri: str,
    db_name: str,
    collection_name: str,
    paper_id: str = None,
    limit: int = None,
    force: bool = False,
) -> list[dict]:
    """
    获取需要进行 LLM 筛选的 paper 列表

    Returns:
        list[dict]: [{"_id": ObjectId, "heuristic_candidates": dict, "llm_filtered": dict}, ...]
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
        # 应用层过滤：非 force 模式下跳过已完成的 paper
        if not force and not paper_id and llm_filtered.get("completed"):
            continue
        results.append({
            "_id": doc["_id"],
            "heuristic_candidates": heuristic,
            "llm_filtered": llm_filtered,
        })

    client.close()
    return results


def determine_next_batch(heuristic_candidates: dict, llm_filtered: dict) -> int | None:
    """确定下一个需要处理的 batch 索引，所有 batch 已处理完时返回 None"""
    total = heuristic_candidates["total_batches_for_llm"]
    done = llm_filtered.get("processed_count", 0)
    if done >= total:
        return None
    return done


def build_history_context(llm_filtered: dict, batch_index: int) -> str:
    """从已保存的 LLM 结果中拼接历史上下文提纲"""
    batches = llm_filtered.get("batches", [])
    if not batches or batch_index <= 0:
        return ""
    return "\n\n".join(item["model_output"] for item in batches)


def build_batch_prompt(
    heuristic_candidates: dict,
    batch_index: int,
    history_context: str,
) -> tuple[str, str]:
    """
    构建当前 batch 的 LLM prompt

    Returns:
        (filled_prompt, raw_headings): 填充后的完整 prompt 和原始候选提纲文本
    """
    prompt_template = heuristic_candidates["llm_prompt_template"]
    batches = heuristic_candidates["batches_for_llm_outline_filter"]
    batch = batches[batch_index]

    # 当前候选提纲 - markdown 格式
    markdown_parts = []
    raw_parts = []
    for block in batch["page_candidate_outline_blocks"]:
        if len(block['heuristic_candidate_headings']) == 0 or block['merged_candidate_titles'] == '':
            continue

        markdown_parts.append(block["markdown_preview_for_llm"])
        for heading in block["heuristic_candidate_headings"]:
            raw_parts.append(heading["candidate_heading_text"])

    current_candidate_markdown = "\n\n".join(markdown_parts)
    raw_headings = "\n\n".join(raw_parts)

    filled_prompt = prompt_template.replace("{历史上下文提纲}", history_context).replace(
        "{当前候选提纲}", current_candidate_markdown
    )

    return filled_prompt, raw_headings


def save_llm_filtered_batch(
    mongo_uri: str,
    db_name: str,
    collection_name: str,
    paper_id: ObjectId,
    total_batches: int,
    batch_result: dict,
) -> None:
    """将单个 batch 结果追加到 outline.llm_filtered.batches，并更新统计字段"""
    client = MongoClient(mongo_uri)
    collection = client[db_name][collection_name]

    # 先读取当前 processed_count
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
    """删除指定 batch_index 的结果并更新统计字段（用于 --force 重新处理）"""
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="从启发式候选提纲中，通过 LLM 逐 batch 筛选真正提纲"
    )
    parser.add_argument("--paper-id", type=str, default=None, help="指定单篇 paper_id")
    parser.add_argument("--limit", type=int, default=None, help="限制处理数量")
    parser.add_argument("--batch", type=int, default=None, help="指定处理第几个 batch（默认自动检测）")
    parser.add_argument("--force", action="store_true", help="强制重新处理")
    parser.add_argument("--mongo-uri", type=str, default=DEFAULT_MONGO_URI, help="MongoDB URI")
    parser.add_argument("--db", type=str, default=DEFAULT_DB_NAME, help="数据库名")
    parser.add_argument("--base-url", type=str, default=DEFAULT_BASE_URL, help="LLM 推理服务地址")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL, help="模型名称")
    parser.add_argument("--api-key", type=str, default=DEFAULT_API_KEY, help="API Key")
    parser.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS, help="最大输出 token 数")
    parser.add_argument("--temperature", type=float, default=DEFAULT_TEMPERATURE, help="温度参数")
    args = parser.parse_args()

    llm = ChatOpenAI(
        model=args.model,
        api_key=args.api_key,
        base_url=args.base_url,
        max_tokens=args.max_tokens,
        temperature=args.temperature,
    )

    papers = get_papers_for_llm_filter(
        mongo_uri=args.mongo_uri,
        db_name=args.db,
        collection_name=DEFAULT_COLLECTION_NAME,
        paper_id=args.paper_id,
        limit=args.limit,
        force=args.force,
    )
    print(f"找到 {len(papers)} 条待处理文档\n")

    for idx, paper in tqdm(enumerate(papers, 1), total=len(papers)):
        paper_id = paper["_id"]
        heuristic = paper["heuristic_candidates"]
        llm_filtered = paper["llm_filtered"]
        total_batches = heuristic["total_batches_for_llm"]

        # 确定要处理的 batch
        if args.batch is not None:
            batch_index = args.batch
            if batch_index >= total_batches:
                print(f"[{idx}/{len(papers)}] 跳过 {paper_id}：batch {batch_index} 不存在（共 {total_batches} 个）")
                continue
        else:
            batch_index = determine_next_batch(heuristic, llm_filtered)
            if batch_index is None:
                print(f"[{idx}/{len(papers)}] 跳过 {paper_id}：所有 {total_batches} 个 batch 已处理完")
                continue

        batch_serial = heuristic["batches_for_llm_outline_filter"][batch_index]["llm_batch_serial_number"]

        print(f"\n===== [{idx}/{len(papers)}] {paper_id} =====")
        print(f"batch {batch_index}/{total_batches} (serial #{batch_serial})")

        # --force 时删除已有结果
        if args.force:
            remove_llm_filtered_batch(
                args.mongo_uri, args.db, DEFAULT_COLLECTION_NAME, paper_id, batch_index, total_batches
            )
            # 重新构建 llm_filtered（移除被删除的 batch）
            llm_filtered["batches"] = [r for r in llm_filtered.get("batches", []) if r.get("batch_index") != batch_index]
            llm_filtered["processed_count"] = len(llm_filtered["batches"])
            llm_filtered["completed"] = False

        # 构建历史上下文
        history = build_history_context(llm_filtered, batch_index)

        # 构建当前 batch prompt
        filled_prompt, raw_headings = build_batch_prompt(heuristic, batch_index, history)

        # 调用 LLM
        try:
            messages = [HumanMessage(content=filled_prompt)]
            model_output = llm.invoke(messages).content
        except Exception as e:
            print(f"  LLM 调用失败: {e}")
            continue

        # 保存到 MongoDB
        batch_result = {
            "batch_index": batch_index,
            "batch_serial_number": batch_serial,
            "prompt_filled": filled_prompt,
            "candidate_headings_raw": raw_headings,
            "model_name": args.model,
            "model_output": model_output,
        }
        save_llm_filtered_batch(
            args.mongo_uri, args.db, DEFAULT_COLLECTION_NAME, paper_id, total_batches, batch_result
        )
        print(f"  已保存 batch {batch_index} 结果到 outline.llm_filtered")
