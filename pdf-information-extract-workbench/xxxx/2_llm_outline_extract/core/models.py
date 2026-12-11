"""LLM数据模型定义"""

from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class LLMBatchConfig:
    """LLM批次配置"""
    batch_index: int
    batch_serial_number: int
    prompt_template: str
    history_context: str
    candidate_markdown: str
    raw_headings: str


@dataclass
class LLMBatchResult:
    """LLM批次处理结果"""
    batch_index: int
    batch_serial_number: int
    prompt_filled: str
    candidate_headings_raw: str
    model_name: str
    model_output: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "batch_index": self.batch_index,
            "batch_serial_number": self.batch_serial_number,
            "prompt_filled": self.prompt_filled,
            "candidate_headings_raw": self.candidate_headings_raw,
            "model_name": self.model_name,
            "model_output": self.model_output,
        }
