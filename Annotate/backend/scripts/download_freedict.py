#!/usr/bin/env python3
"""
scripts/download_freedict.py
从 FreeDict GitHub Releases 下载 TEI 词库，解析后转存为本项目 JSON 格式。

用法：
    # 下载并转换所有支持语言（es/fr/ru）
    python scripts/download_freedict.py

    # 只处理西班牙语
    python scripts/download_freedict.py --lang es

    # 指定输出目录
    python scripts/download_freedict.py --out config/dictionaries

TEI 解析说明：
    FreeDict 采用 TEI P5 XML 格式，每个条目结构大致为：
    <entry>
      <form><orth>word</orth></form>
      <gramGrp><pos>n</pos></gramGrp>
      <sense><def>definition</def><usg>example</usg></sense>
    </entry>
"""

import argparse
import csv
import io
import json
import logging
import os
import re
import ssl
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

# 确保能导入项目模块
sys.path.insert(0, str(Path(__file__).parent.parent))

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# ------------------------------------------------------------------
# 下载源（TEI tar.xz）
# ------------------------------------------------------------------

SOURCES = {
    # 英语：ECDICT（英中词典，含音标和中文释义）
    "en": {
        "type": "ecdict",
        "url": "https://github.com/skywind3000/ECDICT/releases/download/1.0.28/ecdict-sqlite-28.zip",
        "db_name": "stardict.db",
    },
    # 西班牙语-英语
    "es": {
        "type": "tei",
        "url": "https://download.freedict.org/dictionaries/spa-eng/0.3.1/freedict-spa-eng-0.3.1.src.tar.xz",
        "tei_glob": "freedict-spa-eng.tei",
    },
    # 法语-英语
    "fr": {
        "type": "tei",
        "url": "https://download.freedict.org/dictionaries/fra-eng/0.4.1/freedict-fra-eng-0.4.1.src.tar.xz",
        "tei_glob": "freedict-fra-eng.tei",
    },
    # 俄语-英语
    "ru": {
        "type": "tei",
        "url": "https://download.freedict.org/dictionaries/rus-eng/2025.11.23/freedict-rus-eng-2025.11.23.src.tar.xz",
        "tei_glob": "freedict-rus-eng.tei",
    },
}

# TEI 命名空间
TEI_NS = {"tei": "http://www.tei-c.org/ns/1.0"}

# 词性映射（英文缩写 → 中文）
POS_MAP = {
    "n": "名词", "noun": "名词",
    "v": "动词", "verb": "动词", "vt": "及物动词", "vi": "不及物动词",
    "adj": "形容词", "a": "形容词",
    "adv": "副词",
    "prep": "介词", "prp": "介词",
    "conj": "连词",
    "pron": "代词", "prn": "代词",
    "interj": "感叹词", "int": "感叹词",
    "art": "冠词",
    "num": "数词",
}


# ------------------------------------------------------------------
# 下载
# ------------------------------------------------------------------

