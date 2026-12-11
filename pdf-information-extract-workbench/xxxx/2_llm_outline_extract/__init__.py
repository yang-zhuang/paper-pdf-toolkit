"""LLM提纲提取包

使用大语言模型从候选提纲中筛选真正的文档提纲
"""

from .core.filter import process_single_batch

__all__ = ["process_single_batch"]
