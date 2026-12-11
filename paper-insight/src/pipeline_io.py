"""中间产物（result.json / meta.json）的读写与缓存辅助。

与 :mod:`src.paths` 的分工：``paths`` 只算路径不碰磁盘，
本模块负责把 LLM 结果与流水线状态真正落盘、读回、判断缓存。
"""

import json
from datetime import datetime

from src import paths

SCHEMA_VERSION = 1          # result.json / meta.json 的字段版本号，便于将来迁移
META_SCHEMA_VERSION = 1


def _now_iso() -> str:
    """当前本地时间（带时区）的 ISO 字符串，精确到秒。"""
    return datetime.now().astimezone().isoformat(timespec="seconds")


# ---------------- LLM 结果 ----------------

def save_llm_result(
    pdf_name: str,
    extractor_name: str,
    *,
    request_messages,
    response: dict,
    meta_extras: dict | None = None,
) -> dict:
    """持久化单个 extractor 的完整结果快照（meta + request + response）。

    自动写入 ``meta.extractor`` / ``meta.created_at`` / ``meta.schema_version``；
    ``meta_extras`` 中的键会并入 ``meta``（如 model / enable_thinking / pdf_source / prompt_file）。
    自动创建目录。返回写入的完整 dict。
    """
    result = {
        "meta": {
            "extractor": extractor_name,
            "created_at": _now_iso(),
            "schema_version": SCHEMA_VERSION,
        },
        "request": {"messages": request_messages},
        "response": response,
    }
    if meta_extras:
        result["meta"].update(meta_extras)

    path = paths.llm_result_path(pdf_name, extractor_name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def load_llm_result(pdf_name: str, extractor_name: str) -> dict | None:
    """读回 result.json；不存在则返回 ``None``。"""
    path = paths.llm_result_path(pdf_name, extractor_name)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def llm_result_exists(pdf_name: str, extractor_name: str) -> bool:
    """是否存在该 extractor 的结果（用于缓存命中判断）。"""
    return paths.llm_result_path(pdf_name, extractor_name).exists()


# ---------------- 流水线 meta 索引 ----------------

def load_pdf_meta(pdf_name: str) -> dict:
    """读回 meta.json；不存在则返回一个空骨架。"""
    path = paths.pdf_meta_path(pdf_name)
    if not path.exists():
        return {
            "pdf_source": None,
            "schema_version": META_SCHEMA_VERSION,
            "stages": {},
        }
    return json.loads(path.read_text(encoding="utf-8"))


def set_pdf_source(pdf_name: str, pdf_source) -> dict:
    """记录 / 更新 meta.json 顶层的 ``pdf_source`` 与 schema 版本。"""
    meta = load_pdf_meta(pdf_name)
    meta["pdf_source"] = str(pdf_source)
    meta["schema_version"] = META_SCHEMA_VERSION
    _write_meta(pdf_name, meta)
    return meta


def update_pdf_meta(pdf_name: str, *, stage: str, done: bool, extra: dict | None = None) -> dict:
    """更新某 stage 的状态：``stages[stage] = {"done", "time", **extra}``。"""
    meta = load_pdf_meta(pdf_name)
    stages = meta.setdefault("stages", {})
    entry = {"done": done, "time": _now_iso()}
    if extra:
        entry.update(extra)
    stages[stage] = entry
    _write_meta(pdf_name, meta)
    return meta


def _write_meta(pdf_name: str, meta: dict) -> None:
    path = paths.pdf_meta_path(pdf_name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