def download_file(url: str, dest: str) -> bool:
    """下载文件到 dest，显示进度"""
    logger.info(f"下载: {url}")
    try:
        # 绕过 SSL 证书验证（企业/学校网络常见问题）
        ssl_ctx = ssl.create_default_context()
        ssl_ctx.check_hostname = False
        ssl_ctx.verify_mode = ssl.CERT_NONE

        def _progress(count, block_size, total_size):
            if total_size > 0:
                pct = min(count * block_size * 100 // total_size, 100)
                print(f"\r  进度: {pct}%", end="", flush=True)

        opener = urllib.request.build_opener(
            urllib.request.HTTPSHandler(context=ssl_ctx)
        )
        urllib.request.install_opener(opener)
        urllib.request.urlretrieve(url, dest, reporthook=_progress)
        print()
        logger.info(f"下载完成 -> {dest}")
        return True
    except Exception as e:
        logger.error(f"下载失败: {e}")
        return False


# ------------------------------------------------------------------
# TEI 解析
# ------------------------------------------------------------------

def parse_tei(tei_path: str) -> dict:
    """
    解析 FreeDict TEI P5 XML，返回 {word: [entry, ...]}。

    FreeDict 实际结构（spa-eng / fra-eng / rus-eng）：
        <entry>
          <form><orth>palabra</orth></form>
          <gramGrp><pos>n</pos></gramGrp>          ← 可能没有
          <sense>
            <cit type="trans"><quote>word</quote></cit>
            <def>definition text</def>             ← 部分词库有
          </sense>
        </entry>

    释义来源优先级：<cit type="trans"><quote> → <def>
    """
    logger.info(f"解析 TEI: {tei_path}")
    result = {}

    try:
        tree = ET.parse(tei_path)
        root = tree.getroot()
    except ET.ParseError as e:
        logger.error(f"XML 解析错误: {e}")
        return result

    # 提取命名空间前缀
    ns = ""
    if root.tag.startswith("{"):
        ns_uri = root.tag.split("}")[0].lstrip("{")
        ns = f"{{{ns_uri}}}"

    def fa(elem, tag):
        """findall with ns"""
        return elem.findall(f".//{ns}{tag}")

    entry_count = 0
    for entry in fa(root, "entry"):
        # 词头
        orths = fa(entry, "orth")
        if not orths or not orths[0].text:
            continue
        word = orths[0].text.strip().lower()
        if not word:
            continue

        # 词性
        pos_raw = ""
        pos_nodes = fa(entry, "pos")
        if pos_nodes and pos_nodes[0].text:
            pos_raw = pos_nodes[0].text.strip()
        pos = POS_MAP.get(pos_raw.lower(), pos_raw or "")

        # 逐 sense 提取释义
        senses = fa(entry, "sense")
        if not senses:
            senses = [entry]   # 没有 sense 标签时把整个 entry 当 sense 处理

        entries = []
        for sense in senses:
            # 优先取 <cit type="trans"><quote>
            translations = []
            for cit in sense.findall(f".//{ns}cit"):
                if cit.get("type") == "trans":
                    q = cit.find(f"{ns}quote")
                    if q is not None and q.text:
                        translations.append(q.text.strip())

            # 其次取 <def>
            if not translations:
                for d in sense.findall(f".//{ns}def"):
                    if d.text:
                        translations.append(d.text.strip())

            if not translations:
                continue

            definition = "; ".join(translations)

            # 例句：<usg> 或 <eg><q>
            example = ""
            for usg in sense.findall(f".//{ns}usg"):
                if usg.text:
                    example = usg.text.strip()
                    break
            if not example:
                for q in sense.findall(f".//{ns}q"):
                    if q.text:
                        example = q.text.strip()
                        break

            entries.append({
                "pos": pos,
                "definition": definition,
                "example": example,
            })

        if entries:
            if word not in result:
                result[word] = entries
            else:
                result[word].extend(entries)
            entry_count += 1

    logger.info(f"解析完成: {entry_count} 个词条")
    return result


# ------------------------------------------------------------------
# ECDICT 解析（英语专用）
# ------------------------------------------------------------------

# ECDICT translation 字段里的词性前缀 → 中文
ECDICT_POS_MAP = {
    "n.": "名词", "v.": "动词", "vt.": "及物动词", "vi.": "不及物动词",
    "adj.": "形容词", "adv.": "副词", "prep.": "介词", "conj.": "连词",
    "pron.": "代词", "interj.": "感叹词", "art.": "冠词", "num.": "数词",
    "abbr.": "缩写", "pl.": "复数名词",
}


def parse_ecdict_translation(raw: str):
    """
    将 ECDICT translation 字段解析为 [{pos, definition}] 列表。

    原始格式示例：
        "n. 放弃；遗弃\nvt. 放弃，抛弃\nn. 放任，狂热"
    """
    if not raw:
        return []
    results = []
    for line in raw.replace("\\n", "\n").splitlines():
        line = line.strip()
        if not line:
            continue
        pos = ""
        definition = line
        for prefix, pos_zh in ECDICT_POS_MAP.items():
            if line.lower().startswith(prefix):
                pos = pos_zh
                definition = line[len(prefix):].strip()
                break
        if definition:
            results.append({"pos": pos, "definition": definition, "example": ""})
    return results


def process_ecdict(info: dict, out_dir: str, out_path: str) -> bool:
    """下载并解析 ECDICT SQLite → en.json"""
    import sqlite3

    with tempfile.TemporaryDirectory() as tmpdir:
        archive_path = os.path.join(tmpdir, "ecdict.zip")

        if not download_file(info["url"], archive_path):
            return False

        logger.info("解压 ECDICT...")
        try:
            with zipfile.ZipFile(archive_path, "r") as zf:
                zf.extractall(tmpdir)
        except Exception as e:
            logger.error(f"解压失败: {e}")
            return False

        # 找 .db 文件
        db_path = None
        for root_dir, _, files in os.walk(tmpdir):
            for fname in files:
                if fname.endswith(".db"):
                    db_path = os.path.join(root_dir, fname)
                    break
            if db_path:
                break

        if not db_path:
            logger.error("找不到 ECDICT .db 文件")
            return False

        logger.info(f"读取 SQLite: {db_path}")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # 过滤策略：保留有中文释义且属于常用词的条目
        #   - collins >= 1（柯林斯星级）
        #   - oxford = 1（牛津词汇）
        #   - tag 含 zk/ky/cet4/cet6/ielts/toefl/gre
        #   - bnc/frq 有频率数据（frq <= 50000）
        cursor.execute("""
            SELECT word, phonetic, translation, exchange
            FROM stardict
            WHERE translation IS NOT NULL AND translation != ''
              AND (
                  collins >= 1
                  OR oxford = 1
                  OR tag LIKE '%zk%'
                  OR tag LIKE '%cet%'
                  OR tag LIKE '%ielts%'
                  OR tag LIKE '%toefl%'
                  OR tag LIKE '%gre%'
                  OR (frq > 0 AND frq <= 50000)
                  OR (bnc > 0 AND bnc <= 20000)
              )
        """)
        rows = cursor.fetchall()
        conn.close()

        logger.info(f"筛选后词条数: {len(rows)}")

        result = {}
        for word, phonetic, translation, exchange in rows:
            if not word or not translation:
                continue
            word_key = word.lower().strip()
            entries = parse_ecdict_translation(translation)
            if not entries:
                continue
            # 把音标加到第一个条目（英语特有字段）
            if phonetic:
                entries[0]["phonetic"] = phonetic.strip()
            result[word_key] = entries

        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, separators=(",", ":"))

        size_kb = os.path.getsize(out_path) // 1024
        logger.info(f"保存成功: {out_path} ({len(result)} 词条, {size_kb} KB)")
        return True


