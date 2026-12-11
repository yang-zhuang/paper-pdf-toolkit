"""命令行入口"""

import argparse
import sys
import re


def parse_years(s):
    """解析年份字符串，返回 (start, end) 元组。
       - 单年份：返回 (year, None)
       - 年份范围：返回 (start, end) 两个整数，确保 start <= end
    """
    pattern = r'^\s*(\d{4})\s*(?:-\s*(\d{4})\s*)?$'
    match = re.match(pattern, s)
    if not match:
        raise argparse.ArgumentTypeError(
            f"年份格式错误，应为 '2025' 或 '2024-2025' 或 '2024 - 2025'，得到: {s}"
        )
    start = int(match.group(1))
    end = match.group(2)
    if end is not None:
        end = int(end)
        if start > end:
            raise argparse.ArgumentTypeError(
                f"年份范围顺序错误：起始年份 {start} 不能大于结束年份 {end}"
            )
        return (start, end)
    else:
        return (start, start)


def main():
    parser = argparse.ArgumentParser(
        description="ACL Anthology 论文下载工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="示例:\n"
               "  python -m src download --venue ACL --years 2024 --max 5\n"
               "  python -m src download --venue EMNLP --years 2020-2025 --output papers\n"
               "  python -m src list NAACL --years 2024\n",
    )
    sub = parser.add_subparsers(dest="command")

    # download 子命令
    p_dl = sub.add_parser("download", help="下载论文 PDF 和摘要")
    p_dl.add_argument("--venue", choices=['ACL', 'EMNLP', 'NAACL', 'EACL', 'COLING',
                                          'AACL', 'WMT', 'SEMEVAL', 'CoNLL', 'LREC',
                                          'INTERSPEECH', 'ICASSP'],
                      default='ACL', help="会议名称 (默认: ACL)")
    p_dl.add_argument("--years",
                      type=parse_years,
                      default=parse_years('2025'),
                      help="年份，如 2025（单年）或 2024-2025（范围，支持空格）。默认: 2025")
    p_dl.add_argument("--output", default=r"F:\data\papers", help="输出目录 (默认: papers)")
    p_dl.add_argument("--max", type=int, default=50, help="最大下载数量")
    p_dl.add_argument("--no-abstracts", action="store_true", help="不下载摘要")
    p_dl.add_argument("--uri", default="mongodb://localhost:27017",
                      help="MongoDB 连接地址 (默认: mongodb://localhost:27017)")

    # list 子命令
    p_ls = sub.add_parser("list", help="列出论文（不下载）")
    p_ls.add_argument("venue", help="会议名称")
    p_ls.add_argument("--years", type=parse_years, required=True, help="年份，如 2024 或 2020-2025")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    from scraper import collect_paper_info
    from downloader import download_papers
    from db import get_db, upsert_papers_batch, get_stats, close

    start_year, end_year = args.years
    print(f"会议: {args.venue.upper()}  |  年份: {start_year}-{end_year}")

    if args.command == "list":
        papers = collect_paper_info(
            args.venue,
            start_year,
            end_year,
            fetch_abstract=False
        )
        print(f"\n共找到 {len(papers)} 篇论文:")
        for i, p in enumerate(papers, 1):
            print(f"  {i:3d}. [{p['year']}] {p['title']}")
        return

    # download
    db = get_db(args.uri)

    # 1. 先从数据库获取未完成的论文（pending/failed）
    from db import get_pending_papers
    pending_papers = get_pending_papers(db, venue=args.venue, start_year=start_year, end_year=end_year)
    print(f"数据库中有 {len(pending_papers)} 篇未完成论文（pending/failed）")

    # 2. 计算需要补充的论文数量
    pending_count = len(pending_papers)
    need_count = max(0, args.max - pending_count)

    if need_count > 0:
        print(f"需要再抓取 {need_count} 篇新论文以达到 {args.max} 篇")
        # 3. 抓取新论文（只抓取需要的数量）
        new_papers = collect_paper_info(
            args.venue,
            start_year,
            end_year,
            max_papers=need_count,  # ← 只抓取需要的数量
            fetch_abstract=not args.no_abstracts,
            db=db,
        )
        print(f"从网页抓取到 {len(new_papers)} 篇新论文")
    else:
        new_papers = []
        print(f"数据库中的论文已足够，无需抓取新论文")

    # 4. 合并：优先使用数据库中的（可能有更新信息），再添加新抓取的
    all_papers = {p["pdf_url"]: p for p in pending_papers}
    for p in new_papers:
        all_papers[p["pdf_url"]] = p

    papers = list(all_papers.values())

    # 5. 应用 max 参数限制（最终论文总数）
    papers = papers[:args.max]
    print(f"合并后共 {len(papers)} 篇论文待下载（限制: max={args.max}）")

    # 4. 保存新论文到数据库
    if new_papers:
        count = upsert_papers_batch(db, new_papers)
        print(f"已保存 {count} 篇新论文到数据库")

    if not papers:
        print("未找到任何论文")
        print("提示：所有论文可能已完成下载，或检查会议名称和年份")
        return

    print(f"\n找到 {len(papers)} 篇论文，开始下载...")

    count = download_papers(papers, args.output, db=db)
    print(f"\n下载完成！成功 {count} 篇")

    # 显示统计
    stats = get_stats(db, args.venue)
    print(f"数据库统计: {stats}")

    close()


if __name__ == "__main__":
    main()
