import os
import argparse
from pathlib import Path

import dotenv


def long_path(p):
    """Windows 下为路径添加 \\\\?\\ 前缀，突破 MAX_PATH 260 限制。"""
    p = str(Path(p).resolve())
    if os.name == 'nt':
        return f'\\\\?\\{p}'
    return p


def clean_extractions(input_root, section, dry_run=False):
    """
    清理 papers_output 下所有论文的 extractions/{section} 目录

    Args:
        input_root: papers_output 根目录
        section: 要清理的章节名称（如 introduction、abstract）
        dry_run: 如果为 True，只显示将要删除的文件，不实际删除
    """
    input_root = Path(input_root).resolve()
    extraction_dirs = sorted(input_root.glob(f"**/extractions/{section}"))

    if not extraction_dirs:
        print(f"未找到任何 extractions/{section} 目录")
        return

    print(f"找到 {len(extraction_dirs)} 个 extractions/{section} 目录\n")

    total_files = 0
    for extract_dir in extraction_dirs:
        # 查找该目录下的所有文件
        files = list(Path(long_path(extract_dir)).glob("*"))
        if files:
            # 安全地显示路径（处理特殊字符）
            try:
                rel_path = extract_dir.relative_to(input_root)
                print(f"[DIR] {rel_path}")
            except UnicodeEncodeError:
                print(f"[DIR] (路径包含特殊字符)")
            for file in files:
                try:
                    print(f"  - {file.name}")
                except UnicodeEncodeError:
                    print(f"  - (文件名包含特殊字符)")
                total_files += 1

    print(f"\n共找到 {total_files} 个文件")

    if dry_run:
        print("\n[模拟模式] 未删除任何文件。使用 --execute 参数来实际删除。")
        return

    # 实际删除文件
    confirm = input("\n确认删除以上所有文件？(yes/no): ")
    if confirm.lower() not in ['yes', 'y']:
        print("已取消")
        return

    deleted = 0
    for extract_dir in extraction_dirs:
        files = list(Path(long_path(extract_dir)).glob("*"))
        for file in files:
            try:
                if file.is_file():
                    file.unlink()
                    deleted += 1
                elif file.is_dir():
                    # 如果是子目录，递归删除
                    import shutil
                    shutil.rmtree(long_path(file))
                    deleted += 1
            except Exception as e:
                try:
                    print(f"[失败] {file}: {e}")
                except UnicodeEncodeError:
                    print(f"[失败] (路径包含特殊字符): {e}")

    print(f"\n[OK] 已删除 {deleted} 个文件")


def main():
    parser = argparse.ArgumentParser(description="清理 papers_output 下的提取结果")
    parser.add_argument("--input", type=str, default="../papers_output",
                        help="papers_output 根目录路径")
    parser.add_argument("--section", type=str, default="introduction",
                        help="要清理的章节名称（如 introduction、abstract）")
    parser.add_argument("--dry-run", action="store_true",
                        help="模拟运行，只显示将要删除的文件，不实际删除")
    parser.add_argument("--execute", action="store_true", default=True,
                        help="实际执行删除操作（需要手动确认）")
    args = parser.parse_args()

    if not args.execute and not args.dry_run:
        print("提示: 使用 --dry-run 查看将要删除的文件，使用 --execute 实际删除")
        args.dry_run = True

    clean_extractions(args.input, args.section, args.dry_run)


if __name__ == "__main__":
    main()
