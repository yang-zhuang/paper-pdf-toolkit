import json
import os
import requests
import sys
import time
from pathlib import Path
from dotenv import load_dotenv

from src import paths

load_dotenv()


class PaddleOCRProcessor:
    def __init__(self, token, model="PaddleOCR-VL-1.6", output_dir=None, pdf_name=""):
        """初始化 OCR 处理器。

        Args:
            token: PaddleOCR API token
            model: 模型名
            output_dir: （已弃用）保留仅为向后兼容签名；实际输出位置由 ``src.paths`` 决定。
            pdf_name: PDF 文件名（去后缀），用于定位输出目录
        """
        self.job_url = "https://paddleocr.aistudio-app.com/api/v2/ocr/jobs"
        self.headers = {"Authorization": f"bearer {token}"}
        self.model = model
        self.pdf_name = pdf_name
        # 始终落到 ocr/ 子目录；目录创建交给 process_results，这里不提前建。
        self.output_dir = paths.ocr_dir(pdf_name) if pdf_name else paths.OUTPUT_DIR

    def submit_job(self, file_path):
        """提交OCR任务"""
        file_path = str(file_path)
        optional_payload = {
            "useDocOrientationClassify": False,
            "useDocUnwarping": False,
            "useChartRecognition": False,
        }

        print(f"Processing file: {file_path}")

        if file_path.startswith("http"):
            self.headers["Content-Type"] = "application/json"
            payload = {
                "fileUrl": file_path,
                "model": self.model,
                "optionalPayload": optional_payload
            }
            response = requests.post(self.job_url, json=payload, headers=self.headers)
        else:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")

            data = {
                "model": self.model,
                "optionalPayload": json.dumps(optional_payload)
            }
            with open(file_path, "rb") as f:
                files = {"file": f}
                response = requests.post(self.job_url, headers=self.headers, data=data, files=files)

        response.raise_for_status()
        job_id = response.json()["data"]["jobId"]
        print(f"Job submitted successfully. Job ID: {job_id}")
        return job_id

    def poll_job(self, job_id):
        """轮询任务状态"""
        print("Start polling for results...")

        while True:
            response = requests.get(f"{self.job_url}/{job_id}", headers=self.headers)
            response.raise_for_status()
            data = response.json()["data"]
            state = data["state"]

            if state == 'pending':
                print("Status: pending")
            elif state == 'running':
                progress = data.get('extractProgress', {})
                total = progress.get('totalPages', '?')
                extracted = progress.get('extractedPages', '?')
                print(f"Status: running ({extracted}/{total} pages)")
            elif state == 'done':
                progress = data['extractProgress']
                print(f"Job completed! Extracted {progress['extractedPages']} pages")
                return data['resultUrl']['jsonUrl']
            elif state == 'failed':
                raise Exception(f"Job failed: {data['errorMsg']}")

            time.sleep(5)

    def download_file(self, url, save_path):
        """下载文件"""
        response = requests.get(url)
        response.raise_for_status()
        with open(save_path, 'wb') as f:
            f.write(response.content)
        return response

    def process_results(self, jsonl_url, pdf_name):
        """处理OCR结果：每个 layoutParsingResults 元素为一页，图片按原始相对路径保存。

        所有产物落到 ``output/{pdf_name}/ocr/`` 子目录下。
        """
        print("Downloading and processing results...")

        # 确保输出目录存在
        out_dir = paths.ocr_dir(pdf_name)
        out_dir.mkdir(parents=True, exist_ok=True)

        # 下载JSONL文件
        response = requests.get(jsonl_url)
        response.raise_for_status()

        # 保存原始JSONL
        jsonl_path = paths.ocr_jsonl_path(pdf_name)
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            f.write(response.text)

        # 每个 layout result 对应一页，按顺序编号
        lines = response.text.strip().split('\n')
        pages_markdown = []
        page_num = 0
        images_mapping = {}

        print(f"Parsing {len(lines)} JSONL lines...")

        for line in lines:
            line = line.strip()
            if not line:
                continue

            try:
                result = json.loads(line).get("result", {})
            except json.JSONDecodeError as e:
                print(f"Warning: Failed to parse a line: {e}")
                continue

            for res in result.get("layoutParsingResults", []) or []:
                page_num += 1
                markdown = res.get("markdown", {}) or {}
                md_text = markdown.get("text", "")

                # 图片按原始相对路径保存（自然下沉到 ocr/imgs/ 下）
                for img_path, img_url in (markdown.get("images", {}) or {}).items():
                    try:
                        save_path = out_dir / img_path
                        save_path.parent.mkdir(parents=True, exist_ok=True)
                        self.download_file(img_url, save_path)
                        print(f"  Image saved: {save_path}")

                        # 记录图片映射：本地相对路径 -> 原始URL
                        images_mapping[str(img_path)] = img_url
                    except Exception as e:
                        print(f"  Warning: Failed to download image {img_path}: {e}")

                # 该 layout result 的 markdown 直接作为一页保存
                md_path = paths.page_md_path(pdf_name, page_num)
                with open(md_path, 'w', encoding='utf-8') as f:
                    f.write(md_text)
                print(f"Page {page_num} saved: {md_path}")
                pages_markdown.append(md_text)

        # 保存图片映射文件
        mapping_path = paths.images_mapping_path(pdf_name)
        with open(mapping_path, 'w', encoding='utf-8') as f:
            json.dump(images_mapping, f, ensure_ascii=False, indent=2)
        print(f"Images mapping saved: {mapping_path} ({len(images_mapping)} images)")

        self.images_mapping = images_mapping
        print(f"Total pages written: {page_num}")
        return pages_markdown


