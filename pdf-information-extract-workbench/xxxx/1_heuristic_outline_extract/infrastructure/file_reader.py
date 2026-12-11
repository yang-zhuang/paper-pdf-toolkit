"""文件读取操作"""

import os.path
import glob
import json
from typing import List, Dict, Any


def find_json_files_in_folder(folder_path: str) -> List[str]:
    """在文件夹中查找所有JSON文件

    Args:
        folder_path: 文件夹路径

    Returns:
        JSON文件路径列表
    """
    # Windows长路径支持
    if os.name == "nt" and not folder_path.startswith("\\\\?\\"):
        folder_path = f"\\\\?\\{folder_path}"

    if not os.path.isdir(folder_path):
        return []

    json_files = glob.glob(os.path.join(folder_path, "**/*.json"), recursive=True)
    return json_files


def load_pages_from_json(json_path: str) -> List[Dict[str, Any]]:
    """从JSON文件中加载页面数据

    Args:
        json_path: JSON文件路径

    Returns:
        页面列表 [{"page_number": 1, "page_content": "..."}, ...]
    """
    with open(json_path, encoding="utf-8") as f:
        pdf_metadata = json.load(f)

    pages = []
    for page_info_list in pdf_metadata["pages"]:
        for page_info in page_info_list:
            if "page_content" in page_info and "page_index" in page_info:
                page_info["page_number"] = page_info["page_index"] + 1
                pages.append(page_info)

    return pages
