"""启发式检测规则"""

import re
from typing import Optional, List


# 正则表达式模式定义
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


def is_heuristic_candidate_heading(
    text: str,
    *,
    enable: Optional[List[str]] = None,
    min_len: int = 2,
    max_len: int = 40
) -> bool:
    """判断文本是否为候选提纲标题

    Args:
        text: 待检测文本
        enable: 启用的检测规则列表，如 ["number_rule", "markdown_sharp", "length_limit"]
        min_len: 最小长度限制
        max_len: 最大长度限制

    Returns:
        是否为候选标题
    """
    if not text or not text.strip():
        return False

    t = text.strip()
    active = dict(_HEADING_DETECTORS)

    if min_len != 2 or max_len != 40:
        active["length_limit"] = lambda s: min_len <= len(s) <= max_len

    if enable:
        active = {k: v for k, v in active.items() if k in enable}

    return any(fn(t) for fn in active.values())
