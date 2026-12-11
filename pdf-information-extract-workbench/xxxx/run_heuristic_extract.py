"""启发式提取命令行工具"""

import argparse
import os
import sys

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# 使用importlib导入以数字开头的模块名
import importlib

# 导入启发式提取模块
heuristic_builder = importlib.import_module('1_heuristic_outline_extract.core.builder')
heuristic_file_reader = importlib.import_module('1_heuristic_outline_extract.infrastructure.file_reader')
heuristic_mongo_client = importlib.import_module('1_heuristic_outline_extract.infrastructure.mongo_client')

run = heuristic_builder.run
find_json_files_in_folder = heuristic_file_reader.find_json_files_in_folder
load_pages_from_json = heuristic_file_reader.load_pages_from_json
get_parsed_papers = heuristic_mongo_client.get_parsed_papers
save_heuristic_candidates = heuristic_mongo_client.save_heuristic_candidates


DEFAULT_MONGO_URI = "mongodb://localhost:27017"
DEFAULT_DB_NAME = "acl_anthology"
DEFAULT_COLLECTION_NAME = "papers"
DEFAULT_ROOT_DIR = r"D:\papers"


def main():
    """命令行主入口"""
    parser = argparse.ArgumentParser(
        description="从已解析文档中提取启发式候选提纲并保存到MongoDB"
    )
    parser.add_argument("--paper-id", type=str, default=None, help="指定单篇paper_id处理")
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
            print("跳过：未找到JSON文件")
            continue

        pages = load_pages_from_json(json_files[0])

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
        print(f"已保存到MongoDB (outline.heuristic_candidates)")


if __name__ == "__main__":
    main()
