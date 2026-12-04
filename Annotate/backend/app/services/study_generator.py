from typing import Dict, List, Optional
from ..utils.logger import get_logger
from ..utils.text_analyzer import analyze_text
from .llm_client import get_llm_client

import re

logger = get_logger(__name__)

_VISION_PROMPT = """
你是一个文档分析助手。请根据图片完成以下任务：

1. 【文本类型】判断这份资料是对话还是文章，如果是对话输出"dialog"，如果是文章输出"article"。
2. 【正文提取】识别图片中的文字，剔除非正文内容（如：章节编号、页码、页眉页脚、水印、图标说明、练习题编号等），只保留属于正文/对话的部分。
3. 【输出格式】严格按以下样例格式输出，不要有多余内容，尖括号内的内容不能修改按原样输出，<type></type>标签中按判断类型选择填入dialog或者article；<content></content>中填入正文/对话内容：

<answer><type>dialog</type><content>Hello!</content></answer>
"""


def _vision_ocr_and_clean(page_images: List[bytes]) -> Dict:
    """
    用视觉模型对图片直接做 OCR + 清洗，一步到位。

    Args:
        page_images: 页面图片字节列表

    Returns:
        {"text_type": "dialog"|"article", "cleaned_text": "..."}
    """
    llm = get_llm_client()

    all_texts = []
    text_type = "article"

    for i, raw_image in enumerate(page_images):
        # 压缩图片控制传输大小
        from PIL import Image as PILImage
        import io

        img = PILImage.open(io.BytesIO(raw_image))
        img.thumbnail((1024, 1024))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=80)
        compressed = buf.getvalue()

        raw = llm.generate(
            prompt=_VISION_PROMPT,
            system_prompt=None,
            image_bytes=compressed,
        )

        if not raw:
            logger.warning(f"第 {i + 1} 页视觉模型未返回结果")
            continue

        # 解析 <type> 和 <content> 标签
        type_match = re.search(r"<type>(.*?)</type>", raw, re.DOTALL)
        content_match = re.search(r"<content>(.*?)</content>", raw, re.DOTALL)

        if type_match and i == 0:
            text_type = type_match.group(1).strip()

        if content_match:
            page_text = content_match.group(1).strip()
            all_texts.append(page_text)
            logger.info(f"第 {i + 1} 页识别成功，长度: {len(page_text)}")
        else:
            # 标签解析失败，用整段输出作为 fallback
            logger.warning(f"第 {i + 1} 页未匹配到标签，使用原始输出")
            all_texts.append(raw.strip())

    cleaned_text = "\n".join(all_texts)
    logger.info(f"视觉模型处理完成: type={text_type}, 总长度={len(cleaned_text)}")
    return {"text_type": text_type, "cleaned_text": cleaned_text}


def _level_hint(level: str) -> str:
    """
    根据学习水平生成一段说明文本。
    """
    normalized = (level or "").lower()

    if normalized in {"beginner", "a1", "a2", "zero"}:
        return (
            "学习者为零基础/初级水平，请用非常简单的中文解释概念，"
            "多举生活化的例子，不要一次出现太长的目标语言句子。"
        )
    if normalized in {"intermediate", "b1", "b2"}:
        return (
            "学习者为中级水平，可以适当增加目标语言原句的比例，"
            "重点说明语法和表达差异，鼓励学习者自行概括。"
        )
    if normalized in {"advanced", "c1", "c2"}:
        return (
            "学习者为高级水平，可以使用较专业的术语和长句，"
            "多设计开放性问题和翻译/改写练习，减少过度直白的中文讲解。"
        )

    # 默认视为初级
    return (
        "默认按初级学习者处理，解释时尽量使用简单中文，"
        "必要时给出目标语言原句和对应的中文翻译。"
    )


def _split_to_blocks(text: str) -> List[Dict]:
    """
    按空行拆分段落。
    """
    raw = text.strip()
    if not raw:
        return []

    # 按空行拆段落
    parts = [p.strip() for p in raw.split("\n") if p.strip()]
    if not parts:
        parts = [raw]

    blocks: List[Dict] = []
    for idx, paragraph in enumerate(parts, start=1):
        blocks.append(
            {
                "blockId": f"b{idx}",
                "type": "paragraph",
                "raw_text": paragraph,
            }
        )
    return blocks


def _build_blocks_with_structure(
    text: str,
    target_language: str,
) -> Dict[str, List[Dict]]:
    """
    构造包含段落、句子和词级别 ID 的结构化 blocks。
    """
    blocks_meta = _split_to_blocks(text)
    blocks: List[Dict] = []
    sentences_flat: List[Dict] = []

    for b_index, block in enumerate(blocks_meta, start=1):
        sentences = analyze_text(block["raw_text"], b_index, target_language)
        sentences_flat.extend(sentences)
        blocks.append(
            {
                "blockId": f"b{b_index}",
                "type": block.get("type", "paragraph"),
                "sentences": sentences,
            }
        )

    return {"blocks": blocks, "sentences": sentences_flat}


def generate_study_materials(
    text: str,
    target_language: str = "Spanish",
    level: str = "beginner",
    purpose: Optional[str] = None,
    page_images: Optional[List[bytes]] = None,
) -> Dict:
    """
    根据输入文本和学习配置构造学习资料结果。
    如果提供了 page_images，会先用视觉模型清洗文本。
    """

    # 有页面图片 → 视觉模型 OCR + 清洗
    # 有文本 → 直接使用
    text_type = "article"
    if page_images:
        vision_result = _vision_ocr_and_clean(page_images)
        text_type = vision_result["text_type"]
        text = vision_result["cleaned_text"]

    approx_words = len(text) // 2
    level_hint = _level_hint(level)

    learning_profile: Dict[str, Optional[str]] = {
        "target_language": target_language,
        "level": level,
        "purpose": purpose,
        "level_hint_zh": level_hint,
    }

    outline: List[str] = [
        "一、文本整体概要",
        "二、重要概念与术语",
        "三、关键结论与应用方向",
    ]

    key_points: List[str] = [
        "关键点 1：根据原文梳理核心主题和论点。",
        "关键点 2：识别文中出现频率较高的概念和名词。",
        "关键点 3：关注作者给出的结论、建议或未来展望。",
    ]

    qa: List[Dict[str, str]] = [
        {
            "question": "本篇文本的主要讨论主题是什么？",
            "answer": "根据原文内容，概括出 1~2 句话的核心主题描述。",
        },
        {
            "question": "文中出现的关键术语有哪些？各自大致含义是什么？",
            "answer": "列出主要术语，并用自己的话进行简单解释。",
        },
    ]

    suggested_plan: List[str] = [
        "第一步：快速通读全文，了解大概结构和主旨。",
        "第二步：结合提纲，分段精读每一部分内容并做笔记。",
        "第三步：尝试回答自测问答，检查对核心内容的掌握情况。",
        "第四步：根据需要，整理个人总结或思维导图加深记忆。",
    ]

    structured = _build_blocks_with_structure(text, target_language)

    return {
        "learning_profile": learning_profile,
        "text_type": text_type,
        "summary": (
            f"本文本大约包含 {approx_words} 个词语，"
            f"目标学习语言为 {target_language}，当前按 {level} 水平生成学习资料。"
        ),
        "outline": outline,
        "key_points": key_points,
        "qa": qa,
        "suggested_plan": suggested_plan,
        "blocks": structured["blocks"],
        "sentences": structured["sentences"],
    }
