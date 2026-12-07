# -*- coding: utf-8 -*-
"""
Cross-platform Chrome automation bridge for gzh-article-pipeline.

Centralises every browser-touching operation so the caller scripts stay
platform-agnostic:

  * macOS  -> native AppleScript (osascript), controlling the user's already
              logged-in Chrome. This preserves the original behaviour exactly.
  * Windows -> Playwright CDP. Attach to a Chrome started with
              --remote-debugging-port=9222, or fall back to a dedicated
              persistent profile under ~/.workbuddy/chrome-gzh-profile.

Environment overrides (Windows only):
  GZH_CDP_PORT       CDP port, default 9222
  GZH_CHROME_EXE     explicit path to chrome.exe
  GZH_CHROME_PROFILE persistent profile dir for the fallback mode
"""

import atexit
import base64
import json
import os
import socket
import subprocess
import sys
import time

IS_MAC = sys.platform == "darwin"
IS_WIN = sys.platform == "win32"

# --------------------------------------------------------------------------
# macOS implementation (osascript) -- behaviour identical to the original
# --------------------------------------------------------------------------

def _osascript(script, capture=True):
    if capture:
        res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
        return res.stdout.strip()
    subprocess.run(["osascript", "-e", script], check=True, capture_output=True)
    return ""


def _b64_js(js_code):
    return base64.b64encode(js_code.encode("utf-8")).decode("ascii")


def _mac_eval_expr(js_code):
    """UTF-8 safe JS payload for AppleScript's `execute ... javascript`."""
    return (
        "eval(new TextDecoder().decode(Uint8Array.from(atob('%s'), c => c.charCodeAt(0))))"
        % _b64_js(js_code)
    )


def _mac_tab_loop(js_code, url_keyword, sentinel="TAB_GONE"):
    expr = _mac_eval_expr(js_code)
    return _osascript(
        '''
    tell application "Google Chrome"
        repeat with aWindow in every window
            repeat with aTab in every tab of aWindow
                if (URL of aTab) contains "%s" then
                    return execute aTab javascript "%s"
                end if
            end repeat
        end repeat
        return "%s"
    end tell
    '''
        % (url_keyword, expr, sentinel)
    )


def _mac_open_tab(url):
    _osascript(
        '''
    tell application "Google Chrome"
        if (count of windows) is 0 then make new window
        tell front window
            make new tab with properties {URL:"%s"}
        end tell
    end tell
    '''
        % url,
        capture=False,
    )


def _mac_close_tab(url_keyword):
    _osascript(
        '''
    tell application "Google Chrome"
        repeat with aWindow in every window
            repeat with aTab in every tab of aWindow
                if (URL of aTab) contains "%s" then
                    close aTab
                    exit repeat
                end if
            end repeat
        end repeat
    end tell
    '''
        % url_keyword,
        capture=False,
    )


# --------------------------------------------------------------------------
# Windows implementation (Playwright CDP)
# --------------------------------------------------------------------------

CDP_PORT = int(os.environ.get("GZH_CDP_PORT", "9222"))
CDP_URL = "http://127.0.0.1:%d" % CDP_PORT
CHROME_EXE = os.environ.get("GZH_CHROME_EXE", "")
PROFILE_DIR = os.environ.get(
    "GZH_CHROME_PROFILE",
    os.path.join(os.path.expanduser("~"), ".workbuddy", "chrome-gzh-profile"),
)

_PW = None
_BROWSER = None
_CONTEXT = None
_MODE = None  # "cdp" or "persistent"