# ------------------------------------------------------------------
# 主流程
# ------------------------------------------------------------------

def process_language(lang: str, out_dir: str) -> bool:
    info = SOURCES.get(lang)
    if not info:
        logger.error(f"未知语言: {lang}")
        return False

    out_path = os.path.join(out_dir, f"{lang}.json")

    # 英语走 ECDICT 专属流程
    if info.get("type") == "ecdict":
        return process_ecdict(info, out_dir, out_path)

    with tempfile.TemporaryDirectory() as tmpdir:
        archive_path = os.path.join(tmpdir, f"{lang}.tar.xz")

        # 下载
        if not download_file(info["url"], archive_path):
            return False

        # 解压
        logger.info("解压中...")
        try:
            with tarfile.open(archive_path, "r:xz") as tar:
                tar.extractall(tmpdir)
        except Exception as e:
            logger.error(f"解压失败: {e}")
            return False

        # 找 TEI 文件（按 tei_glob 模糊匹配）
        tei_path = None
        tei_glob = info["tei_glob"]
        for root_dir, _, files in os.walk(tmpdir):
            for fname in files:
                if fname.endswith(".tei") and tei_glob.split(".")[0] in fname:
                    tei_path = os.path.join(root_dir, fname)
                    break
            if tei_path:
                break
        # fallback：找任意 .tei
        if not tei_path:
            for root_dir, _, files in os.walk(tmpdir):
                for fname in files:
                    if fname.endswith(".tei"):
                        tei_path = os.path.join(root_dir, fname)
                        break
                if tei_path:
                    break

        if not tei_path:
            logger.error(f"找不到 TEI 文件，解压内容: {os.listdir(tmpdir)}")
            return False

        # 解析
        data = parse_tei(tei_path)
        if not data:
            logger.error("解析结果为空")
            return False

        # 保存
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

        size_kb = os.path.getsize(out_path) // 1024
        logger.info(f"保存成功: {out_path} ({len(data)} 词条, {size_kb} KB)")
        return True


def main():
    parser = argparse.ArgumentParser(description="下载并转换 FreeDict 词库")
    parser.add_argument("--lang", choices=["en", "es", "fr", "ru"],
                        help="只处理指定语言（默认全部）")
    parser.add_argument("--out", default="config/dictionaries",
                        help="输出目录（默认 config/dictionaries）")
    args = parser.parse_args()

    out_dir = args.out
    langs = [args.lang] if args.lang else ["en", "es", "fr", "ru"]

    success = 0
    for lang in langs:
        logger.info(f"{'='*40}")
        logger.info(f"处理语言: {lang}")
        if process_language(lang, out_dir):
            success += 1
        else:
            logger.warning(f"语言 {lang} 处理失败，跳过")

    logger.info(f"{'='*40}")
    logger.info(f"完成: {success}/{len(langs)} 个语言")
    if success < len(langs):
        sys.exit(1)


if __name__ == "__main__":
    main()
