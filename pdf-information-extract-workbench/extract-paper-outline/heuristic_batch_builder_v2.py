"""
启发式提纲提取 + 大模型Batch构建器
核心业务：启发式规则提取每页候选提纲 → 组装Batch → 供大模型筛选真正的文档提纲
输入：[{"page_number":页码, "page_content":页面文本}]
输出：业务语义化字典（直接用于大模型提纲筛选）
"""

import re
import json
from dataclasses import dataclass
from typing import List, Dict, Any


# ── 数据结构 ──────────────────────────────────────────
@dataclass
class HeuristicCandidateHeading:
    """启发式规则提取出的【候选标题行】"""
    line_number: int
    text: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "line_number_in_page": self.line_number,
            "candidate_heading_text": self.text
        }


@dataclass
class PageCandidateOutlineBlock:
    """单页【候选提纲块】（启发式提取结果）"""
    page_number: int
    candidate_headings: List[HeuristicCandidateHeading]
    markdown_preview_for_llm: str
    preview_char_count: int
    merged_candidate_titles: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "page_number": self.page_number,
            "heuristic_candidate_headings": [h.to_dict() for h in self.candidate_headings],
            "markdown_preview_for_llm": self.markdown_preview_for_llm,
            "preview_char_count": self.preview_char_count,
            "merged_candidate_titles": self.merged_candidate_titles
        }


# ── 启发式检测规则 ────────────────────────────────────────
_CN = "[一二三四五六七八九十]+"
_WS = r"\s*"
_AR = rf"\d+{_WS}(?:\.{_WS}\d+)*"
_PU = r"[、\.:：．]"

_HEURISTIC_RULES = [re.compile(p) for p in [
    rf"^{_AR}{_WS}{_PU}", rf"^{_CN}{_WS}{_PU}",
    rf"^[\(（]{_WS}(?:\d+|{_CN}|[A-Za-z]){_WS}[\)）]",
    rf"^第{_WS}(?:{_CN}|\d+)", rf"^§{_WS}{_AR}",
    r"^附录\s*[：:]?", r"^附件\s*[：:]?", r"^附表\s*[：:]?", r"^附则\s*[：:]?",
]]

# 启发式标题检测器
_HEADING_DETECTORS = {
    "number_rule": lambda t: any(p.search(t) for p in _HEURISTIC_RULES),
    "markdown_sharp": lambda t: t.lstrip().startswith("#"),
    "length_limit": lambda t: 2 <= len(t) <= 40,
}


def is_heuristic_candidate_heading(text: str, *, enable=None, min_len=2, max_len=40) -> bool:
    """启发式规则判断：当前行是否为【候选提纲标题】"""
    if not text or not text.strip():
        return False
    t = text.strip()
    active = dict(_HEADING_DETECTORS)
    if min_len != 2 or max_len != 40:
        active["length_limit"] = lambda s: min_len <= len(s) <= max_len
    if enable:
        active = {k: v for k, v in active.items() if k in enable}
    return any(fn(t) for fn in active.values())


# ── 核心业务流程 ──────────────────────────────────────────
def extract_candidate_outlines_by_heuristic(
    page_dicts: List[Dict[str, Any]],
    *,
    skip_empty: bool = True,
    enable=None,
    min_len: int = 2,
    max_len: int = 40
) -> List[Dict[str, Any]]:
    """【业务步骤1】：通过启发式规则，提取每页的【候选提纲】"""
    result = []
    for page_dict in page_dicts:
        page_num = page_dict["page_number"]
        content = page_dict["page_content"]
        candidate_headings = []

        for idx, raw_line in enumerate(content.splitlines()):
            if skip_empty and not raw_line.strip():
                continue
            # 修复笔误：raw → raw_line
            if is_heuristic_candidate_heading(raw_line, enable=enable, min_len=min_len, max_len=max_len):
                candidate_headings.append(HeuristicCandidateHeading(idx, raw_line.strip()))

        result.append({
            "page_number": page_num,
            "candidate_headings": candidate_headings
        })
    return result


def build_page_candidate_blocks(
    page_results: List[Dict[str, Any]],
    max_preview: int = 500
) -> List[PageCandidateOutlineBlock]:
    """【业务步骤2】：将每页候选提纲封装为标准块（用于大模型输入）"""
    blocks = []
    for res in page_results:
        page_num = res["page_number"]
        headings = res["candidate_headings"]
        preview_kw = max_preview

        lines = [
            f"第{page_num}页 | 启发式提取候选提纲：",
            f"| 页码 | 行号 | 候选标题预览（前{preview_kw}字符） |",
            "|------|------|---------------------|",
        ]
        for h in headings:
            preview = h.text[:preview_kw] + "..." if len(h.text) > preview_kw else h.text
            lines.append(f"| {page_num} | {h.line_number + 1} | {preview} |")

        md = "\n".join(lines)
        title = "\n\n".join(h.text for h in headings)

        blocks.append(PageCandidateOutlineBlock(
            page_number=page_num,
            candidate_headings=headings,
            markdown_preview_for_llm=md,
            preview_char_count=len(md),
            merged_candidate_titles=title
        ))
    return blocks


