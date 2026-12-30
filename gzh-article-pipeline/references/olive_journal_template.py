# -*- coding: utf-8 -*-
"""
gzh-article-pipeline 经典「橄榄手记 (theme-olive-journal)」标准版式组件库
完全对标 yt-dlp 爆款文章 (https://mp.weixin.qq.com/s/J6uXtqTk8AhrJWPuYz6GIg)
包含段落、PART标题、暗夜卡片、蓝边引言、深色终端、细线表格与 100% <span leaf=""> 校验封装
"""

import json
import os
import re
from html.parser import HTMLParser


def _load_template_config():
    """读取可选的 references/config.json（未配置时安全降级为空字典）。"""
    here = os.path.dirname(os.path.abspath(__file__))
    for candidate in (
        os.path.join(here, "config.json"),
        os.path.join(os.getcwd(), "config.json"),
        os.path.join(os.getcwd(), "references", "config.json"),
    ):
        if os.path.exists(candidate):
            try:
                with open(candidate, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
    return {}


_TEMPLATE_CFG = _load_template_config()
_ACTIVE_THEME = {}


def load_theme(name_or_path=None):
    """
    加载 references/themes/<name>.json 主题配置，或直接传入主题 JSON 路径/字典。
    传入 None 可重置回默认「橄榄手记 / 原生裸感」样式。
    """
    global _ACTIVE_THEME
    if name_or_path is None:
        _ACTIVE_THEME = {}
        return _ACTIVE_THEME
    if isinstance(name_or_path, dict):
        _ACTIVE_THEME = dict(name_or_path)
        return _ACTIVE_THEME
    if os.path.exists(name_or_path):
        target = name_or_path
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        fname = name_or_path if name_or_path.endswith(".json") else f"{name_or_path}.json"
        target = os.path.join(base_dir, "themes", fname)
    with open(target, "r", encoding="utf-8") as f:
        _ACTIVE_THEME = json.load(f)
    return _ACTIVE_THEME


def reset_theme():
    return load_theme(None)


def get_active_theme():
    return dict(_ACTIVE_THEME)


def _t(key, default):
    return _ACTIVE_THEME.get(key) or default

def leaf(text):
    return f'<span leaf="">{text}</span>'

def p(text, align="justify"):
    return f'''<section style="margin-top:24px;">
  <section style="font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">
    <p style="margin:0;font-size:14px;line-height:1.9;text-align:{align};color:#4d4f46;">
      {text}
    </p>
  </section>
</section>'''

def strong(text):
    return f'<strong style="color:#23251d;"><span leaf="">{text}</span></strong>'

def hl(text):
    """
    行内关键词高亮标签（注意：仅限用于 10 字以内的短词或关键词！严禁包裹跨行长句子，否则 WebKit/微信浏览器会产生边框重叠破损。长句请使用 strong()）
    """
    return f'<span style="background:#eeefe9;padding:1px 5px;border-radius:4px;font-weight:600;color:#23251d;border:1px solid #bfc1b7;"><span leaf="">{text}</span></span>'

def underline(text):
    return f'<span style="border-bottom:2px solid #2e6cc4;font-weight:600;color:#23251d;"><span leaf="">{text}</span></span>'

def code_inline(text):
    return f'<span style="background:#eeefe9;color:#23251d;padding:2px 6px;border-radius:4px;font-family:ui-monospace,Menlo,Monaco,Consolas,monospace;font-size:13px;border:1px solid #b6b7af;"><span leaf="">{text}</span></span>'

def section_title(num, title, sub=None, show_part=False):
    """
    经典双层分段标题：大号计数器 + 1px 细竖线分割 + 纯黑标题（默认去 PART 与英文副标，保留清爽纯中文视觉层级）
    """
    part_html = '<p style="margin:0;font-size:8px;font-weight:700;color:#9ea096;letter-spacing:2px;"><span leaf="">PART</span></p>' if show_part else ''
    sub_html = f'<p style="margin:0;font-size:11px;font-weight:600;color:#65675e;letter-spacing:0.6px;"><span leaf="">{sub}</span></p>' if sub else ''
    title_mb = '1px' if sub else '0'
    line_h = '36px' if (sub or show_part) else '24px'
    return f'''<section style="margin-top:36px;">
  <section style="font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">
    <section style="display:flex;align-items:center;gap:14px;">
      <section style="text-align:center;flex-shrink:0;">
        <p style="margin:0;font-size:24px;font-weight:800;color:#23251d;line-height:1;letter-spacing:-2px;"><span leaf="">{num}</span></p>
        {part_html}
      </section>
      <span style="width:1px;height:{line_h};background:#bfc1b7;flex-shrink:0;display:inline-block;overflow:hidden;vertical-align:middle;font-size:0;line-height:0;"><span leaf="">&nbsp;</span></span>
      <section>
        <p style="margin:0 0 {title_mb};font-size:17px;font-weight:800;color:#23251d;letter-spacing:0.2px;"><span leaf="">{title}</span></p>
        {sub_html}
      </section>
    </section>
  </section>
</section>'''

def image_card(img_path_or_name, caption, images_base=None):
    """
    带细边框与居中题注的配图卡片
    """
    if images_base and not os.path.isabs(img_path_or_name):
        full_path = os.path.join(images_base, img_path_or_name)
    else:
        full_path = img_path_or_name
    return f'''<section style="margin-top:24px;">
  <figure style="font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;margin:0;">
    <section style="border-radius:6px;overflow:hidden;border:1px solid #bfc1b7;display:block;">
      <span leaf=""><img src="{full_path}" alt="" style="max-width:100%;height:auto;display:block;margin:0 auto;"></span>
    </section>
    <figcaption style="font-size:13px;line-height:1.7;color:#65675e;text-align:center;margin-top:10px;"><span leaf="">— {caption} —</span></figcaption>
  </figure>
</section>'''

def meme_card(img_path_or_name, images_base=None, width_px=155):
    """
    轻量居中表情包插图组件（无边框、无题注，适用文章中穿插贴合语境的搞笑表情包增加活人感）
    """
    if images_base and not os.path.isabs(img_path_or_name):
        full_path = os.path.join(images_base, img_path_or_name)
    else:
        full_path = img_path_or_name
    return f'<section style="margin:14px 0 18px;text-align:center;"><span leaf=""><img src="{full_path}" alt="" style="width:{width_px}px;max-width:46%;height:auto;display:inline-block;border-radius:6px;"></span></section>'

def editors_note(tag, sub, text):
    """
    暗夜控制台卡片：黑色顶部状态栏 + 浅米色内容主体 + 细边框
    """
    return f'''<section style="margin-top:24px;">
  <section style="background:#fdfdf8;border:1px solid #bfc1b7;border-radius:6px;overflow:hidden;font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">
    <section style="padding:10px 16px;background:#1e1f23;display:flex;align-items:center;justify-content:space-between;gap:10px;">
      <span style="font-size:12px;font-weight:700;letter-spacing:1.5px;color:#fdfdf8;"><span leaf="">{tag}</span></span>
      <span style="font-size:10px;font-weight:500;color:#a0a29a;letter-spacing:1px;"><span leaf="">{sub}</span></span>
    </section>
    <section style="padding:14px 16px;">
      <p style="margin:0;font-size:13px;line-height:1.85;color:#4d4f46;text-align:justify;">
        {text}
      </p>
    </section>
  </section>
</section>'''

def quote_card(quote_text, author_title):
    """
    科技蓝边引言卡片：左侧 4px solid 强调色（支持主题覆盖）
    """
    qb_bg = _t("quote_bg", "#f7f8f4")
    qb_border = _t("quote_border", "#2e6cc4")
    txt_c = _t("heading_color", "#23251d")
    sub_c = _t("text_light", "#65675e")
    return f'''<section style="margin-top:24px;">
  <section style="background:{qb_bg};border-left:4px solid {qb_border};padding:14px 18px;border-radius:0 6px 6px 0;font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">
    <p style="margin:0 0 6px;font-size:14px;line-height:1.8;color:{txt_c};font-weight:600;"><span leaf="">“{quote_text}”</span></p>
    <p style="margin:0;font-size:12px;color:{sub_c};text-align:right;"><span leaf="">—— {author_title}</span></p>
  </section>
</section>'''

def code_block(lang, code_lines, title="COMMAND CENTER"):
    """
    深色终端窗口代码块
    """
    code_html = "<br>".join([f'<span leaf="">{line}</span>' for line in code_lines])
    return f'''<section style="margin-top:24px;">
  <section style="background:#1e1f23;border-radius:6px;overflow:hidden;border:1px solid #333630;font-family:ui-monospace,Menlo,Monaco,Consolas,monospace;">
    <section style="padding:8px 14px;background:#2b2d32;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #383a40;">
      <span style="font-size:11px;color:#9ea096;font-weight:700;letter-spacing:1px;text-transform:uppercase;"><span leaf="">{lang}</span></span>
      <span style="font-size:10px;color:#6d7066;"><span leaf="">{title}</span></span>
    </section>
    <section style="padding:14px 16px;overflow-x:auto;color:#e6e7e3;font-size:12px;line-height:1.7;">
      {code_html}
    </section>
  </section>
</section>'''

def comparison_table(headers, rows):
    """
    高清双色细线对照大表
    """
    th_cells = "".join([f'<th style="border:1px solid #bfc1b7;padding:9px 12px;background:#eeefe9;font-weight:800;color:#23251d;font-size:13px;text-align:left;"><span leaf="">{h}</span></th>' for h in headers])
    tr_rows = []
    for r in rows:
        td_cells = "".join([f'<td style="border:1px solid #bfc1b7;padding:8px 12px;font-size:12px;line-height:1.7;color:#4d4f46;"><span leaf="">{c}</span></td>' for c in r])
        tr_rows.append(f'<tr>{td_cells}</tr>')
    rows_html = "".join(tr_rows)
    return f'''<section style="margin-top:24px;overflow-x:auto;">
  <table style="width:100%;border-collapse:collapse;font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;margin:0;">
    <thead>
      <tr>{th_cells}</tr>
    </thead>
    <tbody>
      {rows_html}
    </tbody>
  </table>
</section>'''

def divider():
    """
    居中 48px 极细分割线
    """
    return f'''<section style="margin:36px 0;text-align:center;">
  <span style="display:inline-block;width:48px;height:2px;background:#bfc1b7;vertical-align:middle;"><span leaf="">&nbsp;</span></span>
</section>'''

def header_meta(*args, **kwargs):
    """
    【永久废弃且严禁在正文中使用】
    微信公众平台在移动端与桌面端已自带官方原生置顶大标题与作者栏。
    在正文中再次添加 header_meta 会导致标题和作者信息重复出现两次（严重影响阅读体验）！
    正文必须直接从第一段故事切入，严禁添加任何重复的 h1 标题块。
    为防止任何已有模板或代码误调用，本函数已安全重构为直接返回空字符串 ""。
    """
    return ""

def github_portal_card(github_url, online_mirror=None, stars="100,000+", forks="10,000+", maintainers="1,000+", tip="源码和各系统安装包都放在发布页里，按自己电脑或手机版本挑对应的下载。"):
    """
    文末高质感 GitHub 传送门卡片
    """
    mirror_html = ""
    if online_mirror:
        mirror_html = f'''<section style="background:#eeefe9;padding:10px 14px;border-radius:6px;border:1px dashed #bfc1b7;text-align:left;margin-top:8px;">
    <p style="margin:0;font-size:11px;color:#65675e;font-weight:600;"><span leaf="">官方网页版在线检索导航：</span></p>
    <p style="margin:2px 0 0;font-size:13px;font-weight:700;color:#2e6cc4;font-family:ui-monospace,Menlo,Monaco,Consolas,monospace;"><span leaf="">{online_mirror}</span></p>
  </section>'''
    return f'''<section style="margin-top:36px;padding:20px 20px;background:#fdfdf8;border-radius:8px;border:1.5px solid #23251d;text-align:center;font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">
  <p style="margin:0 0 8px;font-size:16px;font-weight:800;color:#23251d;"><span leaf="">软件仓库与下载页面</span></p>
  <p style="margin:0 0 14px;font-size:12px;line-height:1.6;color:#65675e;"><span leaf="">{tip}</span></p>
  <section style="background:#eeefe9;padding:10px 14px;border-radius:6px;border:1px dashed #bfc1b7;text-align:left;">
    <p style="margin:0;font-size:11px;color:#65675e;font-weight:600;"><span leaf="">GitHub 官方开源地址：</span></p>
    <p style="margin:2px 0 0;font-size:13px;font-weight:700;color:#2e6cc4;font-family:ui-monospace,Menlo,Monaco,Consolas,monospace;"><span leaf="">{github_url}</span></p>
  </section>
  {mirror_html}
  <p style="margin:12px 0 0;font-size:11px;color:#9ea096;"><span leaf="">⭐ {stars} Stars · 🍴 {forks} Forks · 👥 {maintainers} 维护者</span></p>
</section>'''

DEFAULT_MP_PROFILE = {
    "biz_id": "",
    "nickname": "",
    "headimg": "",
    "signature": "",
}

def mp_profile_card(
    biz_id="",
    nickname="",
    headimg="",
    signature="",
):
    """
    微信官方原生公众号名片 (<mp-common-profile>)
    固定置于文章最底部，读者可直接点击卡片关注公众号。
    优先读取传入参数或 references/config.json 中的 mp_profile；未配置 biz_id 时返回空字符串，避免误插他人名片。
    """
    cfg_profile = _TEMPLATE_CFG.get("mp_profile", {}) if isinstance(_TEMPLATE_CFG, dict) else {}
    biz_id = (biz_id or cfg_profile.get("biz_id", "") or "").strip()
    if not biz_id:
        return ""
    nickname = nickname or cfg_profile.get("nickname", "") or _TEMPLATE_CFG.get("default_author", "") or "本公众号"
    headimg = headimg or cfg_profile.get("headimg", "")
    signature = signature or cfg_profile.get("signature", "")
    return (
        f'<section style="margin-top:24px;" nodeleaf="">'
        f'<mp-common-profile class="js_uneditable custom_select_card mp_profile_iframe" '
        f'data-pluginname="mpprofile" '
        f'data-nickname="{nickname}" '
        f'data-index="0" '
        f'data-from="2" '
        f'data-headimg="{headimg}" '
        f'data-signature="{signature}" '
        f'data-id="{biz_id}" '
        f'data-is_biz_ban="0" '
        f'data-origin_num="0" '
        f'data-biz_account_status="0">'
        f'</mp-common-profile>'
        f'</section>'
    )

def official_portal_card(
    url,
    title="官方文档与使用入口",
    url_label="官方直达地址：",
    tip="完整命令说明与版本要求都整理在官方页面，复制链接到浏览器打开即可查看。",
    footer_note="",
):
    """
    文末高质感官方页面 / 教程资源传送门卡片（适用 AI 官方新品或非 GitHub 页面）
    """
    footer_html = (
        f'\n  <p style="margin:12px 0 0;font-size:11px;color:#9ea096;"><span leaf="">{footer_note}</span></p>'
        if footer_note else ""
    )
    return f'''<section style="margin-top:32px;padding:20px 20px;background:#fdfdf8;border-radius:8px;border:1.5px solid #23251d;text-align:center;font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">
  <p style="margin:0 0 8px;font-size:16px;font-weight:800;color:#23251d;"><span leaf="">{title}</span></p>
  <p style="margin:0 0 14px;font-size:12px;line-height:1.6;color:#65675e;"><span leaf="">{tip}</span></p>
  <section style="background:#eeefe9;padding:10px 14px;border-radius:6px;border:1px dashed #bfc1b7;text-align:left;">
    <p style="margin:0;font-size:11px;color:#65675e;font-weight:600;"><span leaf="">{url_label}</span></p>
    <p style="margin:2px 0 0;font-size:13px;font-weight:700;color:#2e6cc4;font-family:ui-monospace,Menlo,Monaco,Consolas,monospace;"><span leaf="">{url}</span></p>
  </section>{footer_html}
</section>'''

def outro_follow_card(
    author=None,
    tagline="平时主要分享最新的 AI 时效资讯、小白一看就懂的 AI 实用玩法，偶尔也会挑顺手的效率工具，觉得有用可以点卡片关注。",
    include_mp_profile=True,
):
    """
    底部关注与互动卡片（当 config.json 配置了 mp_profile.biz_id 时自动附带微信官方公众号名片）
    """
    author = author or (_TEMPLATE_CFG.get("default_author") if isinstance(_TEMPLATE_CFG, dict) else "") or "本公众号"
    follow_box = f'''<section style="margin-top:28px;padding:18px 20px;background:#f7f8f4;border-radius:8px;border:1px solid #bfc1b7;text-align:center;font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">
  <p style="margin:0 0 6px;font-size:14px;font-weight:800;color:#23251d;"><span leaf="">欢迎关注「{author}」</span></p>
  <p style="margin:0;font-size:12px;line-height:1.8;color:#65675e;"><span leaf="">{tagline}</span></p>
</section>'''
    if include_mp_profile:
        card_html = mp_profile_card(nickname=author)
        if card_html:
            return follow_box + "\n" + card_html
    return follow_box

def lead_magnet_card(*args, **kwargs):
    """
    【已全面废弃并禁用 - 严禁使用】
    根据号主铁律与顶级工程红线第 8 条，彻底杜绝“后台回复暗号/读者福利领取”等套路化引流卡片。
    技术内刊必须坦荡零套路全盘交付干货。
    本函数直接抛出异常，防止任何后续文章误用。
    """
    raise RuntimeError("【严格红线禁止】文章严禁使用 lead_magnet_card 或任何后台回复暗号卡片！请直接在正文与 github_portal_card 中全盘坦荡交付开源地址与干货！")

def interactive_cta_card(question, sub_tip="精选留言将置顶展示，欢迎交流踩坑心得！"):
    """
    【严格禁用】评论区盖楼引导卡片 (Interactive CTA Card)
    用户明确要求文末不写任何评论区/留言区提问引导内容，保留签名仅作硬熔断防误用。
    """
    raise RuntimeError("【严格红线禁止】文章文末严禁出现任何评论区/留言区互动提问引导块（interactive_cta_card 或同类段落）！")

def section_title_editorial(title, sub=None, num=None):
    """
    科技杂志风（Cyber-Zen / Editorial）小标题：
    Noto Serif SC 衬线体，21px 加粗，朱砂红 #cf4436，平实质感
    """
    num_html = f'<span style="font-size:13px;font-weight:700;color:#9e9e98;letter-spacing:1.5px;margin-right:8px;font-family:ui-monospace,Menlo,monospace;"><span leaf="">CASE {num} // </span></span>' if num else ''
    sub_html = f'<p style="margin:4px 0 0;font-size:12px;color:#85877e;font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;letter-spacing:0.8px;"><span leaf="">{sub}</span></p>' if sub else ''
    return f'''<section style="margin-top:38px;margin-bottom:14px;">
  <section style="font-family:STSong,Songti SC,Georgia,serif;">
    <h2 style="margin:0;font-size:21px;font-weight:700;line-height:1.4;color:#cf4436;letter-spacing:0.3px;">
      {num_html}<span leaf="">{title}</span>
    </h2>
    {sub_html}
  </section>
</section>'''

def p_editorial(text, align="justify"):
    """
    科技杂志风温润正文：15px，行高 1.9，温润深灰 #4a4a45
    """
    return f'''<section style="margin-top:20px;">
  <section style="font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">
    <p style="margin:0;font-size:15px;line-height:1.9;text-align:{align};color:#4a4a45;letter-spacing:0.2px;">
      {text}
    </p>
  </section>
</section>'''

def p_native(text, margin_top=16, align=None):
    """
    轻快原生工具实测正文（对标头部工具号低视觉阻力裸感呼吸风）：
    默认 15px、近纯黑 rgba(0,0,0,0.9)、行高 1.6、字距 0.8px、左对齐防英文空洞（支持自定义主题覆盖）
    """
    fs = _t("font_size", "15px")
    lh = _t("line_height", "1.6")
    ls = _t("letter_spacing", "0.8px")
    al = align or _t("text_align", "left")
    tc = _t("text_color", "rgba(0,0,0,0.9)")
    return (
        f'<section style="margin-top:{margin_top}px;">'
        f'<p style="margin:0 8px;font-size:{fs};line-height:{lh};letter-spacing:{ls};text-align:{al};'
        f'color:{tc};font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        f'<span leaf="">{text}</span>'
        f'</p></section>'
    )

def strong_native(text, color=None):
    """
    工具实测原生单主色重点加粗（克制统一用品牌青绿 #00997F，或主题 accent_color）
    """
    c = color or _t("accent_color", "#00997F")
    return f'<strong style="color:{c};font-weight:700;"><span leaf="">{text}</span></strong>'

def warn_native(text):
    """
    工具实测避坑/收费短提示红字（克制使用）
    """
    return f'<strong style="color:#FF4C41;font-weight:700;"><span leaf="">{text}</span></strong>'

def section_title_native(title, margin_top=44):
    """
    工具实测极简小标题：无竖线/序号/背景卡，靠 20px 纯黑加粗 + 44px 超大段前留白建立自然呼吸分隔（支持主题覆盖）
    """
    hs = _t("heading_size", "20px")
    hc = _t("heading_color", "rgba(0,0,0,0.92)")
    return (
        f'<section style="margin-top:{margin_top}px;margin-bottom:12px;">'
        f'<p style="margin:0 8px;font-size:{hs};line-height:1.4;letter-spacing:0.5px;font-weight:700;'
        f'color:{hc};font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        f'<span leaf="">{title}</span>'
        f'</p></section>'
    )

def screenshot_card(img_path_or_name, images_base=None, caption=None):
    """
    轻量级无重框真机软件截图卡片（工具实测流专用：去掉厚重外框与冗长题注，让真实界面成为第一主角）
    """
    if images_base and not os.path.isabs(img_path_or_name):
        full_path = os.path.join(images_base, img_path_or_name)
    else:
        full_path = img_path_or_name
    cap_html = (
        f'<p style="margin:6px 0 0;font-size:12px;line-height:1.5;color:#888888;text-align:center;"><span leaf="">{caption}</span></p>'
        if caption else ""
    )
    return (
        f'<section style="text-align:center;padding:6px 8px;margin-top:12px;" nodeleaf="">'
        f'<span leaf=""><img src="{full_path}" alt="" style="max-width:100%;height:auto;display:block;margin:0 auto;border-radius:4px;"></span>'
        f'{cap_html}</section>'
    )

def summary_30s_card(bullets, title="30 秒先看结论", date_tag=None):
    """
    高 eCPM AI 选型/评测专属「30 秒决策分流卡」（对标洛洛AI说，只做选型分流与雷区预警，不剧透正文细节）
    """
    date_html = (
        f'<span style="font-size:11px;color:#64748b;font-weight:500;"><span leaf="">核对状态：{date_tag}</span></span>'
        if date_tag else ""
    )
    items_html = "".join([
        f'<p style="margin:0 0 8px;font-size:14px;line-height:1.7;color:#1e293b;"><span leaf="">• {b}</span></p>'
        for b in bullets
    ])
    return (
        f'<section style="margin-top:22px;background:#f4f9fb;border-left:4px solid #0284c7;padding:14px 16px;border-radius:0 6px 6px 0;'
        f'font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        f'<section style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">'
        f'<p style="margin:0;font-size:15px;font-weight:800;color:#0f172a;"><span leaf="">{title}</span></p>'
        f'{date_html}</section>{items_html}</section>'
    )

def author_ramble_card(text, author="号主碎碎念"):
    """
    真实翻车细节与个人体验毛边卡片（对标洛洛碎碎念，增强活人感与真实可信度）
    """
    return (
        f'<section style="margin-top:22px;background:#fbfaf4;border-left:3px solid #d97706;padding:12px 16px;border-radius:0 6px 6px 0;'
        f'font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        f'<p style="margin:0 0 6px;font-size:13px;font-weight:800;color:#b45309;"><span leaf="">{author}</span></p>'
        f'<p style="margin:0;font-size:14px;line-height:1.75;color:#4d4f46;"><span leaf="">{text}</span></p>'
        f'</section>'
    )

def strong_editorial(text):
    """
    科技杂志风朱砂红加粗重点
    """
    return f'<strong style="color:#cf4436;font-weight:700;"><span leaf="">{text}</span></strong>'


# ============================================================
# center_editorial 主题组件（居中短句 + 三色语义高亮 + 专属行内小贴纸）
# ============================================================
STICKER_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "stickers")
STICKER_MAP = {
    "吃瓜": "01_chigua.png",
    "查证": "02_chazheng.png",
    "疑惑": "03_yihuo.png",
    "无语": "04_wuyu.png",
    "顶锅盖": "05_dingguogai.png",
    "真香": "06_zhenxiang.png",
    "破防": "07_pofang.png",
    "爆肝": "08_baogan.png",
    "星标": "09_xingbiao.png",
    "先存着": "10_shoucang.png",
    "chigua": "01_chigua.png",
    "chazheng": "02_chazheng.png",
    "yihuo": "03_yihuo.png",
    "wuyu": "04_wuyu.png",
    "dingguogai": "05_dingguogai.png",
    "zhenxiang": "06_zhenxiang.png",
    "pofang": "07_pofang.png",
    "baogan": "08_baogan.png",
    "xingbiao": "09_xingbiao.png",
    "shoucang": "10_shoucang.png",
}
STICKER_EMOJI_FALLBACK = {
    "01_chigua.png": "🍉",
    "02_chazheng.png": "🔍",
    "03_yihuo.png": "❓",
    "04_wuyu.png": "😑",
    "05_dingguogai.png": "🫣",
    "06_zhenxiang.png": "👍",
    "07_pofang.png": "🤯",
    "08_baogan.png": "☕",
    "09_xingbiao.png": "⭐",
    "10_shoucang.png": "🔖",
}


