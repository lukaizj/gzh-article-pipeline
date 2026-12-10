#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_rewrite_similarity.py - 检查一稿多发改写稿（小红书/抖音）的字面原创度与平台长度规范

用法示例：
  python3 scripts/check_rewrite_similarity.py --source article.html --target xiaohongshu.md --platform xiaohongshu
  python3 scripts/check_rewrite_similarity.py --source article.html --target douyin.md --platform douyin
"""

import argparse
import difflib
import re
import sys


def strip_to_plain(text: str) -> str:
    text = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<script[^>]*>.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", text)
    text = re.sub(r"[#*_>`|\[\]()~]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def count_cjk(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def main():
    parser = argparse.ArgumentParser(description="检查多平台改写稿的字面相似度与规范边界")
    parser.add_argument("--source", required=True, help="原公众号文章路径 (.html 或 .md)")
    parser.add_argument("--target", required=True, help="改写后的平台稿路径 (.md / .txt)")
    parser.add_argument("--platform", choices=["xiaohongshu", "douyin"], required=True)
    parser.add_argument("--max-sim", type=float, default=0.60, help="允许最高字面相似度（默认 0.60）")
    args = parser.parse_args()

    with open(args.source, "r", encoding="utf-8") as f:
        src_plain = strip_to_plain(f.read())
    with open(args.target, "r", encoding="utf-8") as f:
        tgt_raw = f.read()
    tgt_plain = strip_to_plain(tgt_raw)

    # Shingle-free sequence + 4-gram Jaccard blend for short-text robustness
    seq_sim = difflib.SequenceMatcher(None, src_plain, tgt_plain).ratio()
    s4 = {src_plain[i:i + 4] for i in range(max(0, len(src_plain) - 3))}
    t4 = {tgt_plain[i:i + 4] for i in range(max(0, len(tgt_plain) - 3))}
    jaccard_4 = (len(s4 & t4) / len(t4)) if t4 else 0.0
    max_sim = max(seq_sim, jaccard_4)

    cjk_len = count_cjk(tgt_plain)
    total_len = len(tgt_plain)
    issues = []

    if max_sim > args.max_sim:
        issues.append(f"字面相似度偏高 ({max_sim:.2f} > {args.max_sim:.2f})，存在平台判重限流风险，请重构开头与叙事顺序")

    if args.platform == "xiaohongshu":
        tags = re.findall(r"#[^\s#\n]{2,20}", tgt_raw)
        if not (500 <= total_len <= 1150):
            issues.append(f"小红书正文字符数 {total_len} 偏离建议区间 600~1000 字")
        if not (3 <= len(tags) <= 6):
            issues.append(f"小红书结尾话题标签数 {len(tags)} 个，建议 3~6 个 #关键词")
    else:
        has_oral = "口播：" in tgt_raw or "口播:" in tgt_raw
        has_shot = "【画面" in tgt_raw
        if not (has_oral and has_shot):
            issues.append("抖音脚本缺少交替排版标记（「口播：」与「【画面：…】」）")

    print(f"平台: {args.platform} | 汉字: {cjk_len} (总字符 {total_len}) | 4-gram复用率: {jaccard_4:.2f} | 序列相似度: {seq_sim:.2f}")
    if issues:
        for it in issues:
            print(f"[WARN] {it}")
        sys.exit(1)
    print("[PASS] 内容级真改达标，未触发同质化判重门禁！")


if __name__ == "__main__":
    main()
