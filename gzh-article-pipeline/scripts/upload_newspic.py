# -*- coding: utf-8 -*-
"""
WeChat Little Green Book / Image Post (小绿书 type=8 / article_type="newspic") Engine
固化防踩坑能力（2026-12-01 实证升级版）：
1. 强制标题 <= 20 字硬门槛（防微信列表直接截断成……），强校验首图必须为真 3:4 竖图（高 > 宽）；
2. 上传永久图片素材并提交 article_type="newspic" 草稿（支持 --update-draft 覆盖）；
3. 默认自动触发 Chrome 后台网页编辑器「保存为草稿」过水（finalize_newspic_via_chrome_web）：
   彻底解决官方 cgi-bin/draft/add 缺失 cdn_3_4_url 导致首页 is_3_4_cover__thumb 切掉顶标题（仅留中心 42%）的暗坑！
4. 推送后自动回拉微信首页/服务端真实生成的 cdn_3_4_url（或兜底 thumb_url）保存至 --verify-out 供 read_file 终检！
"""

import argparse
import base64
import io
import json
import os
import random
import re
import subprocess
import sys
import time
import requests
from PIL import Image, ImageDraw, ImageFilter

script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.insert(0, script_dir)
import upload_to_wechat as uw


def build_safe_newspic_cover(src_path: str, dst_path: str, sim_path: str = "", seed: int = 42) -> str:
    """[已弃用兜底模式] 仅当无 Chrome 会话无法做网页过水保存时，把中心视觉缩进 42% 安全区。"""
    im = Image.open(src_path).convert("RGB")
    sw, sh = im.size
    W, H = 765, 1024

    r_avg, g_avg, b_avg = im.getpixel((min(sw - 1, 8), min(sh - 1, 8)))
    bg_rgb = (min(18, max(4, r_avg // 2)), min(22, max(8, g_avg // 2)), min(28, max(12, b_avg // 2)))
    canvas = Image.new("RGB", (W, H), bg_rgb)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((W // 2 - 220, H // 2 - 140, W // 2 + 220, H // 2 + 240), fill=(18, 62, 74, 85))
    gd.ellipse((W // 2 - 170, H // 2 - 190, W // 2 + 170, H // 2 + 20), fill=(85, 65, 25, 55))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), glow).convert("RGB")

    rng = random.Random(seed)
    pix = canvas.load()
    for _ in range(260):
        sx = rng.randint(4, W - 5)
        sy = rng.randint(4, H - 5)
        b = rng.randint(55, 180)
        pix[sx, sy] = (
            min(255, pix[sx, sy][0] + b),
            min(255, pix[sx, sy][1] + b),
            min(255, pix[sx, sy][2] + int(b * 1.1)),
        )

    tw = 300
    th = int(round(tw * sh / sw))
    if th > 365:
        th = 365
        tw = int(round(th * sw / sh))
    hero = im.resize((tw, th), Image.Resampling.LANCZOS)

    x0 = (W - tw) // 2
    y0 = (H - th) // 2

    mask = Image.new("L", (tw, th), 255)
    md = mask.load()
    fx, fy = max(12, tw // 9), max(12, th // 9)
    for y in range(th):
        for x in range(tw):
            dx = min(x, tw - 1 - x) / float(fx)
            dy = min(y, th - 1 - y) / float(fy)
            d = min(1.0, min(dx, dy))
            t = d * d * (3 - 2 * d)
            md[x, y] = int(255 * t)

    canvas.paste(hero, (x0, y0), mask)
    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    canvas.save(dst_path, quality=95)

    if sim_path:
        y16_0, y16_1 = int(H * 0.2899), int(H * 0.7101)
        s16 = canvas.crop((0, y16_0, W, y16_1))
        cw = int(round(s16.height * (203 / 270)))
        cx0 = (W - cw) // 2
        sim = s16.crop((cx0, 0, cx0 + cw, s16.height))
        sim.save(sim_path, quality=95)
    return dst_path


def _run_mp_tab_js(js_code: str) -> str:
    b64_js = base64.b64encode(js_code.encode("utf-8")).decode("ascii")
    as_script = f'''
    tell application "Google Chrome"
        repeat with aWindow in every window
            repeat with aTab in every tab of aWindow
                if (URL of aTab) contains "mp.weixin.qq.com" then
                    return execute aTab javascript "eval(new TextDecoder().decode(Uint8Array.from(atob('{b64_js}'), c => c.charCodeAt(0))))"
                end if
            end repeat
        end repeat
        return "NO_MP_TAB"
    end tell
    '''
    res = subprocess.run(["osascript", "-e", as_script], capture_output=True, text=True)
    return res.stdout.strip()


def finalize_newspic_via_chrome_web(title: str) -> dict:
    """
    复用 Chrome 已登录公众号会话打开网页版小绿书编辑器触发一次原生「保存为草稿」：
    激活微信后台完整的 cdn_3_4_url，防止首页 is_3_4_cover__thumb 切掉标题！
    返回 {"ok": bool, "app_id": str, "cdn_3_4_url": str, "reason": str}
    """
    probe_js = f"""
    (() => {{
        try {{
            const token = new URL(location.href).searchParams.get("token");
            if (!token) return JSON.stringify({{ok: false, reason: "NO_TOKEN_IN_MP_URL"}});
            const xhr = new XMLHttpRequest();
            xhr.open("GET", "/cgi-bin/home?t=home/index&token=" + token + "&lang=zh_CN", false);
            xhr.send();
            const s = xhr.responseText;
            const jidx = s.indexOf("new_recent_edit:");
            if (jidx === -1) return JSON.stringify({{ok: false, reason: "NO_NEW_RECENT_EDIT"}});
            const sub = s.slice(jidx + 16, jidx + 24000);
            const titleKey = {json.dumps(title, ensure_ascii=False)};
            // 优先匹配标题一致的最新草稿 app_id
            const matches = [...sub.matchAll(/"app_id":(\\d+)[^\\}}]*?"title":"([^"]*)"/g)];
            let appId = null;
            for (const m of matches) {{
                if (m[2] === titleKey) {{ appId = m[1]; break; }}
            }}
            if (!appId && matches.length > 0) appId = matches[0][1];
            return JSON.stringify({{ok: !!appId, token, appId}});
        }} catch (e) {{
            return JSON.stringify({{ok: false, reason: e.message}});
        }}
    }})()
    """
    raw = _run_mp_tab_js(probe_js)
    if not raw or raw == "NO_MP_TAB":
        return {"ok": False, "reason": "Chrome 未检测到已登录的 mp.weixin.qq.com 标签页"}
    info = json.loads(raw)
    if not info.get("ok"):
        return {"ok": False, "reason": info.get("reason", "无法提取 app_id")}

    token = info["token"]
    app_id = info["appId"]
    edit_url = (
        f"https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit"
        f"&action=edit&type=77&isMul=1&appmsgid={app_id}&token={token}&lang=zh_CN"
    )

    as_open = f'''
    tell application "Google Chrome"
        tell front window
            make new tab with properties {{URL:"{edit_url}"}}
        end tell
    end tell
    '''
    subprocess.run(["osascript", "-e", as_open], check=True)

    # 先等待编辑器加载出封面修改入口并触发 3:4 裁剪确认（解决 API 默认生成 16:9 导致手机/首页竖卡被放大裁切）
    cropped_ok = False
    for _ in range(18):
        time.sleep(0.8)
        as_open_crop = f'''
        tell application "Google Chrome"
            repeat with aWindow in every window
                repeat with aTab in every tab of aWindow
                    if (URL of aTab) contains "appmsgid={app_id}" then
                        return execute aTab javascript "(() => {{
                            const mod = document.querySelector('#js_cover_area .js_modifyCover');
                            const saveBtn = Array.from(document.querySelectorAll('button')).find(b => (b.innerText || '').includes('保存为草稿'));
                            if (!mod || !saveBtn) return 'WAIT';
                            mod.click();
                            return 'OPENED';
                        }})()"
                    end if
                end repeat
            end repeat
            return "TAB_GONE"
        end tell
        '''
        o_res = subprocess.run(["osascript", "-e", as_open_crop], capture_output=True, text=True).stdout.strip()
        if o_res == "OPENED":
            for _ in range(10):
                time.sleep(0.5)
                as_ok_crop = f'''
                tell application "Google Chrome"
                    repeat with aWindow in every window
                        repeat with aTab in every tab of aWindow
                            if (URL of aTab) contains "appmsgid={app_id}" then
                                return execute aTab javascript "(() => {{
                                    const dlg = document.querySelector('.cover-edit-dialog');
                                    if (!dlg) return 'WAIT';
                                    const okBtn = Array.from(dlg.querySelectorAll('button')).find(b => (b.innerText || '').trim() === '\\u786e\\u8ba4');
                                    if (!okBtn) return 'WAIT';
                                    okBtn.click();
                                    return 'CONFIRMED';
                                }})()"
                            end if
                        end repeat
                    end repeat
                    return "TAB_GONE"
                end tell
                '''
                k_res = subprocess.run(["osascript", "-e", as_ok_crop], capture_output=True, text=True).stdout.strip()
                if k_res == "CONFIRMED":
                    cropped_ok = True
                    time.sleep(2.2)
                    break
            break
        if o_res == "TAB_GONE":
            break

    # 轮询等待网页编辑器加载出「保存为草稿」按钮后点击
    clicked = False
    for _ in range(16):
        time.sleep(0.8)
        as_click = f'''
        tell application "Google Chrome"
            repeat with aWindow in every window
                repeat with aTab in every tab of aWindow
                    if (URL of aTab) contains "appmsgid={app_id}" then
                        return execute aTab javascript "(() => {{
                            const btn = Array.from(document.querySelectorAll('button')).find(b => (b.innerText || '').trim() === '保存为草稿');
                            if (!btn || btn.disabled) return 'WAIT';
                            btn.click();
                            return 'CLICKED';
                        }})()"
                    end if
                end repeat
            end repeat
            return "TAB_GONE"
        end tell
        '''
        c_res = subprocess.run(["osascript", "-e", as_click], capture_output=True, text=True).stdout.strip()
        if c_res == "CLICKED":
            clicked = True
            break
        if c_res == "TAB_GONE":
            break

    saved_ok = False
    if clicked:
        time.sleep(2.5 if cropped_ok else 0.6)
        for _ in range(10):
            time.sleep(0.6)
            as_chk = f'''
            tell application "Google Chrome"
                repeat with aWindow in every window
                    repeat with aTab in every tab of aWindow
                        if (URL of aTab) contains "appmsgid={app_id}" then
                            return execute aTab javascript "document.body.innerText.includes('已保存') ? 'SAVED' : 'SAVING'"
                        end if
                    end repeat
                end repeat
                return "TAB_GONE"
            end tell
            '''
            s_res = subprocess.run(["osascript", "-e", as_chk], capture_output=True, text=True).stdout.strip()
            if s_res == "SAVED":
                saved_ok = True
                break
        time.sleep(0.5)

    # 关闭临时编辑标签页并刷新首页
    as_close = f'''
    tell application "Google Chrome"
        repeat with aWindow in every window
            repeat with aTab in every tab of aWindow
                if (URL of aTab) contains "appmsgid={app_id}" then
                    close aTab
                    exit repeat
                end if
            end repeat
        end repeat
    end tell
    '''
    subprocess.run(["osascript", "-e", as_close], capture_output=True)
    _run_mp_tab_js("if (location.href.includes('home/index')) location.reload(); 'OK'")

    # 从 home/index 回拉真实生成的 cdn_3_4_url
    fetch_34_js = f"""
    (() => {{
        const xhr = new XMLHttpRequest();
        xhr.open("GET", "/cgi-bin/home?t=home/index&token={token}&lang=zh_CN", false);
        xhr.send();
        const s = xhr.responseText;
        const idx = s.indexOf('"app_id":{app_id}');
        if (idx === -1) return JSON.stringify({{ok: false}});
        const block = s.slice(idx, idx + 15000);
        const m = block.match(/"cdn_3_4_url":"([^"]+)"/);
        const mc = block.match(/"cover":"([^"]+)"/);
        return JSON.stringify({{
            ok: true,
            cdn_3_4_url: m ? m[1].replace(/\\\\\\//g, '/') : "",
            cover: mc ? mc[1].replace(/\\\\\\//g, '/') : ""
        }});
    }})()
    """
    r_34 = _run_mp_tab_js(fetch_34_js)
    parsed = json.loads(r_34) if r_34 and r_34.startswith("{") else {}
    return {
        "ok": saved_ok or clicked,
        "app_id": app_id,
        "cdn_3_4_url": parsed.get("cdn_3_4_url", ""),
        "cover": parsed.get("cover", ""),
    }


def upload_permanent_image(token: str, file_path: str) -> str:
    url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={token}&type=image"
    with open(file_path, "rb") as f:
        resp = requests.post(url, files={"media": (os.path.basename(file_path), f, "image/jpeg")}, timeout=30)
    data = resp.json()
    if "media_id" not in data:
        raise RuntimeError(f"上传图片素材失败 ({file_path}): {data}")
    return data["media_id"]


def main() -> None:
    parser = argparse.ArgumentParser(description="微信公众号小绿书 (type=8 / newspic) 真3:4竖版满铺与网页过水直推工具")
    parser.add_argument("--images", nargs="+", help="按顺序传入贴图图片路径（首张必须为 3:4 竖版满铺封面图）")
    parser.add_argument("--title", default="", help="贴图标题（严格 <= 20 字符，建议 15~19 字）")
    parser.add_argument("--content", default="", help="贴图短文案正文（纯文本）")
    parser.add_argument("--content-file", default="", help="可选，从本地 txt/md 读取正文")
    parser.add_argument("--update-draft", default="", help="可选，覆盖更新已有 newspic 草稿 media_id")
    parser.add_argument("--no-web-finalize", action="store_true", help="跳过 Chrome 网页编辑器自动保存过水（注意：跳过会导致首页不生成 cdn_3_4_url）")
    parser.add_argument("--allow-landscape", action="store_true", help="允许非竖版首图（默认强拦截横屏首图，防列表变矮变方）")
    parser.add_argument("--verify-out", default="", help="可选，下载线上真实 cdn_3_4_url（兜底 thumb_url）保存核验图")
    parser.add_argument("--safe-cover-src", default="", help="[兼容旧参数] 仅生成居中防裁切小图模式")
    parser.add_argument("--safe-cover-dst", default="", help="搭配 --safe-cover-src 指定输出路径")
    parser.add_argument("--sim-out", default="", help="搭配 --safe-cover-src 输出 203x270 模拟卡片预检图路径")
    parser.add_argument("--appid", default=uw.DEFAULT_APPID)
    parser.add_argument("--appsecret", default=uw.DEFAULT_APPSECRET)
    args = parser.parse_args()

    if args.safe_cover_src:
        dst = args.safe_cover_dst or os.path.splitext(args.safe_cover_src)[0] + "_safe.jpg"
        sim = args.sim_out or os.path.splitext(dst)[0] + "_home_sim.jpg"
        build_safe_newspic_cover(args.safe_cover_src, dst, sim_path=sim)
        print(f"✓ 已生成小绿书居中缩框兼容图: {dst}（提示：推荐使用真 3:4 满铺首图 + 默认网页过水保存，体验更佳）")
        if not args.images:
            return

    if not args.images:
        parser.error("必须提供 --images 或使用 --safe-cover-src。")
    if not args.title:
        parser.error("必须提供 --title。")
    if len(args.title) > 20:
        print(f"❌ 触发小绿书物理红线: 标题共 {len(args.title)} 字，超过 20 字上限会被微信截断成『……』！", file=sys.stderr)
        sys.exit(1)

    # 校验首图竖版比例与全图片大小
    with Image.open(args.images[0]) as cov_im:
        cw, ch = cov_im.size
        ratio = cw / float(ch)
        if not args.allow_landscape and (cw >= ch or ratio > 0.85):
            print(
                f"❌ 触发小绿书首图竖版红线: {os.path.basename(args.images[0])} 尺寸为 {cw}x{ch}（宽高比 {ratio:.2f}）。"
                f"小绿书首图必须使用 3:4 真竖图（高 > 宽，如 896x1200 或 1080x1440），否则会在看一看和草稿箱变成方/横卡片！",
                file=sys.stderr,
            )
            sys.exit(1)

    for p in args.images:
        fsize = os.path.getsize(p)
        if fsize > 1024 * 1024:
            print(f"⚠️ {os.path.basename(p)} 体积 {fsize / 1024:.0f}KB 接近或超过 1MB，建议先压缩以防 CDN 失败。", file=sys.stderr)

    content = args.content
    if args.content_file:
        with open(args.content_file, "r", encoding="utf-8") as f:
            content = f.read().strip()

    token = uw.get_access_token(args.appid, args.appsecret)
    image_list = []
    for p in args.images:
        mid = upload_permanent_image(token, p)
        print(f"✓ 上传 {os.path.basename(p)} -> {mid}")
        image_list.append({"image_media_id": mid})

    article_obj = {
        "article_type": "newspic",
        "title": args.title,
        "content": content,
        "need_open_comment": 1,
        "only_fans_can_comment": 0,
        "image_info": {"image_list": image_list},
    }

    draft_id = args.update_draft
    if draft_id:
        upd = requests.post(
            f"https://api.weixin.qq.com/cgi-bin/draft/update?access_token={token}",
            data=json.dumps({"media_id": draft_id, "index": 0, "articles": article_obj}, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json; charset=utf-8"},
            timeout=30,
        )
        upd.encoding = "utf-8"
        ures = upd.json()
        if ures.get("errcode", 0) != 0:
            raise RuntimeError(f"更新小绿书草稿失败: {ures}")
        print(f"✓ 已覆写小绿书草稿: {draft_id}")
        print("⚠️ 注意：若被覆盖草稿原为网页端创建，微信首页 cdn_3_4_url 可能会沿用旧缓存；接下来将自动过水刷新，如仍锁旧图请直接新建草稿后删掉旧条目。")
    else:
        add = requests.post(
            f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}",
            data=json.dumps({"articles": [article_obj]}, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json; charset=utf-8"},
            timeout=30,
        )
        add.encoding = "utf-8"
        ares = add.json()
        if "media_id" not in ares:
            raise RuntimeError(f"新建小绿书草稿失败: {ares}")
        draft_id = ares["media_id"]
        print(f"✓ 已推送小绿书草稿: {draft_id}")

    web_res = {}
    if not args.no_web_finalize:
        print("🔄 正在触发 Chrome 网页编辑器原生「保存为草稿」以激活完整 cdn_3_4_url...")
        web_res = finalize_newspic_via_chrome_web(args.title)
        if web_res.get("ok"):
            print(f"✓ 网页编辑器过水保存完成 (app_id={web_res.get('app_id')})")
        else:
            print(f"⚠️ 网页编辑器过水未完成（{web_res.get('reason')}），首页卡片可能会临时按 16:9 居中显示。", file=sys.stderr)

    get_resp = requests.post(
        f"https://api.weixin.qq.com/cgi-bin/draft/get?access_token={token}",
        json={"media_id": draft_id},
        timeout=15,
    )
    get_resp.encoding = "utf-8"
    item = get_resp.json()["news_item"][0]
    print(f"VERIFIED type={item.get('article_type')} | title={item.get('title')} ({len(item.get('title', ''))}字) | images={len(item.get('image_info', {}).get('image_list', []))}")

    verify_url = web_res.get("cdn_3_4_url") or item.get("thumb_url")
    if args.verify_out and verify_url:
        im = Image.open(io.BytesIO(requests.get(verify_url, timeout=15).content))
        os.makedirs(os.path.dirname(os.path.abspath(args.verify_out)), exist_ok=True)
        im.save(args.verify_out, quality=95)
        kind = "cdn_3_4_url (完整3:4竖卡)" if web_res.get("cdn_3_4_url") else "thumb_url (兜底)"
        print(f"✓ 已抓取线上真实 {kind} 尺寸 {im.size} 并保存至: {args.verify_out}（请用 read_file 核验！）")


if __name__ == "__main__":
    main()
