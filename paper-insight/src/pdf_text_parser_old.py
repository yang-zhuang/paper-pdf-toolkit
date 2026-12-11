import json
import os
import requests
import sys
import time
from pathlib import Path


class PaddleOCRProcessor:
    def __init__(self, token, model="PaddleOCR-VL-1.6", output_dir="output"):
        self.job_url = "https://paddleocr.aistudio-app.com/api/v2/ocr/jobs"
        self.headers = {"Authorization": f"bearer {token}"}
        self.model = model
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def submit_job(self, file_path):
        """提交OCR任务"""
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
        """处理OCR结果：每个 layoutParsingResults 元素为一页，图片按原始相对路径保存"""
        print("Downloading and processing results...")

        # 下载JSONL文件
        response = requests.get(jsonl_url)
        response.raise_for_status()

        # 保存原始JSONL
        jsonl_path = self.output_dir / f"{pdf_name}_ocr.jsonl"
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            f.write(response.text)

        # 每个 layout result 对应一页（与 bbb.py 一致），按顺序编号
        lines = response.text.strip().split('\n')
        pages_markdown = []
        page_num = 0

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

                # 图片按原始相对路径保存（如 imgs/xxx.jpg），
                # 这样 markdown 中的 <img src="imgs/xxx.jpg"> 引用无需修改即可正确解析
                for img_path, img_url in (markdown.get("images", {}) or {}).items():
                    try:
                        save_path = self.output_dir / img_path
                        save_path.parent.mkdir(parents=True, exist_ok=True)
                        self.download_file(img_url, save_path)
                        print(f"  Image saved: {save_path}")
                    except Exception as e:
                        print(f"  Warning: Failed to download image {img_path}: {e}")

                # 该 layout result 的 markdown 直接作为一页保存
                md_path = self.output_dir / f"{pdf_name}_page{page_num}.md"
                with open(md_path, 'w', encoding='utf-8') as f:
                    f.write(md_text)
                print(f"Page {page_num} saved: {md_path}")
                pages_markdown.append(md_text)

        print(f"Total pages written: {page_num}")
        return pages_markdown


def main():
    # 配置参数
    TOKEN = "f514c6d10b8e43fd471b2ff0ec036f476d02cc4d"  # 替换为你的token
    file_path = r"2601.15625v2---Fission-GRPO.pdf"

    # 提取文件名（不含扩展名）
    pdf_name = Path(file_path).stem

    # 创建处理器
    processor = PaddleOCRProcessor(token=TOKEN, output_dir="output")

    try:
        # 提交任务
        job_id = processor.submit_job(file_path)

        # 等待完成
        jsonl_url = processor.poll_job(job_id)

        # 处理结果，返回markdown列表
        pages_markdown = processor.process_results(jsonl_url, pdf_name)

        # 输出最终结果
        print("\n" + "=" * 50)
        print("Processing completed!")
        print(f"Total pages: {len(pages_markdown)}")
        print(f"Markdown files saved in: {processor.output_dir}")
        print(f"Images saved under: {processor.output_dir}")
        print("=" * 50)

        return pages_markdown

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    pages = main()