def p_center(text, margin_bottom=26):
    """居中短句正文（冷板岩蓝灰 #495970，15px / 30px 行高 / 1.6px 字距，支持 <br /> 断行）。
    不外包 <span leaf="">，交给 LeafWrapper.wrap() 自动包裹文本节点，防止嵌套 strong/pill/img 失效。
    """
    return (
        f'<p style="margin:0 10px {margin_bottom}px;text-align:center;font-size:15px;line-height:30px;'
        f'letter-spacing:1.6px;color:#495970;'
        f'font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        f'{text}</p>'
    )


def aside_note(text, margin_bottom=24):
    """居中浅灰括号吐槽小字（#94a3b8 / 13px）。"""
    return (
        f'<p style="margin:-14px 10px {margin_bottom}px;text-align:center;font-size:13px;line-height:26px;'
        f'letter-spacing:1px;color:#94a3b8;'
        f'font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        f'{text}</p>'
    )


def pill_blue(text, bg="#ebf5ff", fg="#174ea6"):
    """浅蓝胶囊金句高亮（微信安全内联样式）。"""
    return (
        f'<span style="background-color:{bg};color:{fg};font-weight:700;'
        f'padding:3px 8px;border-radius:6px;line-height:1.5;">{text}</span>'
    )


def strong_slate(text):
    """深炭黑加粗（数字、硬结论）。"""
    return f'<strong style="color:#243242;font-weight:700;">{text}</strong>'


