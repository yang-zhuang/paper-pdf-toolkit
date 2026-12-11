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

def extract_research_info(text, prompt_template):
    """调用大模型从完整文本中提取研究问题和解决方案（不分块）"""
    prompt = prompt_template.replace('{text}', text)

    messages = [HumanMessage(content=prompt)]

    response = client.invoke(messages)

    # 直接返回完整输出，不需要解析任何标签
    return response.content.strip()


def process_extraction(file_path, prompt_template, output_dir, skip_existing=True):
    """处理单个文件的信息提取（读取完整文本，不分块）

    Args:
        file_path: 输入文件路径
        prompt_template: prompt 模板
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
                        return True, str(file_path), 'skipped'
                except:
                    pass  # 如果读取失败，继续处理

        # 读取完整的 introduction.txt 文件（不分块、不分割）
        text = read_text_long(file_path, encoding='utf-8').strip()
        if not text:
            return False, str(file_path), 'failed'

        # 调用信息提取函数（一次性处理整个文件）
        result = extract_research_info(text, prompt_template)

        # 保存结果到 output_dir/result.txt
        mkdir_long(output_dir, exist_ok=True)
        write_text_long(result_file, result, encoding='utf-8')

        return True, str(file_path), 'success'
    except Exception as e:
        # 使用 ascii 编码避免特殊字符问题
        safe_path = str(file_path).encode('ascii', 'ignore').decode('ascii')
        print(f"\n[失败] {safe_path} | {type(e).__name__}: {str(e)}")
        return False, str(file_path), 'failed'


def main():
    parser = argparse.ArgumentParser(description="从论文引言中提取研究问题和解决方案")
    parser.add_argument("--workers", type=int, default=5, help="并行 worker 数量")
    parser.add_argument("--input", type=str, default="../papers_output", help="输入根目录")
    parser.add_argument("--section", type=str, default="introduction", help="要处理的章节文件名（不含扩展名），如 introduction、abstract")
    parser.add_argument("--prompt", type=str, default='prompts/extract_research_problem_and_solution_from_intro.txt',
                        help="prompt 模板文件路径，模板中使用 {text} 作为占位符")
    parser.add_argument("--no-resume", action="store_true",
                        help="不启用断点续传，强制重新处理所有文件")
    args = parser.parse_args()

    skip_existing = not args.no_resume

    # 加载 prompt 模板
    prompt_template = Path(__file__).parent.joinpath(args.prompt).read_text(encoding='utf-8')

    input_root = Path(args.input)
    section = args.section

    # 查找所有 sections/{section}.txt
    files = sorted(input_root.glob(f"**/sections/{section}.txt"))
    print(f"共找到 {len(files)} 个 {section}.txt 文件")

    if not files:
        return

    # 准备提取任务
    all_tasks = []
    skipped_count = 0
    for file_path in files:
        paper_dir = file_path.parent.parent  # sections 的父目录
        extract_dir = paper_dir / "extractions" / section
        result_file = extract_dir / "result.txt"

        # 检查是否需要跳过（断点续传）
        if skip_existing and result_file.exists():
            try:
                if read_text_long(result_file, encoding='utf-8').strip():
                    skipped_count += 1
                    continue
            except:
                pass

        all_tasks.append((file_path, prompt_template, extract_dir))

    if skip_existing and skipped_count > 0:
        print(f"已跳过 {skipped_count} 个已处理的文件（断点续传）")
    print(f"待处理 {len(all_tasks)} 个文件，使用 {args.workers} 个 worker\n")

    if not all_tasks:
        print("所有文件均已处理完成！")
        return

    # 并行提取
    success = 0
    fail = 0
    skipped = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(process_extraction, task[0], task[1], task[2], skip_existing): task for task in all_tasks}
        with tqdm(total=len(all_tasks), desc="提取进度") as pbar:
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
