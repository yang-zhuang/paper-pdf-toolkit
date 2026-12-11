"""LLM筛选核心逻辑"""

from typing import Dict, Any
from .models import LLMBatchResult
from .prompt_builder import build_batch_prompt, determine_next_batch


def process_single_batch(
    heuristic_candidates: Dict[str, Any],
    llm_filtered: Dict[str, Any],
    llm_invoke_fn,  # LLM调用函数，接收prompt字符串，返回模型输出
    batch_index: int | None = None,
) -> LLMBatchResult | None:
    """处理单个批次的LLM筛选

    Args:
        heuristic_candidates: 启发式候选提纲
        llm_filtered: LLM筛选结果
        llm_invoke_fn: LLM调用函数
        batch_index: 批次索引，None时自动检测下一个

    Returns:
        批次处理结果，无可处理批次时返回None
    """
    # 确定要处理的批次
    if batch_index is None:
        batch_index = determine_next_batch(heuristic_candidates, llm_filtered)
        if batch_index is None:
            return None

    total_batches = heuristic_candidates["total_batches_for_llm"]
    if batch_index >= total_batches:
        return None

    batch_serial = heuristic_candidates["batches_for_llm_outline_filter"][batch_index]["llm_batch_serial_number"]

    # 构建历史上下文
    history_context = ""
    if batch_index > 0:
        from .prompt_builder import build_history_context
        history_context = build_history_context(llm_filtered, batch_index)

    # 构建当前批次提示词
    filled_prompt, raw_headings = build_batch_prompt(heuristic_candidates, batch_index, history_context)

    # 调用LLM
    model_output = llm_invoke_fn(filled_prompt)

    # 构建结果
    result = LLMBatchResult(
        batch_index=batch_index,
        batch_serial_number=batch_serial,
        prompt_filled=filled_prompt,
        candidate_headings_raw=raw_headings,
        model_name="",  # 由调用方设置
        model_output=model_output,
    )

    return result
