"""
启发式提纲提取 + Batch 构建器（独立单文件，仅依赖标准库）

用法:
    pages = ["一、引言\\n正文...", "二、方法\\n1.1 数据收集\\n正文..."]
    prompt = "你是一个提纲提取助手..."
    batches = run(pages, prompt_template=prompt)
"""

import re
from dataclasses import dataclass
from typing import List
from typing import List, Dict, Any


# ── 数据结构 ──────────────────────────────────────────

@dataclass
class HeadingLine:
    line_number: int
    text: str

    def to_dict(self):
        return {"line_number": self.line_number, "text": self.text}


@dataclass
class OutlineBlock:
    page_number: int
    headings: List[HeadingLine]
    markdown: str
    char_count: int
    title: str = ""  # 原始标题文本，heading texts 用 '\n\n' 拼接

    def to_dict(self):
        return {
            "page_number": self.page_number,
            "headings": [h.to_dict() for h in self.headings],
            "markdown": self.markdown,
            "char_count": self.char_count,
            "title": self.title,
        }


# ── 启发式检测 ────────────────────────────────────────

_CN = "[一二三四五六七八九十]+"
_WS = r"\s*"
_AR = rf"\d+{_WS}(?:\.{_WS}\d+)*"
_PU = r"[、\.:：．]"

_COMPILED = [re.compile(p) for p in [
    rf"^{_AR}{_WS}{_PU}", rf"^{_CN}{_WS}{_PU}",
    rf"^[\(（]{_WS}(?:\d+|{_CN}|[A-Za-z]){_WS}[\)）]",
    rf"^第{_WS}(?:{_CN}|\d+)", rf"^§{_WS}{_AR}",
    r"^附录\s*[：:]?", r"^附件\s*[：:]?", r"^附表\s*[：:]?", r"^附则\s*[：:]?",
]]


# ── 提纲检测器 ──
# 每个 detector 接收清洗后的文本，返回 bool
DETECTORS = {
    "regex":  lambda t: any(p.search(t) for p in _COMPILED),   # 编号模式（1.、一、、（一）、§1 等）
    "sharp":  lambda t: t.lstrip().startswith("#"),             # # 前缀
    "length": lambda t: 2 <= len(t) <= 40,                      # 长度范围
}


def is_heading(text: str, *, enable=None, min_len=2, max_len=40) -> bool:
    """
    判断一行文本是否为候选提纲标题

    enable: 启用的检测器名称集合，默认全部启用
    """
    if not text or not text.strip():
        return False
    t = text.strip()
    active = dict(DETECTORS)
    if min_len != 2 or max_len != 40:
        active["length"] = lambda t: min_len <= len(t) <= max_len
    if enable:
        active = {k: v for k, v in active.items() if k in enable}
    return any(fn(t) for fn in active.values())


# ── 核心流程 ──────────────────────────────────────────

def extract_page_outlines(
    page_dicts: List[Dict[str, Any]],
    *,
    skip_empty: bool = True,
    enable=None,
    min_len: int = 2,
    max_len: int = 40
) -> List[Dict[str, Any]]:
    """
    逐页提取候选提纲
    输入：字典列表 [{"page_number": int, "page_content": str}, ...]
    输出：带页码的标题列表 [{"page_number": int, "headings": List[HeadingLine]}, ...]
    """
    result = []
    for page_dict in page_dicts:
        page_num = page_dict["page_number"]
        content = page_dict["page_content"]
        headings = []

        for idx, raw_line in enumerate(content.splitlines()):
            if skip_empty and not raw_line.strip():
                continue
            if is_heading(raw_line, enable=enable, min_len=min_len, max_len=max_len):
                headings.append(HeadingLine(idx, raw_line.strip()))

        result.append({
            "page_number": page_num,
            "headings": headings
        })
    return result


def build_outline_blocks(
    page_results: List[Dict[str, Any]],
    max_preview: int = 500
) -> List[OutlineBlock]:
    """候选提纲 → OutlineBlock（含 markdown）"""
    blocks = []
    for res in page_results:
        page_num = res["page_number"]
        headings = res["headings"]
        preview_kw = max_preview

        # 构建 Markdown 预览表格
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

        blocks.append(OutlineBlock(
            page_number=page_num,
            headings=headings,
            markdown=md,
            char_count=len(md),
            title=title
        ))
    return blocks


def batch_with_prompt(
    blocks: List[OutlineBlock],
    prompt_template: str,
    max_chars: int = 3000
) -> List[List[OutlineBlock]]:
    """按 (markdown + prompt_template 字符数) batch 切分"""
    template_len = len(prompt_template)
    available = max_chars - template_len
    if available <= 0:
        return [blocks]

    batches, current_batch, current_chars = [], [], 0
    for block in blocks:
        if current_chars + block.char_count <= available:
            current_batch.append(block)
            current_chars += block.char_count
        else:
            batches.append(current_batch)
            current_batch, current_chars = [block], block.char_count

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
    enable=None,
    min_len: int = 2,
    max_len: int = 40
) -> List[List[Dict[str, Any]]]:  # 👈 直接输出字典格式
    """一站式入口：页面字典列表 → batch 数据"""
    page_results = extract_page_outlines(
        page_dicts,
        skip_empty=skip_empty,
        enable=enable,
        min_len=min_len,
        max_len=max_len
    )
    blocks = build_outline_blocks(page_results, max_preview=max_preview)
    batches = batch_with_prompt(blocks, prompt_template, max_chars=max_chars)

    # 关键：自动把所有对象转成字典
    return [[b.to_dict() for b in batch] for batch in batches]


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")

    # ── 新版输入格式：字典列表（含 page_number + page_content）──
    pages = [
        {"page_number": 1, "page_content": "一、引言\n这是正文内容...\n研究背景说明"},
        {"page_number": 2, "page_content": "二、方法\n1.1 数据收集\n1.2 模型训练\n详细说明文字"},
        {"page_number": 3, "page_content": "# 参考文献\n致谢"},
    ]

    prompt = "你是一个专业的文档分析助手，负责从OCR提取的文本中识别真正的文档提纲内容。"
    enable = {"regex", "sharp", "length"}

    batches = run(
        pages,
        prompt_template=prompt,
        max_chars=500,
        max_preview=200,
        enable=enable
    )

    # 输出结果
    print(f"Total: {len(batches)} batch(es)")
    for i, batch in enumerate(batches):
        print(f"\n--- Batch {i+1} ---")
        for block in batch:
            print(f"  Page {block.page_number}: {len(block.headings)} headings, {block.char_count} chars")
            print(f"  Title: {block.title!r}")