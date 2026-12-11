import argparse
from db import fetch_completed_papers, load_ocr_pages
from core import process_document_outline
from core import find_node_by_title
from tqdm import tqdm
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(description='从已完成论文中提取指定章节')
    parser.add_argument('--paper-root', type=str, default=r'D:\papers',
                        help='论文根目录')
    parser.add_argument('--output', type=str, default='../papers_output',
                        help='输出根目录')
    parser.add_argument('--limit', type=int, default=None,
                        help='处理论文数量上限，None 表示全部')
    parser.add_argument('--section', type=str, default='introduction',
                        help='要提取的章节名称')
    parser.add_argument('--batch-index', type=int, default=0,
                        help='使用的 batch 索引')
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    paper_root_dir = args.paper_root
    output_root = Path(args.output)
    output_root.mkdir(parents=True, exist_ok=True)

    papers = fetch_completed_papers(limit=args.limit)

    for paper in tqdm(papers, total=len(papers)):
        pdf_file = paper["pdf_file"]
        paper_name = Path(pdf_file).stem
        paper_dir = output_root / paper_name
        paper_dir.mkdir(parents=True, exist_ok=True)

        print(f"\n处理论文: {paper.get('title', pdf_file)}")

        ocr_pages = load_ocr_pages(pdf_file, paper_root_dir)
        model_output = paper['outline']['llm_filtered']['batches'][args.batch_index]['model_output']
        prompt_filled = paper['outline']['llm_filtered']['batches'][args.batch_index]['prompt_filled']
        (paper_dir / 'prompt_filled.txt').write_text(prompt_filled, encoding='utf-8')

        tree = process_document_outline(model_output, ocr_pages)

        node = find_node_by_title(tree, args.section)
        if node is None:
            print(f'无章节: {args.section}')
            continue

        id_ = str(paper['_id'])
        pdf_url = paper['pdf_url']
        title = paper['title']
        abstract = paper['abstract']

        (paper_dir / 'id.txt').write_text(id_, encoding='utf-8')
        (paper_dir / 'pdf_url.txt').write_text(pdf_url, encoding='utf-8')
        (paper_dir / 'title.txt').write_text(title, encoding='utf-8')

        sections_dir = paper_dir / 'sections'
        sections_dir.mkdir(parents=True, exist_ok=True)
        (sections_dir / 'abstract.txt').write_text(abstract, encoding='utf-8')
        (sections_dir / f'{args.section}.txt').write_text(node['content'], encoding='utf-8')