def strong_sky(text):
    """亮天蓝加粗（工具名、原话、推荐项）。"""
    return f'<strong style="color:#2492eb;font-weight:700;">{text}</strong>'


def strong_coral(text):
    """珊瑚红加粗（炸裂观点、踩坑警示）。"""
    return f'<strong style="color:#ee6055;font-weight:700;">{text}</strong>'


def inline_sticker(name, images_dir=None, height=30, alt=None, fallback_emoji=True):
    """
    嵌入句子末尾的 30px Retina 超清透明底专属头像行内小贴纸。
    - 若 assets/stickers/<name>.png 存在：导出 96px（3x Retina）*_s96.png 并锁死 width/height/data-w。
    - 若新用户尚未 DIY 贴纸：自动优雅降级为对应原生 Emoji（zero 破图），详见 references/diy_stickers_and_themes.md。
    """
    fname = STICKER_MAP.get(name, name if str(name).endswith(".png") else f"{name}.png")
    src_path = os.path.join(STICKER_DIR, fname)
    if not os.path.isfile(src_path):
        if fallback_emoji:
            return STICKER_EMOJI_FALLBACK.get(fname, "")
        return ""
    out_fname = fname.replace(".png", "_s96.png")
    render_h = int(height)
    render_w = render_h
    try:
        from PIL import Image
        with Image.open(src_path) as im:
            sw, sh = im.size
            render_w = max(20, int(round(sw * render_h / max(sh, 1))))
            if images_dir:
                os.makedirs(images_dir, exist_ok=True)
                dst_path = os.path.join(images_dir, out_fname)
                phys_h = 96
                phys_w = max(60, int(round(sw * phys_h / max(sh, 1))))
                im.resize((phys_w, phys_h), Image.Resampling.LANCZOS).save(dst_path, "PNG", optimize=True)
    except Exception:
        if images_dir:
            import shutil
            os.makedirs(images_dir, exist_ok=True)
            shutil.copy2(src_path, os.path.join(images_dir, out_fname))
    label = alt or name
    return (
        f'<img src="{out_fname}" alt="{label}" width="{render_w}" height="{render_h}" data-w="{render_w}" '
        f'style="display:inline-block;width:{render_w}px;height:{render_h}px;max-width:{render_w}px;vertical-align:-8px;margin:0 3px;border:0;" />'
    )


