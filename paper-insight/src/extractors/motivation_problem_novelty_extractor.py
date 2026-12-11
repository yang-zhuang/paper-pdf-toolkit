import re
from pathlib import Path

from src.pdf_text_parser import parse_pdf
from src.extractors.agnes_chat_with_thinking import agnes_chat
from src import paths
from src.pipeline_io import (
    save_llm_result,
    load_llm_result,
    llm_result_exists,
)

# agnes_chat 的默认文本模型（用于在 result.json 的 meta 中记录）
_DEFAULT_MODEL = "agnes-2.0-flash"


def _load_system_prompt():
    return open(paths.prompt_path("动机与研究问题提取.txt"), encoding="utf-8").read().strip()


def extract_introduction(pages_markdown):
    """从 pages_markdown 中截取标题、摘要、引言部分的内容。"""
    lines = []
    started = False
    for page in pages_markdown:
        for line in page.split("\n"):
            if "introduction" in line.lower():
                started = True
            if started and re.match(r"^##\s", line) and "introduction" not in line.lower():
                return "\n".join(lines)
            lines.append(line)
    return "\n".join(lines)


def extract_motivation_problem(pdf_path, output_dir=None, force=False):
    """提取论文的动机、研究问题与创新性。

    Args:
        pdf_path: PDF 文件路径（字符串或 Path）
        output_dir: （已弃用）保留仅为向后兼容，实际输出位置由 ``src.paths`` 决定。
        force: 是否忽略缓存强制重新调用大模型，默认 False。

    Returns:
        tuple: (pages_markdown, images_mapping, result)
            - pages_markdown (list[str]): 每页的 markdown 文本
            - images_mapping (dict): 图片映射
            - result (dict): {"thinking": 思考过程或 None, "content": 回答内容}

    LLM 的完整请求与响应会持久化到
    ``output/{pdf_name}/llm/motivation_problem_novelty/result.json``；
    再次调用时若已有结果则直接读回，跳过大模型请求（除非 ``force=True``）。
    """
    pdf_name = Path(pdf_path).stem
    extractor = paths.EXTRACTOR_MOTIVATION

    pages_markdown, images_mapping = parse_pdf(pdf_path, output_dir=output_dir)

    # 缓存命中：直接读回上次结果，不发请求
    if not force and llm_result_exists(pdf_name, extractor):
        print(f"[{extractor}] cache hit, loading saved result.")
        saved = load_llm_result(pdf_name, extractor)
        return pages_markdown, images_mapping, saved["response"]

    introduction_text = extract_introduction(pages_markdown)
    system_prompt = _load_system_prompt()

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": introduction_text},
    ]

    result = agnes_chat(messages=messages, enable_thinking=True)

    # 失败时不落盘（agnes_chat 出错会抛异常，不会走到这里）
    save_llm_result(
        pdf_name,
        extractor,
        request_messages=messages,
        response=result,
        meta_extras={
            "model": _DEFAULT_MODEL,
            "enable_thinking": True,
            "pdf_name": pdf_name,
            "pdf_source": str(paths.raw_pdf_path(Path(pdf_path).name)),
            "prompt_file": "动机与研究问题提取.txt",
        },
    )
    print(f"[{extractor}] result saved.")

    return pages_markdown, images_mapping, result


if __name__ == "__main__":
    _pdf_path = paths.raw_pdf_path("2605.24218v1---Quest TrainingFrontierDeepResearchAgents.pdf")
    pages_markdown, images_mapping, result = extract_motivation_problem(pdf_path=_pdf_path)

    if result.get("thinking"):
        print("==== 思考过程 ====")
        print(result["thinking"])

    print("==== 回答内容 ====")
    print(result["content"])
