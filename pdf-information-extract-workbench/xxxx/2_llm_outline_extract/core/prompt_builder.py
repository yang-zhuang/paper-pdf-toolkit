"""提示词构建逻辑"""

from typing import Dict, Any, Tuple


def build_history_context(llm_filtered: Dict[str, Any], batch_index: int) -> str:
    """从已保存的LLM结果中拼接历史上下文提纲

    Args:
        llm_filtered: LLM筛选结果
        batch_index: 当前批次索引

    Returns:
        历史上下文字符串
    """
    batches = llm_filtered.get("batches", [])
    if not batches or batch_index <= 0:
        return ""
    return "\n\n".join(item["model_output"] for item in batches)


def build_batch_prompt(
    heuristic_candidates: Dict[str, Any],
    batch_index: int,
    history_context: str,
) -> Tuple[str, str]:
    """构建当前批次的LLM提示词

    Args:
        heuristic_candidates: 启发式候选提纲
        batch_index: 批次索引
        history_context: 历史上下文

    Returns:
        (填充后的完整提示词, 原始候选提纲文本)
    """
    prompt_template = heuristic_candidates["llm_prompt_template"]
    batches = heuristic_candidates["batches_for_llm_outline_filter"]
    batch = batches[batch_index]

    # 当前候选提纲 - markdown格式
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


def determine_next_batch(heuristic_candidates: Dict[str, Any], llm_filtered: Dict[str, Any]) -> int | None:
    """确定下一个需要处理的批次索引

    Args:
        heuristic_candidates: 启发式候选提纲
        llm_filtered: LLM筛选结果

    Returns:
        下一个批次索引，所有批次已处理完时返回None
    """
    total = heuristic_candidates["total_batches_for_llm"]
    done = llm_filtered.get("processed_count", 0)
    if done >= total:
        return None
    return done