def section_banner_center(line1, line2=None):
    """纯粹 center_editorial 胶囊问句章节横幅（浅天蓝底渐层 + 深灰细描边）。"""
    l2_html = f'<br /><strong style="color:#243242;font-weight:800;">{line2}</strong>' if line2 else ""
    return (
        f'<section style="margin:34px 10px 22px;text-align:center;">'
        f'<section style="display:inline-block;width:92%;max-width:520px;box-sizing:border-box;'
        f'border:1.5px solid #243242;border-radius:999px;overflow:hidden;'
        f'background:linear-gradient(180deg,#ffffff 0%,#ffffff 48%,#eaf4ff 48%,#d8ecff 100%);'
        f'padding:14px 20px;font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        f'<p style="margin:0;font-size:15.5px;line-height:1.55;letter-spacing:0.6px;color:#243242;text-align:center;">'
        f'<strong style="color:#243242;font-weight:800;">{line1}</strong>{l2_html}'
        f'</p></section></section>'
    )


def evidence_card(img_filename, guide_text=None, pill_label=None, summary=None, pill_bg="#2492eb"):
    """三重圆角证据/截图卡片：外层 #f7f7f7 -> 描边 #ebebeb -> 内衬 #ffffff。"""
    guide_html = (
        f'<p style="margin:26px 10px 10px;text-align:center;font-size:12.5px;font-weight:600;'
        f'letter-spacing:1.2px;color:#8c9bb0;'
        f'font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        f'{guide_text}</p>'
        if guide_text else ""
    )
    meta_html = ""
    if pill_label or summary:
        pill_html = (
            f'<span style="display:inline-block;background:{pill_bg};color:#ffffff;font-size:12px;'
            f'font-weight:700;padding:2px 10px;border-radius:999px;margin-bottom:6px;">{pill_label}</span><br />'
            if pill_label else ""
        )
        sum_html = f'<span style="font-size:13px;line-height:1.7;color:#495970;">{summary}</span>' if summary else ""
        meta_html = f'<section style="margin:10px 4px 2px;text-align:left;">{pill_html}{sum_html}</section>'
    return (
        f'{guide_html}'
        f'<section style="margin:0 4px 26px;background:#f7f7f7;border-radius:19px;padding:1px;">'
        f'<section style="background:#ebebeb;border-radius:18px;padding:1px;">'
        f'<section style="background:#ffffff;border-radius:16px;padding:7px;text-align:center;">'
        f'<img src="{img_filename}" style="display:block;width:100%;height:auto;border-radius:10px;" />'
        f'{meta_html}'
        f'</section></section></section>'
    )


