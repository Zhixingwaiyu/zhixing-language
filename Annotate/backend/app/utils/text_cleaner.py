"""
文本提取和清理工具模块
支持 PDF → 图片转换、图片读取、网页文本抓取
"""

from typing import Optional, IO, List
import io

import fitz  # PyMuPDF
import requests
from bs4 import BeautifulSoup
from PIL import Image

from .logger import get_logger

logger = get_logger(__name__)


def clean_text(text: str) -> Optional[str]:
    """统一换行并去除首尾空白。"""
    if not text:
        return ""

    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
    return "\n".join(lines)


def pdf_to_page_images(file_obj: IO[bytes], zoom: float = 2.0) -> List[bytes]:
    """将 PDF 每页渲染为 PNG 图片字节。"""
    file_obj.seek(0)
    pdf_data = file_obj.read()
    file_obj.seek(0)

    doc = fitz.open(stream=pdf_data, filetype="pdf")
    images: List[bytes] = []

    for page in doc:
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
        images.append(pix.tobytes("png"))

    doc.close()
    logger.info(f"PDF 共 {len(images)} 页已转为图片")
    return images


def image_file_to_bytes(file_obj: IO[bytes]) -> bytes:
    """读取图片文件并返回 PNG 字节。"""
    file_obj.seek(0)
    img = Image.open(file_obj)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    file_obj.seek(0)
    return buf.getvalue()


def fetch_and_extract_text_from_url(url: str, timeout: int = 15) -> str:
    """抓取网页并提取主要文本内容。"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        resp = requests.get(url, timeout=timeout, headers=headers)
        resp.raise_for_status()

        if resp.encoding is None or resp.encoding.lower() == "iso-8859-1":
            resp.encoding = resp.apparent_encoding

        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup(
            ["script", "style", "noscript", "meta", "link", "header", "footer", "nav"]
        ):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        cleaned_text = "\n".join(lines)

        logger.info(f"成功从 URL 提取文本：{url[:50]}...")
        return cleaned_text

    except Exception as e:
        logger.error(f"网页抓取失败: {e}")
        raise
