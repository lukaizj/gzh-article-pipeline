# -*- coding: utf-8 -*-
"""
腾讯朱雀 AI 检测自动桥接器 (Zhuque AI Detector Chrome Bridge)
通过 macOS AppleScript 复用本机 Chrome 中已登录的 https://matrix.tencent.com/ai-detect/ 会话，
自动提取正文纯散文段落、注入检测框并回读分段标色与通过结论，作为发文前的人味门禁。
"""

import os
import re
import sys
import json
import time
import html as html_lib
import base64
import argparse
import subprocess
from html.parser import HTMLParser


ZHUQUE_URL = "https://matrix.tencent.com/ai-detect/"


class ProseExtractor(HTMLParser):
    """从微信公众号排版 HTML 中提取自然正文段落（自动跳过表格、图注、传送门与关注名片）。"""

    def __init__(self):
        super().__init__()
        self._stack = []
        self._in_p = False
        self._buf = []
        self.paragraphs = []

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        style = attr_map.get("style") or ""
        self._stack.append((tag, style))
        if tag == "p":
            self._in_p = True
            self._buf = []

    def handle_endtag(self, tag):
        if tag == "p" and self._in_p:
            text = "".join(self._buf)
            text = html_lib.unescape(re.sub(r"\s+", " ", text)).strip()
            # 跳过卡片内部、表格内部、图片说明及纯数字序号小标签
            skip = any(
                (t in ("table", "figure", "figcaption"))
                or ("background:#fdfdf8" in s)
                or ("background:#f7f8f4" in s)
                or ("border-collapse:collapse" in s)
                or ("border-left:4px solid #23251d" in s)
                or ("font-size:12px" in s)
                or ("font-size:11px" in s)
                or ("font-size:8px" in s)
                for t, s in self._stack
            )
            if text and not skip and not text.startswith("—") and len(text) >= 8:
                # 剔除纯章节序号如 "01" / "PART"
                if not re.fullmatch(r"(PART|\d{1,2})", text, re.I):
                    self.paragraphs.append(text)
            self._in_p = False
            self._buf = []
        if self._stack:
            self._stack.pop()

    def handle_data(self, data):
        if self._in_p:
            self._buf.append(data)


def extract_prose_from_file(input_path):
    with open(input_path, "r", encoding="utf-8") as f:
        raw = f.read()

    ext = os.path.splitext(input_path)[1].lower()
    if ext in (".html", ".htm") or "<section" in raw or "<p" in raw:
        parser = ProseExtractor()
        parser.feed(raw)
        if parser.paragraphs:
            return "\n\n".join(parser.paragraphs)
        # fallback strip
        txt = re.sub(r"<[^>]+>", "\n", raw)
        lines = [html_lib.unescape(l).strip() for l in txt.splitlines() if len(l.strip()) >= 8]
        return "\n\n".join(lines)

    if ext == ".md":
        # 去除 YAML frontmatter、图片、表格与代码块
        body = re.sub(r"^---.*?---\s*", "", raw, flags=re.DOTALL)
        body = re.sub(r"```.*?```", "", body, flags=re.DOTALL)
        body = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", body)
        lines = []
        for block in re.split(r"\n\s*\n", body):
            b = block.strip()
            if not b or b.startswith("#") or b.startswith(">") or b.startswith("|") or b.startswith("—"):
                continue
            if any(x in b for x in ("🚀", "GitHub 官方", "https://github.com/", "Stars ·", "欢迎关注「")):
                continue
            b = re.sub(r"[*_`]", "", b).strip()
            if b:
                lines.append(b)
        return "\n\n".join(lines)

    return raw.strip()