def _find_chrome_exe():
    if CHROME_EXE and os.path.isfile(CHROME_EXE):
        return CHROME_EXE
    candidates = [
        os.path.join(os.environ.get("PROGRAMFILES", ""), "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join(os.environ.get("PROGRAMFILES(X86)", ""), "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"),
    ]
    for p in candidates:
        if p and os.path.isfile(p):
            return p
    return None


def _port_open(port):
    s = socket.socket()
    s.settimeout(0.4)
    try:
        s.connect(("127.0.0.1", port))
        return True
    except Exception:
        return False
    finally:
        s.close()


def _ensure():
    global _PW, _BROWSER, _CONTEXT, _MODE
    if _CONTEXT is not None:
        return _MODE
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise RuntimeError(
            "Windows 平台需要 Playwright：请先执行 pip install playwright。"
        )

    if _port_open(CDP_PORT):
        _PW = sync_playwright().start()
        _BROWSER = _PW.chromium.connect_over_cdp(CDP_URL, timeout=15000)
        _CONTEXT = _BROWSER.contexts[0] if _BROWSER.contexts else _BROWSER.new_context()
        _MODE = "cdp"
        return _MODE

    exe = _find_chrome_exe()
    if not exe:
        raise RuntimeError(
            "未找到 Chrome。请安装 Google Chrome，或设置环境变量 GZH_CHROME_EXE。"
        )
    os.makedirs(PROFILE_DIR, exist_ok=True)
    sys.stderr.write(
        "[chrome_bridge] CDP 端口 %d 未开启，使用独立 Chrome 会话（首次需登录公众号/Gemini）。\n"
        "如需复用当前登录态，请以调试模式启动 Chrome：\n"
        '  chrome.exe --remote-debugging-port=%d --user-data-dir="<专用配置目录>"\n' % (CDP_PORT, CDP_PORT)
    )
    _PW = sync_playwright().start()
    _CONTEXT = _PW.chromium.launch_persistent_context(
        PROFILE_DIR,
        executable_path=exe,
        headless=False,
        args=["--disable-blink-features=AutomationControlled", "--no-first-run"],
        timeout=30000,
    )
    _MODE = "persistent"
    return _MODE


def _pages():
    _ensure()
    try:
        return list(_CONTEXT.pages)
    except Exception:
        return []


def _find_page(url_keyword):
    for p in _pages():
        try:
            if url_keyword in p.url:
                return p
        except Exception:
            continue
    return None


def _js_call(page, js_code):
    result = page.evaluate(js_code)
    if result is None:
        return None
    if isinstance(result, str):
        return result
    return json.dumps(result, ensure_ascii=False)


def _win_run_chrome_js(js_code, sentinel):
    page = _find_page("mp.weixin.qq.com")
    if page is None:
        sys.stderr.write(
            "[chrome_bridge] 未发现已登录的公众号后台标签页。请在 Chrome 中打开 "
            "https://mp.weixin.qq.com/ 并登录。\n"
        )
        return sentinel
    try:
        return _js_call(page, js_code) or sentinel
    except Exception as e:
        sys.stderr.write("[chrome_bridge] JS 执行失败: %s\n" % e)
        return "ERR:" + str(e)


def _win_open_tab(url):
    _ensure()
    page = _CONTEXT.new_page()
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
    except Exception as e:
        sys.stderr.write("[chrome_bridge] 打开标签页超时（可忽略）: %s\n" % e)
    return page


def _win_execute_on_tab(url_keyword, js_code):
    page = _find_page(url_keyword)
    if page is None:
        return "TAB_GONE"
    try:
        return _js_call(page, js_code) or ""
    except Exception as e:
        return "ERR:" + str(e)


def _win_close_tab(url_keyword):
    page = _find_page(url_keyword)
    if page:
        try:
            page.close()
        except Exception:
            pass


# --------------------------------------------------------------------------
# Unified API -- the functions the caller scripts import
# --------------------------------------------------------------------------

def run_chrome_js(js_code):
    """Execute JS on a logged-in mp.weixin.qq.com tab. Returns str or None."""
    if IS_MAC:
        out = _osascript(
            '''
        tell application "Google Chrome"
            repeat with aWindow in every window
                repeat with aTab in every tab of aWindow
                    if (URL of aTab) contains "mp.weixin.qq.com" then
                        return execute aTab javascript "%s"
                    end if
                end repeat
            end repeat
            return "NO_TAB"
        end tell
        '''
            % _mac_eval_expr(js_code)
        )
        if not out or out in ("NO_TAB", "missing value"):
            return None
        return out
    return _win_run_chrome_js(js_code, "NO_TAB")


def run_mp_tab_js(js_code):
    """Same as run_chrome_js but returns the 'NO_MP_TAB' sentinel."""
    if IS_MAC:
        out = _osascript(
            '''
        tell application "Google Chrome"
            repeat with aWindow in every window
                repeat with aTab in every tab of aWindow
                    if (URL of aTab) contains "mp.weixin.qq.com" then
                        return execute aTab javascript "%s"
                    end if
                end repeat
            end repeat
            return "NO_MP_TAB"
        end tell
        '''
            % _mac_eval_expr(js_code)
        )
        return out or ""
    return _win_run_chrome_js(js_code, "NO_MP_TAB")


def open_tab(url):
    if IS_MAC:
        _mac_open_tab(url)
        return None
    return _win_open_tab(url)


def execute_on_tab_by_url(url_keyword, js_code):
    if IS_MAC:
        return _mac_tab_loop(js_code, url_keyword)
    return _win_execute_on_tab(url_keyword, js_code)


def close_tab_by_url(url_keyword):
    if IS_MAC:
        _mac_close_tab(url_keyword)
    else:
        _win_close_tab(url_keyword)


def reload_mp_tab_if_home():
    run_mp_tab_js("if (location.href.includes('home/index')) location.reload(); 'OK'")


def find_gemini_tab():
    """
    Locate (or open) the Gemini tab.
    Returns (handle, tab_index). The handle is an int window id on macOS and a
    Playwright page object on Windows; callers just pass it back to execute_js.
    """
    if IS_MAC:
        script = '''
        tell application "Google Chrome"
            repeat with w in windows
                set t_idx to 1
                repeat with t in tabs of w
                    if URL of t contains "gemini.google.com" or title of t contains "Gemini" then
                        return (id of w as string) & "," & (t_idx as string)
                    end if
                    set t_idx to t_idx + 1
                end repeat
            end repeat
            return "NOT_FOUND"
        end tell
        '''
        res = _osascript(script)
        if res != "NOT_FOUND":
            w, t = res.split(",")
            return int(w), int(t)
        open_script = '''
        tell application "Google Chrome"
            if (count of windows) is 0 then make new window
            tell front window
                set newTab to make new tab with properties {URL:"https://gemini.google.com/app"}
                return (id as string) & "," & (count of tabs as string)
            end tell
        end tell
        '''
        res = _osascript(open_script)
        time.sleep(3)
        w, t = res.split(",")
        return int(w), int(t)

    page = _find_page("gemini.google.com")
    if page is None:
        page = _win_open_tab("https://gemini.google.com/app")
        time.sleep(3)
    return page, 1


def execute_js(win_id, tab_idx, js_code):
    """Execute JS in the Gemini tab. Returns (ok, result_string)."""
    if IS_MAC:
        runner = '''
        tell application "Google Chrome"
            try
                set targetWin to (first window whose id is %s)
                set res to execute tab %s of targetWin javascript "%s"
                return "SUCCESS:::" & (res as string)
            on error errMsg
                return "ERROR:::" & errMsg
            end try
        end tell
        ''' % (win_id, tab_idx, _mac_eval_expr(js_code))
        out = _osascript(runner)
        if out.startswith("SUCCESS:::"):
            return True, out[len("SUCCESS:::"):].strip()
        return False, out[len("ERROR:::"):].strip() if out.startswith("ERROR:::") else out

    page = win_id if hasattr(win_id, "evaluate") else _find_page("gemini.google.com")
    if page is None:
        return False, "NO_GEMINI_PAGE"
    try:
        res = page.evaluate(js_code)
        if res is None:
            return True, ""
        return True, res if isinstance(res, str) else json.dumps(res, ensure_ascii=False)
    except Exception as e:
        return False, "ERROR:::" + str(e)


def navigate_gemini_tab(win_id, tab_idx, url):
    if IS_MAC:
        _osascript(
            '''
        tell application "Google Chrome"
            set w to (first window whose id is %s)
            set URL of tab %s of w to "%s"
        end tell
        '''
            % (win_id, tab_idx, url),
            capture=False,
        )
        return
    page = win_id if hasattr(win_id, "evaluate") else _find_page("gemini.google.com")
    if page:
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
        except Exception as e:
            sys.stderr.write("[chrome_bridge] Gemini 导航超时（可忽略）: %s\n" % e)


def bridge_info():
    if IS_MAC:
        return {"platform": "macos", "engine": "osascript"}
    return {
        "platform": "windows",
        "engine": "playwright",
        "mode": _ensure(),
        "cdp_port": CDP_PORT,
    }


def close():
    global _PW, _BROWSER, _CONTEXT, _MODE
    if _MODE == "cdp" and _BROWSER is not None:
        try:
            _BROWSER.close()
        except Exception:
            pass
    if _PW is not None:
        try:
            _PW.stop()
        except Exception:
            pass
    _PW = _BROWSER = _CONTEXT = None
    _MODE = None


atexit.register(close)
