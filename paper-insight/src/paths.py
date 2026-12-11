"""集中式路径管理模块。

所有路径都基于本文件位置（``__file__``）定位项目根，
彻底解除对运行目录（cwd）的依赖。调用方从项目根用
``python -m ...`` 运行即可，无需关心相对路径。

本模块只负责「计算路径」，不创建目录、不做任何 IO。
目录创建交给调用方（如 :func:`pdf_text_parser.parse_pdf`）。
"""

from pathlib import Path

# 项目根：src/paths.py -> 上一级即项目根
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data" / "raw"      # 原始 PDF 输入
OUTPUT_DIR = PROJECT_ROOT / "output"          # 所有中间产物
PROMPTS_DIR = PROJECT_ROOT / "prompts"        # 提示词模板

# 各 LLM extractor 的目录名（命名唯一真源，避免字符串拼写漂移）
EXTRACTOR_MOTIVATION = "motivation_problem_novelty"
EXTRACTOR_SECTION_MAPPING = "research_problem_section_mapping"
EXTRACTORS = (EXTRACTOR_MOTIVATION, EXTRACTOR_SECTION_MAPPING)

# meta.json 中记录的 stage 名
STAGE_OCR = "ocr"
STAGE_MOTIVATION = "motivation"
STAGE_SECTION_MAPPING = "section_mapping"


# ---------------- 输入侧 ----------------

def raw_pdf_path(pdf_filename: str) -> Path:
    """``data/raw/{pdf_filename}``，``pdf_filename`` 应含 ``.pdf`` 后缀。"""
    return DATA_DIR / pdf_filename


def prompt_path(prompt_filename: str) -> Path:
    """``prompts/{prompt_filename}``。"""
    return PROMPTS_DIR / prompt_filename


# ---------------- output 根与 OCR 阶段 ----------------

def pdf_output_root(pdf_name: str) -> Path:
    """``output/{pdf_name}``，``pdf_name`` 为去后缀的 PDF 名（``Path(file).stem``）。"""
    return OUTPUT_DIR / pdf_name


def ocr_dir(pdf_name: str) -> Path:
    """OCR 阶段产物目录 ``output/{pdf_name}/ocr``。"""
    return pdf_output_root(pdf_name) / "ocr"


def ocr_jsonl_path(pdf_name: str) -> Path:
    return ocr_dir(pdf_name) / "ocr.jsonl"


def page_md_path(pdf_name: str, page_num: int) -> Path:
    return ocr_dir(pdf_name) / f"page_{page_num}.md"


def images_mapping_path(pdf_name: str) -> Path:
    return ocr_dir(pdf_name) / "images_mapping.json"


# ---------------- LLM 阶段 ----------------

def llm_dir(pdf_name: str, extractor_name: str) -> Path:
    """LLM 阶段产物目录 ``output/{pdf_name}/llm/{extractor_name}``。"""
    return pdf_output_root(pdf_name) / "llm" / extractor_name


def llm_result_path(pdf_name: str, extractor_name: str) -> Path:
    """单个 extractor 的完整结果快照 ``.../llm/{extractor}/result.json``。"""
    return llm_dir(pdf_name, extractor_name) / "result.json"


# ---------------- meta 索引 ----------------

def pdf_meta_path(pdf_name: str) -> Path:
    """该 PDF 整体加工状态索引 ``output/{pdf_name}/meta.json``。"""
    return pdf_output_root(pdf_name) / "meta.json"


# ---------------- 向后兼容 ----------------

def legacy_ocr_root(pdf_name: str) -> Path:
    """旧平铺形态下 OCR 产物直接落在 ``output/{pdf_name}`` 根目录。"""
    return pdf_output_root(pdf_name)


def resolve_ocr_location(pdf_name: str):
    """解析 OCR 产物实际所在目录：新路径（``ocr/``）优先，回退旧平铺路径。

    返回该目录下存在 ``images_mapping.json`` 的那个目录；两者都没有则返回 ``None``。
    供 :func:`pdf_text_parser.parse_pdf` 判断是否可跳过 OCR 请求。
    """
    new_loc = ocr_dir(pdf_name)
    if (new_loc / "images_mapping.json").exists():
        return new_loc
    old_loc = legacy_ocr_root(pdf_name)
    if (old_loc / "images_mapping.json").exists():
        return old_loc
    return None
