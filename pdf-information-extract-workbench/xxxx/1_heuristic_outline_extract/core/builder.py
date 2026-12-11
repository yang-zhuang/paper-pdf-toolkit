"""核心提取和批次构建逻辑"""

from typing import List, Dict, Any, Optional
from .models import HeuristicCandidateHeading, PageCandidateOutlineBlock
from .detector import is_heuristic_candidate_heading


def extract_candidate_outlines_by_heuristic(
    page_dicts: List[Dict[str, Any]],
    *,
    skip_empty: bool = True,
    enable: Optional[List[str]] = None,
    min_len: int = 2,
    max_len: int = 40
) -> List[Dict[str, Any]]:
    """通过启发式规则提取每页的候选提纲

    Args:
        page_dicts: 页面列表 [{"page_number": 1, "page_content": "文本..."}, ...]
        skip_empty: 是否跳过空行
        enable: 启用的检测规则
        min_len: 最小长度限制
        max_len: 最大长度限制

    Returns:
        提取结果列表
    """
    result = []
    for page_dict in page_dicts:
        page_num = page_dict["page_number"]
        content = page_dict["page_content"]
        candidate_headings = []

        for idx, raw_line in enumerate(content.splitlines()):
            if skip_empty and not raw_line.strip():
                continue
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
    """将每页候选提纲封装为标准块

    Args:
        page_results: extract_candidate_outlines_by_heuristic 的返回结果
        max_preview: 每个标题的预览字符数

    Returns:
        候选提纲块列表
    """
    blocks = []
    for res in page_results:
        page_num = res["page_number"]
        headings = res["candidate_headings"]
        preview_kw = max_preview

        lines = [
            f"第{page_num}页候选内容：",
            f"| 页码 | 行号 | 内容预览（前{preview_kw}字符） |",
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
    """为大模型构建批次（按字符数切割）

    Args:
        blocks: 候选提纲块列表
        prompt_template: LLM提示模板
        max_chars: 每批次最大字符数

    Returns:
        批次列表
    """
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


def run(
    page_dicts: List[Dict[str, Any]],
    prompt_template: str,
    *,
    max_chars: int = 3000,
    max_preview: int = 500,
    skip_empty: bool = True,
    enable: Optional[List[str]] = None,
    min_len: int = 2,
    max_len: int = 40
) -> Dict[str, Any]:
    """一站式提取入口

    Args:
        page_dicts: 页面列表
        prompt_template: LLM提示模板
        max_chars: 每批次最大字符数
        max_preview: 每个标题预览字符数
        skip_empty: 是否跳过空行
        enable: 启用的检测规则
        min_len: 最小长度限制
        max_len: 最大长度限制

    Returns:
        业务语义化结果字典
    """
    # 执行核心业务流程
    page_candidates = extract_candidate_outlines_by_heuristic(
        page_dicts, skip_empty=skip_empty, enable=enable, min_len=min_len, max_len=max_len
    )
    candidate_blocks = build_page_candidate_blocks(page_candidates, max_preview=max_preview)
    llm_batches = build_batches_for_llm(candidate_blocks, prompt_template, max_chars=max_chars)

    # 构建业务语义化结果
    total_llm_batches = len(llm_batches)
    total_input_pages = len(page_dicts)

    llm_batch_list = []
    for idx, batch in enumerate(llm_batches):
        llm_batch_list.append({
            "llm_batch_serial_number": idx + 1,
            "page_count_in_this_batch": len(batch),
            "page_candidate_outline_blocks": [b.to_dict() for b in batch]
        })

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