def find_zhuque_tab():
    script = """
    tell application "Google Chrome"
        repeat with w in windows
            set t_idx to 1
            repeat with t in tabs of w
                if URL of t contains "matrix.tencent.com/ai-detect" then
                    return (id of w as string) & "," & (t_idx as string)
                end if
                set t_idx to t_idx + 1
            end repeat
        end repeat
        return "NOT_FOUND"
    end tell
    """
    res = subprocess.check_output(["osascript", "-e", script]).decode("utf-8").strip()
    if res != "NOT_FOUND":
        w, t = res.split(",")
        return int(w), int(t)

    open_script = f"""
    tell application "Google Chrome"
        if (count of windows) is 0 then
            make new window
        end if
        tell front window
            make new tab with properties {{URL:"{ZHUQUE_URL}"}}
            return (id as string) & "," & (count of tabs as string)
        end tell
    end tell
    """
    res = subprocess.check_output(["osascript", "-e", open_script]).decode("utf-8").strip()
    time.sleep(3.5)
    w, t = res.split(",")
    return int(w), int(t)


def execute_js(win_id, tab_idx, js_code):
    b64 = base64.b64encode(js_code.encode("utf-8")).decode("ascii")
    runner = f"""
    tell application "Google Chrome"
        try
            set targetWin to (first window whose id is {win_id})
            set jsStr to "eval(new TextDecoder().decode(Uint8Array.from(atob('{b64}'), c => c.charCodeAt(0))))"
            set res to execute tab {tab_idx} of targetWin javascript jsStr
            return "SUCCESS:::" & (res as string)
        on error errMsg
            return "ERROR:::" & errMsg
        end try
    end tell
    """
    out = subprocess.check_output(["osascript", "-e", runner]).decode("utf-8").strip()
    if out.startswith("SUCCESS:::"):
        return True, out[len("SUCCESS:::"):].strip()
    return False, out[len("ERROR:::"):].strip()