def info_card_center(title, items):
    """纯粹 center_editorial 速查清单卡（三重圆角灰白底 + 彩色左竖条）。items: [(tag, desc, accent_hex), ...]"""
    rows_html = "".join(
        f'<section style="background:#ffffff;border:1px solid #ebebeb;border-left:4px solid {acc};'
        f'border-radius:10px;padding:10px 14px;margin-bottom:8px;text-align:left;">'
        f'<p style="margin:0;font-size:14px;line-height:1.65;color:#243242;">'
        f'<strong style="color:#243242;font-weight:700;">{tag}</strong></p>'
        f'<p style="margin:2px 0 0;font-size:13px;line-height:1.6;color:#495970;">{desc}</p>'
        f'</section>'
        for tag, desc, acc in items
    )
    return (
        f'<section style="margin:10px 4px 26px;background:#f7f7f7;border-radius:19px;padding:1px;">'
        f'<section style="background:#ebebeb;border-radius:18px;padding:1px;">'
        f'<section style="background:#f9fafb;border-radius:16px;padding:12px;'
        f'font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        f'<p style="margin:0 0 10px;text-align:center;font-size:13px;font-weight:700;letter-spacing:1.2px;color:#2492eb;">{title}</p>'
        f'{rows_html}'
        f'</section></section></section>'
    )


