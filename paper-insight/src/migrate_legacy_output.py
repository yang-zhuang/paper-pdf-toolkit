"""一次性迁移脚本：把旧的平铺 OCR 产物搬到 ``ocr/`` 子目录下。

旧形态（重构前）::

    output/{pdf_name}/ocr.jsonl
    output/{pdf_name}/page_*.md
    output/{pdf_name}/images_mapping.json
    output/{pdf_name}/imgs/

新形态（重构后）::

    output/{pdf_name}/ocr/ocr.jsonl
    output/{pdf_name}/ocr/page_*.md
    output/{pdf_name}/ocr/images_mapping.json
    output/{pdf_name}/ocr/imgs/

幂等：已是新结构则跳过。markdown 内的 ``![](imgs/xxx)`` 相对引用在迁移后
仍然正确——md 与 imgs 同步下沉到 ``ocr/`` 下，相对关系不变。

运行：``python -m src.migrate_legacy_output``
"""

import shutil
from pathlib import Path

from src import paths

# 需要从平铺根搬进 ocr/ 的文件
_LEGACY_FILES = ("ocr.jsonl", "images_mapping.json")
# 需要搬进 ocr/ 的目录
_LEGACY_DIRS = ("imgs",)


def is_legacy(pdf_dir: Path) -> bool:
    """是否为旧平铺形态：根下有 ocr.jsonl，且尚未有 ocr/ 子结构。"""
    if (pdf_dir / "ocr" / "ocr.jsonl").exists():
        return False
    return (pdf_dir / "ocr.jsonl").exists()


def migrate_one(pdf_dir: Path) -> bool:
    """把单个 PDF 目录的平铺产物搬进 ``ocr/``。返回是否实际迁移。"""
    if not is_legacy(pdf_dir):
        return False

    ocr_target = pdf_dir / "ocr"
    ocr_target.mkdir(parents=True, exist_ok=True)

    moved = []
    for name in _LEGACY_FILES:
        src = pdf_dir / name
        if src.exists():
            shutil.move(str(src), str(ocr_target / name))
            moved.append(name)

    for md in sorted(pdf_dir.glob("page_*.md")):
        shutil.move(str(md), str(ocr_target / md.name))
        moved.append(md.name)

    for name in _LEGACY_DIRS:
        src = pdf_dir / name
        if src.exists() and src.is_dir():
            shutil.move(str(src), str(ocr_target / name))
            moved.append(name + "/")

    print(f"  [{pdf_dir.name}] migrated: {', '.join(moved)}")
    return True


def main():
    if not paths.OUTPUT_DIR.exists():
        print(f"Output dir not found: {paths.OUTPUT_DIR}, nothing to migrate.")
        return

    print(f"Scanning {paths.OUTPUT_DIR} ...")
    migrated = 0
    skipped = 0
    for pdf_dir in sorted(paths.OUTPUT_DIR.iterdir()):
        if not pdf_dir.is_dir():
            continue
        if migrate_one(pdf_dir):
            migrated += 1
        else:
            skipped += 1

    print("-" * 50)
    print(f"Migrated {migrated} PDF dir(s); skipped {skipped} (already new layout or empty).")


if __name__ == "__main__":
    main()
