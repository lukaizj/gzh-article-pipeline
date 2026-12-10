#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
learn_theme.py - 从任意公众号文章 URL 或本地 HTML 中提取排版样式皮肤，生成 references/themes/<name>.json

用法示例：
  python3 scripts/learn_theme.py --url "https://mp.weixin.qq.com/s/..." --name fenxiangmi
  python3 scripts/learn_theme.py --html "/path/to/article.html" --name luoluo
"""

import argparse
import json
import os
import re
import sys
import urllib.request
from collections import Counter
from html.parser import HTMLParser
from typing import Dict, List, Optional


DEFAULTS = {
    "text_color": "rgba(0,0,0,0.9)",
    "text_light": "#65675e",
    "accent_color": "#00997F",
    "heading_color": "rgba(0,0,0,0.92)",
    "heading_size": "20px",
    "font_size": "15px",
    "line_height": "1.6",
    "letter_spacing": "0.8px",
    "text_align": "left",
    "quote_border": "#2e6cc4",
    "quote_bg": "#f7f8f4",
}


def rgb_to_hex(val: str) -> str:
    val = val.strip()
    if val.startswith("#"):
        if len(val) == 4:
            return "#" + "".join(c * 2 for c in val[1:]).lower()
        return val.lower()
    m = re.match(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", val, re.I)
    if m:
        r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return f"#{r:02x}{g:02x}{b:02x}"
    return val


def is_neutral_gray(color_str: str, threshold: int = 24) -> bool:
    hx = rgb_to_hex(color_str)
    if not hx.startswith("#") or len(hx) != 7:
        return True
    try:
        r, g, b = int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)
    except ValueError:
        return True
    return (max(r, g, b) - min(r, g, b)) <= threshold


def parse_inline_style(style_str: str) -> Dict[str, str]:
    out = {}
    for part in style_str.split(";"):
        if ":" not in part:
            continue
        k, v = part.split(":", 1)
        k = k.strip().lower()
        v = v.strip()
        if k and v:
            out[k] = v
    return out


class JsContentExtractor(HTMLParser):
    """Extract title and inline styles from #js_content (or whole fragment)."""

    def __init__(self, has_js_content: bool):
        super().__init__()
        self.has_js_content = has_js_content
        self.in_target = not has_js_content
        self.target_depth = 0
        self.in_h1 = False
        self.title_buf: List[str] = []
        self.styles_by_tag: Dict[str, List[Dict[str, str]]] = {
            "p": [],
            "span": [],
            "strong": [],
            "section": [],
            "h1": [],
            "h2": [],
            "h3": [],
            "blockquote": [],
        }

    def handle_starttag(self, tag: str, attrs):
        attr_map = dict(attrs)
        if tag == "h1" and attr_map.get("id") == "activity-name":
            self.in_h1 = True
        if self.has_js_content and not self.in_target:
            if attr_map.get("id") == "js_content":
                self.in_target = True
                self.target_depth = 1
                return
        elif self.in_target:
            self.target_depth += 1

        if self.in_target and tag in self.styles_by_tag:
            raw_style = attr_map.get("style", "")
            if raw_style:
                parsed = parse_inline_style(raw_style)
                if parsed:
                    self.styles_by_tag[tag].append(parsed)

    def handle_endtag(self, tag: str):
        if tag == "h1" and self.in_h1:
            self.in_h1 = False
        if self.has_js_content and self.in_target:
            self.target_depth -= 1
            if self.target_depth <= 0:
                self.in_target = False

    def handle_data(self, data: str):
        if self.in_h1:
            self.title_buf.append(data)