def check_text_via_zhuque(text, min_human=50.0, max_ai=10.0, timeout=90):
    if not text or len(text.strip()) < 100:
        raise ValueError(f"待检测文本过短（{len(text.strip())} 字），至少需要 100 字以上正文。")

    win_id, tab_idx = find_zhuque_tab()

    # 1. 先检查页面状态、登录态、验证码与今日剩余次数
    precheck_js = """
    (() => {
        const txtBtn = Array.from(document.querySelectorAll('button.ai-button')).find(b => b.innerText.includes('文本'));
        if (txtBtn && !txtBtn.className.includes('btn-active')) txtBtn.click();
        const body = document.body ? document.body.innerText : '';
        const hasCaptcha = /安全验证|滑块|验证码|captcha/i.test(body) && !!document.querySelector('[class*="captcha"], iframe[src*="captcha"]');
        const loginBtn = Array.from(document.querySelectorAll('button, span, div')).find(e => e.innerText && e.innerText.trim() === '登录');
        const subBtn = document.querySelector('.submit-btn');
        const subTxt = subBtn ? subBtn.innerText.trim() : '';
        const m = subTxt.match(/今日剩余\\s*(\\d+)\\s*次/);
        const quota = m ? parseInt(m[1], 10) : null;
        return JSON.stringify({
            hasCaptcha,
            needLogin: !!loginBtn && !subTxt.includes('今日剩余'),
            submitText: subTxt,
            quota,
            hasClearBtn: !!document.querySelector('.clear-btn'),
            hasTextarea: !!document.querySelector('textarea.el-textarea__inner')
        });
    })()
    """
    ok, raw = execute_js(win_id, tab_idx, precheck_js)
    if not ok:
        raise RuntimeError(f"无法读取朱雀页面状态: {raw}")
    state = json.loads(raw)

    if state.get("hasCaptcha"):
        raise RuntimeError("朱雀页面触发了人机/滑块验证，请在 Chrome 中手动完成验证后再重试。")
    if state.get("needLogin"):
        raise RuntimeError("朱雀检测助手尚未登录，请在 Chrome 中扫码登录 https://matrix.tencent.com/ai-detect/ 后再重试。")
    quota_before = state.get("quota")
    if quota_before is not None and quota_before <= 0:
        raise RuntimeError("朱雀今日检测额度已用完（剩余 0 次），请明日或切换已登录账号后再试。")

    # 2. 点击清空恢复 textarea（上次若展示过结果卡片，需先清空回切换状态）
    if state.get("hasClearBtn"):
        execute_js(win_id, tab_idx, "document.querySelector('.clear-btn')?.click(); 'CLEARED';")
        time.sleep(0.5)

    # 3. 注入纯文本到 Vue ElementUI textarea
    b64_text = base64.b64encode(text.encode("utf-8")).decode("ascii")
    inject_js = f"""
    (() => {{
        const ta = document.querySelector('textarea.el-textarea__inner');
        if (!ta) return 'NO_TEXTAREA';
        const val = new TextDecoder().decode(Uint8Array.from(atob('{b64_text}'), c => c.charCodeAt(0)));
        const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
        setter.call(ta, val);
        ta.dispatchEvent(new Event('input', {{ bubbles: true }}));
        ta.dispatchEvent(new Event('change', {{ bubbles: true }}));
        return 'SET:' + ta.value.length;
    }})()
    """
    ok, res = execute_js(win_id, tab_idx, inject_js)
    if not ok or not res.startswith("SET:"):
        raise RuntimeError(f"注入文本到朱雀输入框失败: {res}")

    time.sleep(0.3)

    # 4. 点击立即检测并轮询等待 .txt-segment-box 与剩余次数变化
    submit_js = """
    (() => {
        const btn = document.querySelector('.submit-btn');
        if (!btn) return 'NO_SUBMIT';
        if (btn.disabled || btn.className.includes('is-disabled')) return 'DISABLED';
        btn.click();
        return 'SUBMITTED';
    })()
    """
    ok, res = execute_js(win_id, tab_idx, submit_js)
    if not ok or res != "SUBMITTED":
        raise RuntimeError(f"触发朱雀检测按钮失败: {res}")

    start = time.time()
    result = None
    while time.time() - start < timeout:
        time.sleep(1.5)
        poll_js = f"""
        (() => {{
            const subBtn = document.querySelector('.submit-btn');
            const subTxt = subBtn ? subBtn.innerText.trim() : '';
            const m = subTxt.match(/今日剩余\\s*(\\d+)\\s*次/);
            const quotaNow = m ? parseInt(m[1], 10) : null;
            const segBox = document.querySelector('.txt-segment-box');
            const alertEl = document.querySelector('.rst .el-alert');
            const descEl = document.querySelector('.rst .el-alert__description');
            const body = document.body ? document.body.innerText : '';
            const hasCaptcha = /安全验证|滑块|验证码|captcha/i.test(body) && !!document.querySelector('[class*="captcha"], iframe[src*="captcha"]');
            if (hasCaptcha) return JSON.stringify({{ status: 'CAPTCHA' }});

            const spans = segBox ? Array.from(segBox.querySelectorAll('span')) : [];
            const loading = subBtn && (subBtn.className.includes('is-loading') || !!subBtn.querySelector('.el-icon-loading'));
            const doneByQuota = ({json.dumps(quota_before)} !== null && quotaNow !== null && quotaNow < {json.dumps(quota_before)});
            const doneByDom = spans.length > 0 && !loading;
            if (!doneByQuota && !doneByDom) {{
                return JSON.stringify({{ status: 'WAIT', quotaNow, loading }});
            }}
            if (spans.length === 0) {{
                return JSON.stringify({{ status: 'WAIT_DOM', quotaNow }});
            }}

            let humanLen = 0, suspectLen = 0, aiLen = 0, totalLen = 0;
            const flagged = [];
            for (const sp of spans) {{
                const cls = sp.className || '';
                const txt = (sp.innerText || '').trim();
                const ln = txt.length;
                if (!ln) continue;
                totalLen += ln;
                if (cls.includes('success')) {{
                    humanLen += ln;
                }} else if (cls.includes('warning')) {{
                    suspectLen += ln;
                    flagged.push({{ type: 'suspect', text: txt.slice(0, 120) }});
                }} else {{
                    aiLen += ln;
                    flagged.push({{ type: 'ai', text: txt.slice(0, 120) }});
                }}
            }}
            return JSON.stringify({{
                status: 'DONE',
                verdictText: descEl ? descEl.innerText.replace(/下载报告/g, '').replace(/\\s+/g, ' ').trim() : '',
                alertClass: alertEl ? alertEl.className : '',
                quotaNow,
                humanPct: totalLen ? +(humanLen * 100 / totalLen).toFixed(2) : 0,
                suspectPct: totalLen ? +(suspectLen * 100 / totalLen).toFixed(2) : 0,
                aiPct: totalLen ? +(aiLen * 100 / totalLen).toFixed(2) : 0,
                flagged
            }});
        }})()
        """
        ok, raw_poll = execute_js(win_id, tab_idx, poll_js)
        if not ok:
            continue
        parsed = json.loads(raw_poll)
        if parsed.get("status") == "CAPTCHA":
            raise RuntimeError("朱雀检测过程中弹出人机验证，请在 Chrome 中手动完成后重试。")
        if parsed.get("status") == "DONE":
            result = parsed
            break

    if not result:
        raise TimeoutError(f"等待朱雀检测结果超时 ({timeout}s)。")

    is_green_alert = "el-alert--success" in result.get("alertClass", "")
    passed = (result["humanPct"] >= min_human and result["aiPct"] <= max_ai) or (is_green_alert and result["aiPct"] <= max_ai and result["humanPct"] >= min_human)
    result["passed"] = passed
    result["min_human_threshold"] = min_human
    result["max_ai_threshold"] = max_ai
    result["char_count"] = len(text)
    return result


