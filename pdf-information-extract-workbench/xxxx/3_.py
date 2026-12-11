import requests
import base64
import io
import fitz
from pathlib import Path


def fetch_image(url: str, headers: dict = None, save_path: str = None) -> list[str]:
    """下载图片 → 转Base64 + 可选保存到本地"""
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    img_bytes = resp.content

    # 保存逻辑
    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        with open(save_path, "wb") as f:
            f.write(img_bytes)

    return [base64.b64encode(img_bytes).decode('ascii')]


def fetch_pdf(url: str, headers: dict = None, save_dir: str = None, dpi: int = 144) -> list[str]:
    """下载PDF → 每页渲染为PNG → 转Base64列表 + 可选按页保存"""
    resp = requests.get(url, headers=headers, timeout=60)
    resp.raise_for_status()

    doc = fitz.open(stream=io.BytesIO(resp.content), filetype="pdf")
    base64_list = []

    if save_dir:
        Path(save_dir).mkdir(parents=True, exist_ok=True)

    mat = fitz.Matrix(dpi / 72, dpi / 72)

    for i, page in enumerate(doc):
        pix = page.get_pixmap(matrix=mat)
        img_bytes = pix.tobytes("png")

        # 1. 加入 base64 列表
        base64_list.append(base64.b64encode(img_bytes).decode('ascii'))

        # 2. 保存到本地（按页命名）
        if save_dir:
            save_path = Path(save_dir) / f"page_{i + 1:03d}.png"
            with open(save_path, "wb") as f:
                f.write(img_bytes)

    doc.close()
    return base64_list


# ================= 使用示例 =================
HEADERS = {"User-Agent": "Mozilla/5.0"}
PDF_URL = "http://192.168.110.74:9002/report-generate/agent-chat-ui/125c767f-038c-4f80-9105-605d5aba2adc/2026-05-13/cd08345f-5f8d-444d-94ec-3cd1190691f4-_______.pdf"
IMG_URL = "http://192.168.110.74:9002/report-generate/agent-chat-ui/125c767f-038c-4f80-9105-605d5aba2adc/2026-05-13/ccfb8c26-9186-49ea-ad7e-83bb1183b87f-____1.png"

# 🟢 场景1：仅获取 Base64（不写磁盘）
pdf_b64_only = fetch_pdf(PDF_URL, headers=HEADERS)
img_b64_only = fetch_image(IMG_URL, headers=HEADERS)

# 🟢 场景2：同时获取 Base64 并保存到本地文件夹
SAVE_DIR = "./output_assets"
pdf_b64_saved = fetch_pdf(PDF_URL, headers=HEADERS, save_dir=SAVE_DIR)
img_b64_saved = fetch_image(IMG_URL, headers=HEADERS, save_path=f"{SAVE_DIR}/source_image.png")

print(f"✅ 处理完成 | PDF: {len(pdf_b64_saved)} 页, 图片: {len(img_b64_saved)} 张")