def build_batches_for_llm(
    blocks: List[PageCandidateOutlineBlock],
    prompt_template: str,
    max_chars: int = 3000
) -> List[List[PageCandidateOutlineBlock]]:
    """【业务步骤3】：为大模型筛选提纲，构建Batch（按字符数切割）"""
    template_len = len(prompt_template)
    available = max_chars - template_len
    if available <= 0:
        return [blocks]

    batches, current_batch, current_chars = [], [], 0
    for block in blocks:
        if current_chars + block.preview_char_count <= available:
            current_batch.append(block)
            current_chars += block.preview_char_count
        else:
            batches.append(current_batch)
            current_batch, current_chars = [block], block.preview_char_count

    if current_batch:
        batches.append(current_batch)
    return batches


# ── 最终入口：100% 业务语义化输出 ───────────────────────
def run(
    page_dicts: List[Dict[str, Any]],
    prompt_template: str,
    *,
    max_chars: int = 3000,
    max_preview: int = 500,
    skip_empty: bool = True,
    enable=None,
    min_len: int = 2,
    max_len: int = 40
) -> Dict[str, Any]:
    """
    一站式业务入口：
    1. 启发式提取每页候选提纲
    2. 构建大模型专用Batch
    3. 输出：用于大模型筛选【真正提纲】的标准数据
    """
    # 执行核心业务流程
    page_candidates = extract_candidate_outlines_by_heuristic(
        page_dicts, skip_empty=skip_empty, enable=enable, min_len=min_len, max_len=max_len
    )
    candidate_blocks = build_page_candidate_blocks(page_candidates, max_preview=max_preview)
    llm_batches = build_batches_for_llm(candidate_blocks, prompt_template, max_chars=max_chars)

    # 构建【业务语义化】最终结果
    total_llm_batches = len(llm_batches)
    total_input_pages = len(page_dicts)

    llm_batch_list = []
    for idx, batch in enumerate(llm_batches):
        llm_batch_list.append({
            "llm_batch_serial_number": idx + 1,
            "page_count_in_this_batch": len(batch),
            "page_candidate_outline_blocks": [b.to_dict() for b in batch]
        })

    # 🔥 修复核心：set 转 list（JSON不支持序列化set）
    enabled_rules = list(enable) if enable else ["number_rule", "markdown_sharp", "length_limit"]

    return {
        "process_business_purpose": "启发式规则提取每页候选提纲 → 组装Batch → 供大模型筛选文档真正提纲",
        "total_input_document_pages": total_input_pages,
        "total_batches_for_llm": total_llm_batches,
        "batches_for_llm_outline_filter": llm_batch_list,
        "llm_prompt_template": prompt_template,
        "heuristic_extract_config": {
            "max_char_limit_per_batch": max_chars,
            "max_preview_chars_per_heading": max_preview,
            "enabled_heuristic_rules": enabled_rules
        }
    }


# ── 测试验证 ──────────────────────────────────────────
if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")

    # 标准输入
    document_pages = [
        {"page_number": 1, "page_content": "一、引言\n这是正文内容...\n研究背景说明"},
        {"page_number": 2, "page_content": "二、方法\n1.1 数据收集\n1.2 模型训练\n详细说明文字"},
        {"page_number": 3, "page_content": "# 参考文献\n致谢"},
    ]

    llm_prompt = "你是一个专业的文档分析助手，负责从OCR提取的文本中识别真正的文档提纲内容。"
    enabled_heuristic_rules = ["number_rule", "markdown_sharp", "length_limit"]  # 直接用list，避免set问题

    # 业务语义化变量名，无任何抽象
    heuristic_candidate_outlines_for_llm_filter_batch = run(
        document_pages,
        prompt_template=llm_prompt,
        max_chars=500,
        max_preview=200,
        enable=enabled_heuristic_rules
    )

    # ✅ 完美序列化，零报错！
    json_output = json.dumps(heuristic_candidate_outlines_for_llm_filter_batch, ensure_ascii=False, indent=2)
    print("✅ 大模型提纲筛选专用批次数据（启发式提取结果）：")
    print(json_output)