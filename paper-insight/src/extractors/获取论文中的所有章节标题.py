import re
from agnes_chat_with_thinking import agnes_chat

from src.pdf_text_parser import parse_pdf

# 对PDF进行解析
pages_markdown, images_mapping = parse_pdf(r"../../data/raw/2601.15625v2---Fission-GRPO.pdf", output_dir="../../output")

# 得到论文标题、论文摘要、论文引言中的内容
## 具体方法：遍历pages_markdown中每一页的ocr内容，找到 introduction，然后找到下一个标题
所有章节标题 = []
for page in pages_markdown:
    for line in page.split("\n"):
        if line.startswith("#"):
            所有章节标题.append(line)

print("\n".join(所有章节标题))
