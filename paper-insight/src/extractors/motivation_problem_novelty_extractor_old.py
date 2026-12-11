import re
from agnes_chat_with_thinking import agnes_chat

from src.pdf_text_parser import parse_pdf

# 对PDF进行解析
pages_markdown, images_mapping = parse_pdf(r"../../data/raw/2601.15625v2---Fission-GRPO.pdf", output_dir="../../output")

# 得到论文标题、论文摘要、论文引言中的内容
## 具体方法：遍历pages_markdown中每一页的ocr内容，找到 introduction，然后找到下一个标题
论文标题_论文摘要_论文引言 = []
引言开始 = False
引言结束 = False
for page in pages_markdown:
    for line in page.split("\n"):
        if "introduction" in line.lower():
            引言开始 = True

        # 引言开始后，遇到下一个非引言的章节标题（## 2、## 3...）时结束，不追加该行
        if 引言开始 and re.match(r"^##\s", line) and "introduction" not in line.lower():
            引言结束 = True
            break

        论文标题_论文摘要_论文引言.append(line)

    if 引言结束:
        break


system_prompt = open("../../prompts/动机与研究问题提取.txt", encoding="utf-8").read().strip()

messages = [
    {'role': 'system', 'content': system_prompt},
    {'role': 'user', 'content': '\n'.join(论文标题_论文摘要_论文引言)}
]


result = agnes_chat(messages=messages, enable_thinking=True)

if result.get("thinking"):
    print("==== 思考过程 ====")
    print(result["thinking"])

print("==== 回答内容 ====")
print(result["content"])