# -*- coding: utf-8 -*-
"""
First-run onboarding & configuration check helper for gzh-article-pipeline.
Stdlib only: works before installing third-party dependencies.
"""

import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

PLACEHOLDER_APPID = {"", "YOUR_APPID_HERE"}
PLACEHOLDER_SECRET = {"", "YOUR_APPSECRET_HERE"}
PLACEHOLDER_AUTHORS = {"", "你的公众号名称", "你的公众号名", "本公众号", "YOUR_AUTHOR"}


def get_skill_paths():
    script_dir = Path(__file__).resolve().parent
    ref_dir = script_dir.parent / "references"
    cfg_candidates = [
        ref_dir / "config.json",
        script_dir / "config.json",
        Path.cwd() / "config.json",
        Path.cwd() / "references" / "config.json",
    ]
    existing_cfg = next((p for p in cfg_candidates if p.exists()), None)
    return {
        "script_dir": script_dir,
        "ref_dir": ref_dir,
        "target_cfg": existing_cfg or (ref_dir / "config.json"),
        "example_cfg": ref_dir / "config.example.json",
        "existing_cfg": existing_cfg,
    }


def load_json_safe(path: Path) -> dict:
    if not path or not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def is_placeholder(val: str, bad_set: set) -> bool:
    v = (val or "").strip()
    return v in bad_set or v.upper().startswith("YOUR_")


def fetch_public_ip(timeout: int = 3) -> str:
    for url in ("https://api.ipify.org", "https://ifconfig.me/ip", "https://icanhazip.com"):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "curl/8.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                ip = resp.read().decode("utf-8", errors="ignore").strip()
                if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", ip):
                    return ip
        except Exception:
            continue
    return ""


def verify_wechat_token(appid: str, appsecret: str, timeout: int = 8) -> dict:
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={appid}&secret={appsecret}"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        return {"ok": False, "errcode": -1, "errmsg": str(exc), "ip_hint": ""}

    if "access_token" in data:
        return {"ok": True, "errcode": 0, "errmsg": "ok", "ip_hint": ""}

    errcode = data.get("errcode", -1)
    errmsg = data.get("errmsg", "")
    ip_match = re.search(r"invalid ip\s+(\d{1,3}(?:\.\d{1,3}){3})", errmsg)
    return {
        "ok": False,
        "errcode": errcode,
        "errmsg": errmsg,
        "ip_hint": ip_match.group(1) if ip_match else "",
    }


def build_status(verify_token: bool = False, detect_ip: bool = True) -> dict:
    paths = get_skill_paths()
    cfg = load_json_safe(paths["existing_cfg"])

    appid = (cfg.get("appid") or os.environ.get("WECHAT_APPID") or "").strip()
    appsecret = (cfg.get("appsecret") or os.environ.get("WECHAT_APPSECRET") or "").strip()
    author = (cfg.get("default_author") or "").strip()
    mp_profile = cfg.get("mp_profile") if isinstance(cfg.get("mp_profile"), dict) else {}

    missing = []
    if not paths["existing_cfg"]:
        missing.append("config_file")
    if is_placeholder(appid, PLACEHOLDER_APPID):
        missing.append("appid")
    if is_placeholder(appsecret, PLACEHOLDER_SECRET):
        missing.append("appsecret")
    if is_placeholder(author, PLACEHOLDER_AUTHORS):
        missing.append("default_author")

    public_ip = ""
    token_check = None
    if verify_token and "appid" not in missing and "appsecret" not in missing:
        token_check = verify_wechat_token(appid, appsecret)
        if token_check.get("ip_hint"):
            public_ip = token_check["ip_hint"]
            missing.append("ip_whitelist")

    if detect_ip and not public_ip and (missing or verify_token):
        public_ip = fetch_public_ip()

    ok = len(missing) == 0 and (token_check is None or token_check.get("ok", False))
    return {
        "ok": ok,
        "config_exists": bool(paths["existing_cfg"]),
        "config_path": str(paths["target_cfg"]),
        "missing": missing,
        "author": "" if "default_author" in missing else author,
        "has_mp_profile": bool(mp_profile.get("biz_id")),
        "public_ip": public_ip,
        "token_check": token_check,
    }


