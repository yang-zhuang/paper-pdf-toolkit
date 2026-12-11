"""LLM筛选命令行工具"""

import argparse
import os
import sys
from tqdm import tqdm

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# 使用importlib导入以数字开头的模块名
import importlib

# 导入LLM提取模块
llm_filter = importlib.import_module('2_llm_outline_extract.core.filter')
llm_prompt_builder = importlib.import_module('2_llm_outline_extract.core.prompt_builder')
llm_client_module = importlib.import_module('2_llm_outline_extract.infrastructure.llm_client')
llm_mongo_client = importlib.import_module('2_llm_outline_extract.infrastructure.mongo_client')

process_single_batch = llm_filter.process_single_batch
determine_next_batch = llm_prompt_builder.determine_next_batch
LLMClient = llm_client_module.LLMClient
get_papers_for_llm_filter = llm_mongo_client.get_papers_for_llm_filter
save_llm_filtered_batch = llm_mongo_client.save_llm_filtered_batch
remove_llm_filtered_batch = llm_mongo_client.remove_llm_filtered_batch


DEFAULT_MONGO_URI = "mongodb://localhost:27017"
DEFAULT_DB_NAME = "acl_anthology"
DEFAULT_COLLECTION_NAME = "papers"
DEFAULT_BASE_URL = "http://localhost:8000/v1"
DEFAULT_MODEL = "Qwen3-4B-Instruct-2507-outline-sft"
DEFAULT_API_KEY = "empty"
DEFAULT_MAX_TOKENS = 10240 + 512
DEFAULT_TEMPERATURE = 0.1


def main():
    """命令行主入口"""
    parser = argparse.ArgumentParser(
        description="从启发式候选提纲中，通过LLM逐batch筛选真正提纲"
    )
    parser.add_argument("--paper-id", type=str, default=None, help="指定单篇paper_id")
    parser.add_argument("--limit", type=int, default=None, help="限制处理数量")
    parser.add_argument("--batch", type=int, default=None, help="指定处理第几个batch（默认自动检测）")
    parser.add_argument("--force", action="store_true", help="强制重新处理")
    parser.add_argument("--mongo-uri", type=str, default=DEFAULT_MONGO_URI, help="MongoDB URI")
    parser.add_argument("--db", type=str, default=DEFAULT_DB_NAME, help="数据库名")
    parser.add_argument("--base-url", type=str, default=DEFAULT_BASE_URL, help="LLM推理服务地址")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL, help="模型名称")
    parser.add_argument("--api-key", type=str, default=DEFAULT_API_KEY, help="API Key")
    parser.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS, help="最大输出token数")
    parser.add_argument("--temperature", type=float, default=DEFAULT_TEMPERATURE, help="温度参数")
    args = parser.parse_args()

    llm_client = LLMClient(
        model=args.model,
        base_url=args.base_url,
        api_key=args.api_key,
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

        # 确定要处理的batch
        if args.batch is not None:
            batch_index = args.batch
            if batch_index >= total_batches:
                print(f"\n[{idx}/{len(papers)}] 跳过 {paper_id}：batch {batch_index} 不存在（共 {total_batches} 个）")
                continue
        else:
            batch_index = determine_next_batch(heuristic, llm_filtered)
            if batch_index is None:
                print(f"\n[{idx}/{len(papers)}] 跳过 {paper_id}：所有 {total_batches} 个batch已处理完")
                continue

        batch_serial = heuristic["batches_for_llm_outline_filter"][batch_index]["llm_batch_serial_number"]

        print(f"\n===== [{idx}/{len(papers)}] {paper_id} =====")
        print(f"batch {batch_index}/{total_batches} (serial #{batch_serial})")

        # --force时删除已有结果
        if args.force:
            remove_llm_filtered_batch(
                args.mongo_uri, args.db, DEFAULT_COLLECTION_NAME, paper_id, batch_index, total_batches
            )
            # 重新构建llm_filtered（移除被删除的batch）
            llm_filtered["batches"] = [r for r in llm_filtered.get("batches", []) if r.get("batch_index") != batch_index]
            llm_filtered["processed_count"] = len(llm_filtered["batches"])
            llm_filtered["completed"] = False

        # 处理批次
        def llm_invoke(prompt: str) -> str:
            return llm_client.invoke(prompt)

        batch_result = process_single_batch(
            heuristic,
            llm_filtered,
            llm_invoke,
            batch_index=batch_index,
        )

        if batch_result is None:
            print("  跳过：无可处理批次")
            continue

        # 设置模型名称
        batch_result.model_name = args.model

        # 保存到MongoDB
        save_llm_filtered_batch(
            args.mongo_uri, args.db, DEFAULT_COLLECTION_NAME, paper_id, total_batches, batch_result.to_dict()
        )
        print(f"  已保存batch {batch_index}结果到outline.llm_filtered")


if __name__ == "__main__":
    main()
