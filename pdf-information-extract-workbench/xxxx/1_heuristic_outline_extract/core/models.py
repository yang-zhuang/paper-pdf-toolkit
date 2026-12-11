"""数据模型定义"""

from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass
class HeuristicCandidateHeading:
    """启发式规则提取出的候选标题行"""
    line_number: int
    text: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "line_number_in_page": self.line_number,
            "candidate_heading_text": self.text
        }


@dataclass
class PageCandidateOutlineBlock:
    """单页候选提纲块（启发式提取结果）"""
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