def write_config(args) -> Path:
    paths = get_skill_paths()
    target = paths["target_cfg"]
    data = load_json_safe(target) or load_json_safe(paths["example_cfg"]) or {
        "appid": "YOUR_APPID_HERE",
        "appsecret": "YOUR_APPSECRET_HERE",
        "default_author": "你的公众号名称",
        "default_theme": "theme-olive-journal",
        "canvas_ratio": "16:9",
        "open_comment": 1,
    }

    if args.appid:
        data["appid"] = args.appid.strip()
    if args.appsecret:
        data["appsecret"] = args.appsecret.strip()
    if args.author:
        data["default_author"] = args.author.strip()

    if any([args.biz_id, args.nickname, args.signature, args.headimg]):
        mp = data.get("mp_profile") if isinstance(data.get("mp_profile"), dict) else {}
        if args.biz_id:
            mp["biz_id"] = args.biz_id.strip()
        if args.nickname:
            mp["nickname"] = args.nickname.strip()
        elif args.author and not mp.get("nickname"):
            mp["nickname"] = args.author.strip()
        if args.headimg:
            mp["headimg"] = args.headimg.strip()
        if args.signature:
            mp["signature"] = args.signature.strip()
        data["mp_profile"] = mp

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target


def print_human_report(st: dict) -> None:
    if st["ok"]:
        print(f"✓ 配置就绪：公众号「{st['author']}」（名片配置: {'已开启' if st['has_mp_profile'] else '未配 biz_id，将跳过'}）")
        if st["token_check"]:
            print("✓ 微信 Access Token 与 IP 白名单联网校验通过！")
        return

    print("⚠️ 检测到首次运行或配置尚未完成：")
    print(f"   目标配置文件: {st['config_path']}")
    labels = {
        "config_file": "尚未创建 references/config.json",
        "default_author": "未填写你的公众号名称（default_author）",
        "appid": "未填写微信公众号 AppID",
        "appsecret": "未填写微信公众号 AppSecret",
        "ip_whitelist": "当前公网 IP 尚未加入公众号 API IP 白名单（40164）",
    }
    for m in st["missing"]:
        print(f"   - 缺少：{labels.get(m, m)}")

    if st["token_check"] and not st["token_check"].get("ok"):
        tc = st["token_check"]
        print(f"   - 微信校验返回：errcode={tc.get('errcode')} {tc.get('errmsg')}")

    print("\n📋 请按以下 3 步快速完成配置：")
    print("   1. 登录微信开发者平台：https://developers.weixin.qq.com/platform")
    print("      进入「我的业务」➔ 选择你的「公众号」➔「开发密钥 / 基础信息」；")
    print("   2. 复制「AppID」与「AppSecret」（若忘记请重置，仅显示一次）；")
    ip_str = st["public_ip"] or "<运行 curl ifconfig.me 查看>"
    print(f"   3. 在同页面的「API IP 白名单」中添加你当前公网 IP：{ip_str}")
    print("   4. 如暂不推草稿箱、仅先写稿/看选题/离线排版，只告知你的公众号名称即可继续；")
    print("      若要直推草稿箱，也可由助手执行：")
    print('      python3 scripts/check_setup.py --write-config --appid "..." --appsecret "..." --author "..." --verify-token')


def main() -> None:
    parser = argparse.ArgumentParser(description="检查或写入 gzh-article-pipeline 微信公众号接入配置")
    parser.add_argument("--write-config", action="store_true", help="创建或更新 references/config.json")
    parser.add_argument("--appid", help="微信公众号 AppID")
    parser.add_argument("--appsecret", help="微信公众号 AppSecret")
    parser.add_argument("--author", help="你的公众号名称（用于署名与关注卡片）")
    parser.add_argument("--biz-id", help="可选：公众号名片 __biz ID")
    parser.add_argument("--nickname", help="可选：名片显示名称")
    parser.add_argument("--headimg", help="可选：名片头像 URL")
    parser.add_argument("--signature", help="可选：名片一句话简介")
    parser.add_argument("--verify-token", action="store_true", help="联网校验 AppID/AppSecret 与 IP 白名单")
    parser.add_argument("--no-ip", action="store_true", help="跳过公网 IP 自动探测")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON")
    args = parser.parse_args()

    if args.write_config:
        target = write_config(args)
        if not args.json:
            print(f"✓ 已写入配置: {target}")

    st = build_status(verify_token=args.verify_token, detect_ip=not args.no_ip)
    if args.json:
        print(json.dumps(st, ensure_ascii=False, indent=2))
    else:
        print_human_report(st)
    sys.exit(0 if st["ok"] else 2)


if __name__ == "__main__":
    main()
