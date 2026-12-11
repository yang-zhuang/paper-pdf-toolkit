import os
import argparse
import concurrent.futures
from pathlib import Path

import openai
from dotenv import load_dotenv
from tqdm import tqdm
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage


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
client = ChatOpenAI(
        model=MODEL_NAME,
        base_url=BASE_URL,
        api_key=API_KEY,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
        extra_body={
            "top_k": 20,
            "chat_template_kwargs": {"enable_thinking": True},
        },
    )


# ==========================================

def call_llm_with_prompt(prompt_text):
    """直接使用 prompt_filled.txt 的内容调用大模型"""
    messages = [HumanMessage(content=prompt_text)]
    response = client.invoke(messages)
    return response.content.strip()


def process_prompt_filled_file(prompt_file_path, output_dir, skip_existing=True):
    """处理单个 prompt_filled.txt 文件

    Args:
        prompt_file_path: prompt_filled.txt 文件路径
        output_dir: 输出目录
        skip_existing: 是否跳过已存在的输出文件（断点续传）

    Returns:
        (success, file_path, status) 其中 status 为 'success', 'skipped', 'failed'
    """
    result_file = output_dir / "result.txt"

    try:
        # 检查是否已存在结果文件（断点续传）
        if skip_existing:
            if result_file.exists():
                try:
                    existing_content = read_text_long(result_file, encoding='utf-8').strip()
                    if existing_content:
                        return True, str(prompt_file_path), 'skipped'
                except:
                    pass

        # 读取 prompt_filled.txt 的内容
        prompt_text = read_text_long(prompt_file_path, encoding='utf-8').strip()
        if not prompt_text:
            return False, str(prompt_file_path), 'failed'

        # 直接调用大模型
        result = call_llm_with_prompt(prompt_text)

        # 保存结果
        mkdir_long(output_dir, exist_ok=True)
        write_text_long(result_file, result, encoding='utf-8')

        return True, str(prompt_file_path), 'success'
    except Exception as e:
        # 使用 ascii 编码避免特殊字符问题
        safe_path = str(prompt_file_path).encode('ascii', 'ignore').decode('ascii')
        print(f"\n[失败] {safe_path} | {type(e).__name__}: {str(e)}")
        return False, str(prompt_file_path), 'failed'


def main():
    parser = argparse.ArgumentParser(description="处理 prompt_filled.txt 并调用大模型")
    parser.add_argument("--workers", type=int, default=5, help="并行 worker 数量")
    parser.add_argument("--input", type=str, default="../papers_output", help="输入根目录")
    parser.add_argument("--no-resume", action="store_true",
                        help="不启用断点续传，强制重新处理所有文件")
    args = parser.parse_args()

    skip_existing = not args.no_resume

    input_root = Path(args.input)

    # 查找所有 prompt_filled.txt
    files = sorted(input_root.glob("**/prompt_filled.txt"))
    print(f"共找到 {len(files)} 个 prompt_filled.txt 文件")

    if not files:
        return

    # 准备任务
    all_tasks = []
    skipped_count = 0
    for file_path in files:
        paper_dir = file_path.parent  # prompt_filled.txt 所在目录
        output_dir = paper_dir / "outline_selection"
        result_file = output_dir / "result.txt"

        # 检查是否需要跳过（断点续传）
        if skip_existing and result_file.exists():
            try:
                if read_text_long(result_file, encoding='utf-8').strip():
                    skipped_count += 1
                    continue
            except:
                pass

        all_tasks.append((file_path, output_dir))

    if skip_existing and skipped_count > 0:
        print(f"已跳过 {skipped_count} 个已处理的文件（断点续传）")
    print(f"待处理 {len(all_tasks)} 个文件，使用 {args.workers} 个 worker\n")

    if not all_tasks:
        print("所有文件均已处理完成！")
        return

    # 并行处理
    success = 0
    fail = 0
    skipped = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(process_prompt_filled_file, task[0], task[1], skip_existing): task for task in all_tasks}
        with tqdm(total=len(all_tasks), desc="处理进度") as pbar:
            for future in concurrent.futures.as_completed(futures):
                ok, file_path, status = future.result()
                if status == 'success':
                    success += 1
                elif status == 'skipped':
                    skipped += 1
                else:
                    fail += 1
                pbar.set_postfix(成功=success, 失败=fail, 跳过=skipped)
                pbar.update(1)

    print(f"\n完成: 成功 {success}, 失败 {fail}, 跳过 {skipped}")


if __name__ == "__main__":
    main()