def command_card_center(label, code_text):
    """浅蓝灰极简命令/口令卡（与 center_editorial 同色系）。"""
    safe_code = code_text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br />")
    return (
        f'<section style="margin:6px 4px 24px;background:#f7f7f7;border-radius:16px;padding:1px;">'
        f'<section style="background:#e8eef5;border-radius:15px;padding:1px;">'
        f'<section style="background:#f5f8fc;border-radius:14px;padding:12px 14px;text-align:left;'
        f'font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        f'<p style="margin:0 0 6px;font-size:12px;font-weight:700;color:#2492eb;letter-spacing:0.6px;">{label}</p>'
        f'<p style="margin:0;font-size:12.5px;line-height:1.7;color:#243242;word-break:break-all;'
        f'font-family:ui-monospace,Menlo,Consolas,monospace;">{safe_code}</p>'
        f'</section></section></section>'
    )


def portal_card_center(url, title, meta_line=None, tip=None):
    """纯粹 center_editorial 仓库/链接卡。"""
    meta_html = f'<p style="margin:4px 0 0;font-size:12px;color:#8c9bb0;text-align:center;">{meta_line}</p>' if meta_line else ""
    tip_html = f'<p style="margin:8px 0 0;font-size:12.5px;line-height:1.65;color:#495970;text-align:center;">{tip}</p>' if tip else ""
    return (
        f'<section style="margin:18px 4px 24px;background:#f7f7f7;border-radius:19px;padding:1px;">'
        f'<section style="background:#ebebeb;border-radius:18px;padding:1px;">'
        f'<section style="background:#ffffff;border-radius:16px;padding:16px 14px;text-align:center;'
        f'font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        f'<p style="margin:0 0 6px;font-size:12px;font-weight:700;letter-spacing:1.2px;color:#2492eb;">项目地址</p>'
        f'<p style="margin:0;font-size:14.5px;font-weight:700;color:#243242;">{title}</p>'
        f'<p style="margin:6px 0 0;font-size:12.5px;color:#174ea6;background:#ebf5ff;display:inline-block;'
        f'padding:4px 10px;border-radius:6px;word-break:break-all;">{url}</p>'
        f'{meta_html}{tip_html}'
        f'</section></section></section>'
    )


def outro_center_card(slogan, author=None, include_mp_profile=True):
    """纯粹极简收尾：细灰分隔线 + 一句金句 + 微信官方关注名片（自动读取 config.json 的 default_author）。"""
    display_author = author or _TEMPLATE_CFG.get("default_author", "你的公众号名称")
    mp_html = mp_profile_card() if include_mp_profile else ""
    return (
        f'<section style="margin:30px 10px 16px;border-top:1px solid #ebebeb;padding-top:18px;text-align:center;'
        f'font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        f'<p style="margin:0 0 6px;font-size:16px;font-weight:800;letter-spacing:1px;color:#243242;">{slogan}</p>'
        f'<p style="margin:0 0 14px;font-size:11.5px;color:#94a3b8;">© {display_author} · 实测整理</p>'
        f'</section>{mp_html}'
    )

