"""paper-insight 统一流水线入口。

串联三个阶段：OCR 解析 → motivation/problem/novelty 抽取 → 研究问题到章节映射。
每个阶段完成后更新 ``output/{pdf_name}/meta.json`` 的状态。

用法（从项目根运行）::

    python run_pipeline.py <pdf文件名>
    python run_pipeline.py 2601.15625v2---Fission-GRPO.pdf
    python run_pipeline.py 2601.15625v2---Fission-GRPO.pdf --force   # 忽略缓存

各阶段命中缓存（已有 result）会跳过实际调用，但 stage 仍标记为 done。
"""

import argparse
from pathlib import Path

from src import paths
from src.pipeline_io import set_pdf_source, update_pdf_meta
from src.pdf_text_parser import parse_pdf
from src.extractors.motivation_problem_novelty_extractor import extract_motivation_problem
from src.extractors.research_problem_section_mapping import run_research_problem_section_mapping


def run(pdf_filename, force=False):
    pdf_name = Path(pdf_filename).stem
    pdf_path = paths.raw_pdf_path(pdf_filename)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    print("=" * 60)
    print(f"Pipeline start: {pdf_filename}")
    print(f"  output root: {paths.pdf_output_root(pdf_name)}")
    print("=" * 60)

    set_pdf_source(pdf_name, pdf_path)

    # Stage 1: OCR / 文本解析
    print("\n[1/3] OCR / text parsing ...")
    pages_markdown, _images_mapping = parse_pdf(pdf_path)
    update_pdf_meta(
        pdf_name, stage=paths.STAGE_OCR, done=True, extra={"pages": len(pages_markdown)}
    )
    print(f"      OCR done: {len(pages_markdown)} pages.")

    # Stage 2: motivation / problem / novelty 抽取
    print("\n[2/3] motivation / problem / novelty extraction ...")
    _pages, _imgs, _motivation_result = extract_motivation_problem(pdf_path, force=force)
    update_pdf_meta(pdf_name, stage=paths.STAGE_MOTIVATION, done=True)
    print("      motivation done.")

    # Stage 3: 研究问题 → 章节映射
    print("\n[3/3] research problem -> section mapping ...")
    _section_result = run_research_problem_section_mapping(pdf_filename, force=force)
    update_pdf_meta(pdf_name, stage=paths.STAGE_SECTION_MAPPING, done=True)
    print("      section mapping done.")

    print("\n" + "=" * 60)
    print(f"Pipeline complete: {pdf_filename}")
    print(f"  meta: {paths.pdf_meta_path(pdf_name)}")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="paper-insight 流水线：OCR → motivation 抽取 → 研究问题到章节映射"
    )
    parser.add_argument(
        "pdf_filename",
        help="data/raw/ 下的 PDF 文件名，如 2601.15625v2---Fission-GRPO.pdf",
    )
    parser.add_argument(
        "--force", action="store_true", help="忽略缓存，强制重新调用大模型"
    )
    args = parser.parse_args()
    run(args.pdf_filename, force=args.force)


if __name__ == "__main__":
    main()
