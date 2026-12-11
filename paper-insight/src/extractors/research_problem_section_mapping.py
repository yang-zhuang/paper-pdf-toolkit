"""研究问题到论文章节的映射。

依赖前置的 motivation/problem/novelty 抽取结果（共享其 result.json 缓存）。
本 extractor 的结果持久化到
``output/{pdf_name}/llm/research_problem_section_mapping/result.json``，
再次调用时若已有结果则直接读回，跳过大模型请求。
"""

from pathlib import Path

from src import paths
from src.pipeline_io import save_llm_result, load_llm_result, llm_result_exists
from src.extractors.motivation_problem_novelty_extractor import extract_motivation_problem
from src.extractors.agnes_chat_with_thinking import agnes_chat

_DEFAULT_MODEL = "agnes-2.0-flash"


def _load_system_prompt():
    return open(
        paths.prompt_path("Research-Problem-to-Section-Mapping-Prompt.txt"),
        encoding="utf-8",
    ).read().strip()


def run_research_problem_section_mapping(pdf_filename, force=False):
    """将研究问题映射到论文的对应章节。

    Args:
        pdf_filename: ``data/raw/`` 下的 PDF 文件名（含 ``.pdf`` 后缀）。
        force: 是否忽略缓存强制重新调用大模型（会透传给前置 motivation 抽取），
            默认 False。

    Returns:
        dict: {"thinking": 思考过程或 None, "content": 回答内容}

    流程：取前置 motivation 抽取结果（命中其缓存则不重算）→ 提取论文目录（TOC）
    → 两者作为输入调用大模型 → 持久化结果。
    """
    pdf_name = Path(pdf_filename).stem
    extractor = paths.EXTRACTOR_SECTION_MAPPING
    pdf_path = paths.raw_pdf_path(pdf_filename)

    # 本 extractor 缓存命中：直接读回
    if not force and llm_result_exists(pdf_name, extractor):
        print(f"[{extractor}] cache hit, loading saved result.")
        saved = load_llm_result(pdf_name, extractor)
        return saved["response"]

    # 前置依赖：motivation/problem/novelty 抽取（命中其缓存则不重算）
    pages_markdown, _images_mapping, motivation_result = extract_motivation_problem(
        pdf_path, force=force
    )
    motivation_content = motivation_result["content"]

    # 提取论文目录：所有标题行（# 开头）
    toc_lines = []
    for page in pages_markdown:
        for line in page.split("\n"):
            if line.startswith("#"):
                toc_lines.append(line)
    toc = "\n".join(toc_lines)
    print(toc)

    system_prompt = _load_system_prompt()

    user_content = f"""
[输入数据 1：前置动机/问题/创新性报告]
```
{motivation_content.strip()}
```

[输入数据 2：论文完整目录 (TOC)]
```
{toc}
```
"""
    print(user_content.strip())

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]

    result = agnes_chat(messages=messages, enable_thinking=True)

    save_llm_result(
        pdf_name,
        extractor,
        request_messages=messages,
        response=result,
        meta_extras={
            "model": _DEFAULT_MODEL,
            "enable_thinking": True,
            "pdf_name": pdf_name,
            "pdf_source": str(pdf_path),
            "prompt_file": "Research-Problem-to-Section-Mapping-Prompt.txt",
        },
    )
    print(f"[{extractor}] result saved.")

    return result


if __name__ == "__main__":
    _result = run_research_problem_section_mapping("2601.15625v2---Fission-GRPO.pdf", force=True)

    if _result.get("thinking"):
        print("==== 思考过程 ====")
        print(_result["thinking"])

    print("==== 回答内容 ====")
    print(_result["content"])