def test_case_card(case_no, title, prompt_text, result_summary, evidence=None):
    """
    真机硬核实测卡片 (Edge-Case Torture Test Card)
    对标顶级技术自媒体的实机探针测试，突出真实输入、分步响应与证据链
    """
    evidence_html = f'''<section style="margin-top:10px;padding-top:8px;border-top:1px dashed #dcded6;font-size:11px;color:#7c7e75;display:flex;align-items:center;justify-content:space-between;">
      <span><span leaf="">🔍 验证证据链：{evidence}</span></span>
      <span style="color:#16a085;font-weight:600;"><span leaf="">✓ 实测通过</span></span>
    </section>''' if evidence else ''
    return f'''<section style="margin-top:26px;border-radius:8px;border:1px solid #dcded6;background:#fcfcf9;overflow:hidden;font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">
  <section style="padding:10px 16px;background:#f3f4ee;border-bottom:1px solid #dcded6;display:flex;align-items:center;justify-content:space-between;">
    <span style="font-size:12px;font-weight:700;color:#cf4436;letter-spacing:1px;font-family:ui-monospace,Menlo,monospace;"><span leaf="">TEST CASE #{case_no:02d}</span></span>
    <span style="font-size:12px;font-weight:700;color:#23251d;"><span leaf="">{title}</span></span>
  </section>
  <section style="padding:14px 16px;">
    <section style="background:#ffffff;border:1px solid #e3e5dc;border-radius:6px;padding:10px 14px;margin-bottom:12px;">
      <p style="margin:0 0 4px;font-size:11px;font-weight:700;color:#85877e;"><span leaf="">💬 刁钻提问 / 极限测试输入：</span></p>
      <p style="margin:0;font-size:13px;line-height:1.6;color:#1e1f23;font-style:italic;"><span leaf="">“{prompt_text}”</span></p>
    </section>
    <section style="font-size:13px;line-height:1.8;color:#4a4a45;">
      {result_summary}
    </section>
    {evidence_html}
  </section>
</section>'''


_URL_TOKEN_RE = re.compile(r'https?://[^\s<>"\'\u4e00-\u9fff]+')
_BOLD_PUNCT_LEAF_RE = re.compile(r'(<strong\b[^>]*>\s*<span\s+leaf="">)(.*?)([，。！？；：、]+)(</span>\s*</strong>)', re.DOTALL)
_BOLD_PUNCT_PLAIN_RE = re.compile(r'(<strong\b[^>]*>)([^<]*?)([，。！？；：、]+)(</strong>)', re.DOTALL)


def fix_cjk_spacing_text(text):
    """在中英文/数字交界自动补 1 个半角空格，跳过 URL 与标点。"""
    if not text or not text.strip():
        return text
    urls = []

    def _stash(m):
        urls.append(m.group(0))
        return f"__URL_TOKEN_{len(urls) - 1}__"

    masked = _URL_TOKEN_RE.sub(_stash, text)
    masked = re.sub(r'([\u4e00-\u9fff])([A-Za-z0-9])', r'\1 \2', masked)
    masked = re.sub(r'([A-Za-z0-9])([\u4e00-\u9fff])', r'\1 \2', masked)
    for idx, u in enumerate(urls):
        masked = masked.replace(f"__URL_TOKEN_{idx}__", u)
    return masked


def fix_cjk_bold_punctuation(html_str):
    """将 </strong> 末尾粘连的中文标点自动外移并保留 <span leaf=""> 包裹，防止手机端孤立标点换行加粗。"""
    out = _BOLD_PUNCT_LEAF_RE.sub(r'\1\2\4<span leaf="">\3</span>', html_str)
    out = _BOLD_PUNCT_PLAIN_RE.sub(r'\1\2\4<span leaf="">\3</span>', out)
    return out


def convert_links_to_footnotes(html_str):
    """将正文中误写的非微信外链 <a> 自动转为上标脚注 + 底部参考链接区，避免微信屏蔽外链。"""
    if "<a " not in html_str and "<a\n" not in html_str:
        return html_str
    footnotes = []

    def _replace_a(m):
        attrs_str = m.group(1)
        inner = m.group(2)
        href_m = re.search(r'href=["\']([^"\']+)["\']', attrs_str, re.I)
        if not href_m:
            return m.group(0)
        href = href_m.group(1).strip()
        if not href or href.startswith("#") or "mp.weixin.qq.com" in href:
            return m.group(0)
        plain_lbl = re.sub(r'<[^>]+>', '', inner).strip() or href
        footnotes.append((len(footnotes) + 1, plain_lbl, href))
        idx = len(footnotes)
        return f'<span leaf="">{plain_lbl}</span><sup style="color:#2e6cc4;font-size:11px;font-weight:700;"><span leaf="">[{idx}]</span></sup>'

    updated = re.sub(r'<a\b([^>]*)>(.*?)</a>', _replace_a, html_str, flags=re.I | re.DOTALL)
    if not footnotes:
        return updated

    items = "".join(
        f'<p style="margin:2px 0;font-size:12px;line-height:1.6;color:#7c7e75;word-break:break-all;"><span leaf="">[{i}] {lbl}: {href}</span></p>'
        for i, lbl, href in footnotes
    )
    ref_block = (
        '<section style="margin-top:26px;padding:12px 14px;background:#f7f8f4;border-radius:6px;border:1px solid #dcded6;'
        'font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,sans-serif;">'
        '<p style="margin:0 0 6px;font-size:12px;font-weight:700;color:#4d4f46;"><span leaf="">参考链接</span></p>'
        f'{items}</section>'
    )
    mp_pos = updated.find("<mp-common-profile")
    if mp_pos > 0:
        sec_pos = updated.rfind("<section", 0, mp_pos)
        insert_at = sec_pos if sec_pos != -1 else mp_pos
        return updated[:insert_at] + ref_block + "\n" + updated[insert_at:]
    return updated + "\n" + ref_block