def fetch_html(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "zh-CN,zh;q=0.9",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def most_common(style_list: List[Dict[str, str]], prop: str) -> Optional[str]:
    vals = [d[prop] for d in style_list if d.get(prop)]
    return Counter(vals).most_common(1)[0][0] if vals else None


def parse_px(val: Optional[str]) -> Optional[float]:
    if not val:
        return None
    m = re.match(r"([\d.]+)\s*px", val.strip(), re.I)
    return float(m.group(1)) if m else None


def analyze_html(raw_html: str) -> Dict[str, str]:
    has_js = 'id="js_content"' in raw_html or "id='js_content'" in raw_html
    parser = JsContentExtractor(has_js_content=has_js)
    parser.feed(raw_html)
    grouped = parser.styles_by_tag
    theme = dict(DEFAULTS)

    p_styles = grouped.get("p", [])
    if p_styles:
        for src_key, dst_key in [
            ("color", "text_color"),
            ("font-size", "font_size"),
            ("line-height", "line_height"),
            ("letter-spacing", "letter_spacing"),
            ("text-align", "text_align"),
        ]:
            v = most_common(p_styles, src_key)
            if v:
                theme[dst_key] = rgb_to_hex(v) if src_key == "color" else v

    # Extract dominant heading style from h2/h3 or large bold <p>/<span> (>= 18px)
    heading_candidates = grouped.get("h2", []) + grouped.get("h3", [])
    for d in p_styles + grouped.get("span", []):
        fs = parse_px(d.get("font-size"))
        fw = d.get("font-weight", "")
        if fs and fs >= 18 and (fw in ("700", "800", "bold") or fs >= 20):
            heading_candidates.append(d)
    if heading_candidates:
        hc = most_common(heading_candidates, "color")
        hs = most_common(heading_candidates, "font-size")
        if hc:
            theme["heading_color"] = rgb_to_hex(hc)
        if hs:
            theme["heading_size"] = hs

    # Extract accent color from non-neutral bold/span/section foregrounds
    accent_counter: Counter = Counter()
    for tag in ("strong", "span", "section", "h2", "h3"):
        for d in grouped.get(tag, []):
            c = d.get("color")
            if not c:
                continue
            hx = rgb_to_hex(c)
            if is_neutral_gray(hx) or hx == theme["text_color"]:
                continue
            accent_counter[hx] += 1
    if accent_counter:
        theme["accent_color"] = accent_counter.most_common(1)[0][0]
        theme["quote_border"] = theme["accent_color"]

    # Quote / callout background & border-left
    for d in grouped.get("blockquote", []) + grouped.get("section", []):
        bl = d.get("border-left", "")
        bg = d.get("background") or d.get("background-color")
        if bl and "solid" in bl:
            c_m = re.search(r"(#[0-9a-fA-F]{3,6}|rgba?\([^)]+\))", bl)
            if c_m:
                theme["quote_border"] = rgb_to_hex(c_m.group(1))
            if bg and not bg.lower().startswith("#fff") and "transparent" not in bg.lower():
                theme["quote_bg"] = rgb_to_hex(bg)
            break

    title = "".join(parser.title_buf).strip()
    if title:
        theme["source_title"] = title
    return theme


def main():
    parser = argparse.ArgumentParser(description="从公众号文章 URL 或本地 HTML 学习排版主题皮肤")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--url", help="公众号文章链接 (https://mp.weixin.qq.com/s/...)")
    src.add_argument("--html", help="本地公众号文章 HTML 文件路径")
    parser.add_argument("--name", required=True, help="保存的主题英文名（如 fenxiangmi、luoluo）")
    args = parser.parse_args()

    if args.url:
        raw_html = fetch_html(args.url)
        if "js_content" not in raw_html and ("环境异常" in raw_html or "verify" in raw_html.lower()):
            print("⚠️ 微信返回访问验证页面，请用浏览器打开该文章并另存为本地 HTML 后，改用 --html 传入。", file=sys.stderr)
            sys.exit(2)
    else:
        with open(args.html, "r", encoding="utf-8") as f:
            raw_html = f.read()

    theme = analyze_html(raw_html)
    if args.url:
        theme["source_url"] = args.url

    themes_dir = os.path.abspath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "themes")
    )
    os.makedirs(themes_dir, exist_ok=True)
    out_path = os.path.join(themes_dir, f"{args.name}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(theme, f, ensure_ascii=False, indent=2)

    print(f"✓ 主题提取完成并已保存至: {out_path}")
    print(json.dumps(theme, ensure_ascii=False, indent=2))
    print(f'\n调用方式: from olive_journal_template import load_theme; load_theme("{args.name}")')


if __name__ == "__main__":
    main()
