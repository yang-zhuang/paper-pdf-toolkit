import os
import glob
import re
import argparse
import concurrent.futures
from pathlib import Path

import openai
from dotenv import load_dotenv
from tqdm import tqdm

# 加载 .env 配置
load_dotenv()

BASE_URL = os.getenv('BASE_URL', 'http://localhost:8000/v1')
API_KEY = os.getenv('API_KEY', 'EMPTY')
MODEL_NAME = os.getenv('MODEL_NAME', 'Qwen3-8B-AWQ')
MAX_TOKENS = int(os.getenv('MAX_TOKENS', '8000'))
TEMPERATURE = float(os.getenv('TEMPERATURE', '0.7'))
TOP_P = float(os.getenv('TOP_P', '0.8'))
TOP_K = int(os.getenv('TOP_K', '20'))


def long_path(p):
    """Windows 下为路径添加 \\\\?\\ 前缀，突破 MAX_PATH 260 限制。"""
    p = str(Path(p).resolve())
    if os.name == 'nt':
        return f'\\\\?\\{p}'
    return p


def mkdir_long(p, exist_ok=False):
    """创建目录树，Windows 下逐级处理长路径。"""
    p = Path(p).resolve()
    parts = p.parts
    for i in range(1, len(parts) + 1):
        sub = Path(*parts[:i])
        try:
            sub.mkdir(exist_ok=True)
        except FileExistsError:
            if not exist_ok:
                raise
        except OSError:
            if os.name == 'nt':
                os.mkdir(f'\\?\\{sub}')
            else:
                raise


def write_text_long(p, content, **kwargs):
    """写入文本文件，自动处理 Windows 长路径。"""
    Path(long_path(p)).write_text(content, **kwargs)


def read_text_long(p, **kwargs):
    """读取文本文件，自动处理 Windows 长路径。"""
    return Path(long_path(p)).read_text(**kwargs)



# ================= 配置区 =================
client = openai.Client(
    base_url=BASE_URL,
    api_key=API_KEY
)


# ==========================================

def split_by_sentence(text, delimiters=None):
    """
    将文本按分隔符分割成块。
    遍历每一行，以任一分隔符结尾的行作为一个完整句块；
    不以分隔符结尾的行会与后续行拼接，直到遇到分隔符结尾。
    """
    if delimiters is None:
        delimiters = ['.']
    chunks = []
    current = []

    for line in text.split('\n'):
        current.append(line)
        if any(line.rstrip().endswith(d) for d in delimiters):
            chunks.append('\n'.join(current).strip())
            current = []

    # 处理最后没有以分隔符结尾的残余内容
    if current:
        chunks.append('\n'.join(current).strip())

    return chunks


def translate_chunk(text, prompt_template):
    """调用大模型翻译单个文本块，返回 (translation, thought)"""
    prompt = prompt_template.replace('{text}', text)

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
        extra_body={"top_p": TOP_P, "top_k": TOP_K}
    )
    raw = response.choices[0].message.content.strip()

    match = re.search(r'(.*?)</think.*?<target>(.*?)</target>', raw, re.DOTALL)
    if match:
        return match.group(2).strip(), match.group(1).strip()

    match = re.search(r'<target>(.*?)</target>', raw, re.DOTALL)
    if match:
        return match.group(1).strip(), ""

    # 降级：完整输出作为翻译
    return raw, ""


def process_chunk(task):
    """处理单个 chunk：翻译并保存结果。task = (chunk_text, idx, trans_dir, thought_dir, prompt_template)"""
    chunk_text, idx, trans_dir, thought_dir, prompt_template = task

    try:
        translation, thought = translate_chunk(chunk_text, prompt_template)

        # 保存翻译
        write_text_long(trans_dir / f"{idx:03d}.txt", translation, encoding='utf-8')

        # 保存思考（仅当有内容时）
        if thought:
            write_text_long(thought_dir / f"{idx:03d}.txt", thought, encoding='utf-8')

        return True, idx
    except Exception as e:
        print(f"[失败] chunk {idx:03d} | {e}")
        return False, idx


def main():
    parser = argparse.ArgumentParser(description="批量翻译论文章节")
    parser.add_argument("--workers", type=int, default=5, help="并行 worker 数量")
    parser.add_argument("--input", type=str, default="../papers_output", help="输入根目录")
    parser.add_argument("--section", type=str, default="introduction", help="要翻译的章节文件名（不含扩展名），如 introduction、abstract")
    parser.add_argument("--delimiters", type=str, nargs='+', default=['.'],
                        help="句子分割符列表，以任一字符结尾的行作为句块边界，默认 ['.']")
    parser.add_argument("--prompt", type=str, default='prompts/translate.txt',
                        help="翻译 prompt 模板文件路径，模板中使用 {text} 作为占位符")
    args = parser.parse_args()

    # 加载 prompt 模板
    prompt_template = Path(__file__).parent.joinpath(args.prompt).read_text(encoding='utf-8')

    input_root = Path(args.input)
    section = args.section

    # 1. 查找所有 sections/{section}.txt
    files = sorted(input_root.glob(f"**/sections/{section}.txt"))
    print(f"共找到 {len(files)} 个 {section}.txt 待翻译")

    if not files:
        return

    # 2. 预读取所有文件并分割
    all_tasks = []

    for file_path in files:
        text = read_text_long(file_path, encoding='utf-8').strip()
        if not text:
            continue

        chunks = split_by_sentence(text, delimiters=args.delimiters)
        if not chunks:
            continue

        paper_dir = file_path.parent
        trans_dir = paper_dir / "translations" / section
        thought_dir = paper_dir / "thoughts" / section
        mkdir_long(trans_dir, exist_ok=True)
        mkdir_long(thought_dir, exist_ok=True)

        start_idx = len(all_tasks)
        for i, chunk in enumerate(chunks):
            all_tasks.append((chunk, start_idx + i, trans_dir, thought_dir, prompt_template))

    print(f"共 {len(all_tasks)} 个翻译任务，使用 {args.workers} 个 worker\n")

    # 3. 并行翻译
    success = 0
    fail = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(process_chunk, task): task for task in all_tasks}
        with tqdm(total=len(all_tasks), desc="翻译进度") as pbar:
            for future in concurrent.futures.as_completed(futures):
                ok, idx = future.result()
                if ok:
                    success += 1
                else:
                    fail += 1
                pbar.set_postfix(成功=success, 失败=fail)
                pbar.update(1)

    print(f"\n完成: 成功 {success}, 失败 {fail}")


if __name__ == "__main__":
    main()
