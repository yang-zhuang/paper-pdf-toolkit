# -*- coding: utf-8 -*-
"""从 MongoDB 读取已解析文档的 parse_result_dir 路径"""
import os.path
import json
import glob
from pymongo import MongoClient
from heuristic_batch_builder import run


MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "acl_anthology"
COLLECTION_NAME = "papers"


def get_parsed_result_dir(paper_id: str = None, limit: int = None) -> list[str]:
    """
    获取 parsed=True 的文档的 parse_result_dir 路径

    Args:
        paper_id: 可选，指定 _id 查询单篇；不传则批量查询
        limit: 可选，限制返回数量（仅批量查询时生效）

    Returns:
        list[str]: 符合条件的 parse_result_dir 路径列表
    """
    client = MongoClient(MONGO_URI)
    collection = client[DB_NAME][COLLECTION_NAME]

    # 构建查询条件：parsed 必须为 True，且 parse_result_dir 存在
    query = {
        "pdf_parse.parsed": True,
        "pdf_parse.parse_result_dir": {"$exists": True, "$ne": None}
    }
    if paper_id:
        query["_id"] = paper_id

    # 执行查询
    cursor = collection.find(query, {"pdf_parse.parse_result_dir": 1})
    if limit:
        cursor = cursor.limit(limit)

    # 提取路径（去重 + 过滤空值）
    results = []
    for doc in cursor:
        path = doc.get("pdf_parse", {}).get("parse_result_dir")
        if path and path not in results:
            results.append(path)

    client.close()
    return results


def find_json_files_in_folder(folder_path: str) -> list[str]:
    # 核心修复：添加 \\?\ 前缀
    if os.name == 'nt' and not folder_path.startswith('\\\\?\\'):
        folder_path = f'\\\\?\\{folder_path}'

    if not os.path.isdir(folder_path):
        return []

    json_files = glob.glob(os.path.join(folder_path, "**/*.json"), recursive=True)
    return json_files


# --- 使用示例 ---
if __name__ == "__main__":
    default_root_dir = r'D:\papers'

    # 获取所有已解析文档的路径
    paths = get_parsed_result_dir()
    print(f"✅ 找到 {len(paths)} 条解析结果路径:\n")

    all_json_files = []  # 收集所有json文件路径

    prompt_template = open('extract_outline_prompt.txt', encoding='utf-8').read().strip()
    enable = {"regex", "sharp", "length"}
    enabled_heuristic_rules = ["number_rule", "markdown_sharp", "length_limit"]


    for idx, parse_dir in enumerate(paths, 1):
        print(f"\n===== 第 {idx} 个解析目录 =====")
        print(f"目录相对路径：{parse_dir}")

        # 拼接完整文件夹路径
        full_folder_path = os.path.join(default_root_dir, parse_dir)
        print(f"完整本地路径：{full_folder_path}")

        # ✅ 解决 TODO：查找当前文件夹下所有 json 文件
        json_files = find_json_files_in_folder(full_folder_path)

        if len(json_files) == 0:
            continue

        json_file = json_files[0]

        pdf解析后的元数据 = json.load(open(json_file, encoding="utf-8"))

        # 从元数据里面获取每页的解析的内容
        从元数据里面获取每页的解析的内容 = []
        for page_info_list in pdf解析后的元数据['pages']:
            for page_info in page_info_list:
                if 'page_content' in page_info and 'page_index' in page_info:
                    # page_number
                    page_info['page_number'] = page_info['page_index'] + 1
                    从元数据里面获取每页的解析的内容.append(page_info)

        # 通过启发式规则得到当前paper中的提纲
        heuristic_candidate_outlines_for_llm_filter_batch = run(从元数据里面获取每页的解析的内容,
        prompt_template=prompt_template,
        max_chars=3000,
        max_preview=500,
        enable=enabled_heuristic_rules)

        # TODO：将 heuristic_candidate_outlines_for_llm_filter_batch 保存到数据库