def main():
    parser = argparse.ArgumentParser(description="腾讯朱雀 AI 检测自动化门禁脚本（复用本机 Chrome 会话）")
    parser.add_argument("--input", help="待检测的文章路径（支持 .html / .md / .txt，自动剥离表格图注与卡片）")
    parser.add_argument("--text", help="直接传入待检测纯文本")
    parser.add_argument("--min-human", type=float, default=50.0, help="人工特征最低通过百分比（默认 50.0，避免为追高分牺牲文章可读性）")
    parser.add_argument("--max-ai", type=float, default=10.0, help="红色 AI 特征允许上限百分比（默认 10.0）")
    parser.add_argument("--timeout", type=int, default=90, help="等待结果超时秒数（默认 90）")
    parser.add_argument("--json", help="可选，将完整 JSON 检测报告写入文件")
    parser.add_argument("--no-gate", action="store_true", help="仅打印报告，不因未达标返回非零退出码")
    args = parser.parse_args()

    if args.text:
        prose = args.text.strip()
    elif args.input:
        prose = extract_prose_from_file(args.input)
    else:
        parser.error("必须提供 --input 或 --text 参数")

    print(f"🔍 [Zhuque Bridge] 准备提交正文检测（共 {len(prose)} 字符）...")
    report = check_text_via_zhuque(prose, min_human=args.min_human, max_ai=args.max_ai, timeout=args.timeout)

    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

    icon = "✅" if report["passed"] else "❌"
    print("=" * 60)
    print(f"{icon} 朱雀检测结论: {report['verdictText']} ({'PASS' if report['passed'] else 'FAIL'})")
    print(f"   人工特征: {report['humanPct']}% | 疑似AI: {report['suspectPct']}% | AI特征: {report['aiPct']}%")
    print(f"   门禁门槛: 人工 >= {args.min_human}% 且 AI特征 <= {args.max_ai}% | 今日剩余次数: {report['quotaNow']}")
    if report["flagged"]:
        print("   ⚠️ 标黄/标红待降AI段落预览:")
        for idx, item in enumerate(report["flagged"][:5], 1):
            print(f"      {idx}. [{item['type'].upper()}] {item['text']}")
    print("=" * 60)

    if not report["passed"] and not args.no_gate:
        sys.exit(2)


if __name__ == "__main__":
    main()