def inject_wechat_darkmode(html_str):
    """
    为正文内联样式自动注入微信暗黑模式属性 (data-darkmode-color / data-darkmode-bgcolor)，
    防止浅底卡片与深色代码终端在微信夜间模式下被反转失真。
    """
    def _tag_repl(m):
        tag_open = m.group(0)
        tag_name = m.group(1).lower()
        if tag_name not in ("p", "section", "span", "strong", "th", "td", "h2", "h3"):
            return tag_open
        if "data-darkmode-" in tag_open or "leaf=" in tag_open:
            return tag_open
        st_m = re.search(r'style="([^"]*)"', tag_open)
        if not st_m:
            return tag_open
        style = st_m.group(1)
        dm_attrs = []
        bg_m = re.search(r'background(?:-color)?:\s*([^;]+)', style, re.I)
        if bg_m:
            bg_val = bg_m.group(1).strip().lower()
            if bg_val in ("#1e1f23", "#2b2d32"):
                dm_attrs.append('data-darkmode-bgcolor="#1e1f23"')
            elif bg_val in ("#fdfdf8", "#f7f8f4", "#f4f9fb", "#fbfaf4", "#fcfcf9", "#ffffff", "#f7f7f7"):
                dm_attrs.append('data-darkmode-bgcolor="#232421"')
            elif bg_val in ("#eeefe9", "#f3f4ee", "#ebebeb"):
                dm_attrs.append('data-darkmode-bgcolor="#2c2d29"')
            elif bg_val == "#ebf5ff":
                dm_attrs.append('data-darkmode-bgcolor="#1e3a5f"')

        fg_m = re.search(r'(?:^|;)\s*color:\s*([^;]+)', style, re.I)
        if fg_m:
            fg_val = fg_m.group(1).strip().lower()
            if fg_val in ("#23251d", "rgba(0,0,0,0.92)", "#1e293b", "#1e1f23", "#243242"):
                dm_attrs.append('data-darkmode-color="#e5e6df"')
            elif fg_val in ("#4d4f46", "#4a4a45", "rgba(0,0,0,0.9)", "#333333", "#495970"):
                dm_attrs.append('data-darkmode-color="#d0d1ca"')
            elif fg_val in ("#65675e", "#888888", "#9ea096", "#7c7e75", "#85877e", "#94a3b8", "#8c9bb0"):
                dm_attrs.append('data-darkmode-color="#9ca095"')
            elif fg_val == "#00997f":
                dm_attrs.append('data-darkmode-color="#34d399"')
            elif fg_val in ("#ff4c41", "#cf4436", "#ee6055"):
                dm_attrs.append('data-darkmode-color="#f87171"')
            elif fg_val in ("#2e6cc4", "#2492eb", "#174ea6"):
                dm_attrs.append('data-darkmode-color="#60a5fa"')
            if not bg_m:
                dm_attrs.append('data-darkmode-bgcolor="transparent"')

        if not dm_attrs:
            return tag_open
        return tag_open[:-1] + " " + " ".join(dm_attrs) + ">"

    return re.sub(r'<([a-zA-Z0-9]+)\b[^>]*>', _tag_repl, html_str)


class LeafWrapper(HTMLParser):
    """
    自动确保所有文本节点 100% 被 <span leaf=""> 包裹，并执行微信排版细节清洗（中英文间距/加粗标点/暗黑兼容）
    """
    def __init__(self, cjk_spacing=True):
        super().__init__()
        self.output = []
        self.in_leaf = False
        self.leaf_depth = 0
        self.cjk_spacing = cjk_spacing
        self.mono_stack = []

    def handle_starttag(self, tag, attrs):
        attr_dict = dict(attrs)
        is_leaf = (tag == 'span' and 'leaf' in attr_dict)
        if is_leaf:
            self.leaf_depth += 1
            self.in_leaf = True
        style_val = attr_dict.get('style', '')
        is_mono = (tag in ('pre', 'code')) or ('ui-monospace' in style_val) or ('Menlo' in style_val)
        self.mono_stack.append(is_mono)

        attrs_str = ''
        if attrs:
            formatted_attrs = []
            for k, v in attrs:
                if v is None:
                    formatted_attrs.append(k)
                else:
                    formatted_attrs.append(f'{k}="{v}"')
            attrs_str = ' ' + ' '.join(formatted_attrs)
        
        self.output.append(f'<{tag}{attrs_str}>')

    def handle_endtag(self, tag):
        self.output.append(f'</{tag}>')
        if self.mono_stack:
            self.mono_stack.pop()
        if tag == 'span' and self.leaf_depth > 0:
            self.leaf_depth -= 1
            if self.leaf_depth == 0:
                self.in_leaf = False

    def handle_startendtag(self, tag, attrs):
        attrs_str = ''
        if attrs:
            formatted_attrs = []
            for k, v in attrs:
                if v is None:
                    formatted_attrs.append(k)
                else:
                    formatted_attrs.append(f'{k}="{v}"')
            attrs_str = ' ' + ' '.join(formatted_attrs)
        self.output.append(f'<{tag}{attrs_str}>')

    def handle_data(self, data):
        if self.cjk_spacing and data.strip() and not any(self.mono_stack):
            data = fix_cjk_spacing_text(data)
        if self.in_leaf or not data.strip():
            self.output.append(data)
        else:
            m = re.match(r'^(\s*)(.*?)(\s*)$', data, re.DOTALL)
            lead, text, trail = m.groups()
            self.output.append(f'{lead}<span leaf="">{text}</span>{trail}')

    @classmethod
    def wrap(cls, html_str, cjk_spacing=True, bold_punct=True, darkmode=True, footnotes=True):
        if footnotes:
            html_str = convert_links_to_footnotes(html_str)
        p = cls(cjk_spacing=cjk_spacing)
        p.feed(html_str)
        result = "".join(p.output)
        if bold_punct:
            result = fix_cjk_bold_punctuation(result)
        if darkmode:
            result = inject_wechat_darkmode(result)
        return result


def clean_wechat_html(html_str, cjk_spacing=True, bold_punct=True, darkmode=True, footnotes=True):
    """独立后处理入口：同时保障 <span leaf=""> 完整性与微信排版兼容性。"""
    return LeafWrapper.wrap(
        html_str,
        cjk_spacing=cjk_spacing,
        bold_punct=bold_punct,
        darkmode=darkmode,
        footnotes=footnotes,
    )

class LeafValidator(HTMLParser):
    """
    校验未包裹裸文本节点数量（目标为 0）
    """
    def __init__(self):
        super().__init__()
        self.tag_stack = []
        self.bare_texts = []

    def handle_starttag(self, tag, attrs):
        attr_dict = dict(attrs)
        is_leaf = (tag == 'span' and 'leaf' in attr_dict)
        self.tag_stack.append((tag, is_leaf))

    def handle_endtag(self, tag):
        if self.tag_stack:
            self.tag_stack.pop()

    def handle_data(self, data):
        text = data.strip()
        if text:
            has_leaf = any(t[1] for t in self.tag_stack)
            if not has_leaf:
                parent = self.tag_stack[-1][0] if self.tag_stack else 'root'
                self.bare_texts.append((parent, text[:40]))

    @classmethod
    def validate(cls, html_str):
        v = cls()
        v.feed(html_str)
        return v.bare_texts, []