def parse_pdf(file_path, output_dir=None, token=None):
    """解析PDF文件，返回按页码分割的markdown列表。

    Args:
        file_path: PDF文件路径（字符串或 Path）或URL
        output_dir: （已弃用）保留仅为向后兼容，实际输出位置由 ``src.paths`` 决定。
        token: API token，默认从环境变量 PADDLEOCR_TOKEN 读取

    Returns:
        tuple: (pages_markdown, images_mapping)
            pages_markdown: 按页码顺序排列的markdown内容列表
            images_mapping: 图片映射字典 {本地路径: 原始URL}

    Raises:
        ValueError: 未提供token且环境变量也未设置时
    """
    if token is None:
        token = os.getenv("PADDLEOCR_TOKEN")
    if not token:
        raise ValueError("PADDLEOCR_TOKEN is not set. Please set it in .env or pass it explicitly.")

    pdf_name = Path(file_path).stem

    # 检查是否已有结果，防止重复请求（兼容新 ocr/ 结构与旧平铺结构）
    existing = paths.resolve_ocr_location(pdf_name)
    if existing is not None:
        print(f"OCR output already exists at {existing}, skipping OCR request.")
        md_files = sorted(existing.glob("page_*.md"), key=lambda f: int(f.stem.split("_")[1]))
        pages_markdown = [f.read_text(encoding='utf-8') for f in md_files]
        mapping_path = existing / "images_mapping.json"
        images_mapping = json.loads(mapping_path.read_text(encoding='utf-8'))
        return pages_markdown, images_mapping

    processor = PaddleOCRProcessor(token=token, output_dir=output_dir, pdf_name=pdf_name)

    job_id = processor.submit_job(file_path)
    jsonl_url = processor.poll_job(job_id)
    return processor.process_results(jsonl_url, pdf_name), processor.images_mapping


def main():
    try:
        pages_markdown, images_mapping = parse_pdf(
            paths.raw_pdf_path("2601.15625v2---Fission-GRPO.pdf")
        )

        print("\n" + "=" * 50)
        print("Processing completed!")
        print(f"Total pages: {len(pages_markdown)}")
        print("=" * 50)

        return pages_markdown

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    pages = main()
