# GZH Article Pipeline

<p align="center">
  <strong>简体中文</strong> • <a href="README.en.md">English</a>
</p>

<p align="center">
  <img src="assets/hero-banner.jpg" alt="GZH Article Pipeline Banner" width="560" style="border-radius: 8px;" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square" alt="License: MIT" /></a>
  <a href="https://github.com/openai/codex"><img src="https://img.shields.io/badge/Codex-Skill-green.svg?style=flat-square" alt="Codex Skill" /></a>
  <a href="https://docs.anthropic.com/en/docs/claude-code"><img src="https://img.shields.io/badge/Claude%20Code-Skill-7C3AED.svg?style=flat-square" alt="Claude Code Skill" /></a>
  <a href="https://deepmind.google"><img src="https://img.shields.io/badge/Google-Antigravity-orange.svg?style=flat-square" alt="Google Antigravity" /></a>
  <a href="https://github.com/lukaizj/gzh-article-pipeline/stargazers"><img src="https://img.shields.io/github/stars/lukaizj/gzh-article-pipeline?style=flat-square&logo=github&label=Stars" alt="GitHub Stars" /></a>
  <a href="https://linux.do"><img src="https://img.shields.io/badge/LINUX%20DO-%E5%BC%80%E6%BA%90%E7%A4%BE%E5%8C%BA-F5B041.svg?style=flat-square" alt="LINUX DO" /></a>
</p>

<p align="center">
  <b>一句话让 Claude Code / Codex / Antigravity 帮你选题、写稿、做封面、质检排版，并推到微信公众号草稿箱。</b><br>
  <sub>只推草稿，不自动群发 · 全程本地运行，密钥不离机</sub>
</p>

> 💡 **赛道说明**：仓库默认按 **科技 / AI 工具号** 调优，但整套「选题 → 写稿 → 封面 → 质检 → 推草稿箱 → 复盘」骨架是**全赛道通用**的。做母婴、职场、情感、读书、养生等其他赛道的朋友，装好后让 AI 按你的读者画像改一下 `SKILL.md` 和 `references/` 就能直接套用。

<p align="center">
  <a href="#真实效果">真实效果</a> •
  <a href="#核心能力">核心能力</a> •
  <a href="#一键安装与配置">安装配置</a> •
  <a href="#常用指令">常用指令</a> •
  <a href="#常见问题">常见问题</a> •
  <a href="#交流支持">交流支持</a> •
  <a href="https://qidianforge.com/">奇点造物所工作站 ↗</a> •
  <a href="https://image.qidianforge.com/">AI 配图提示词画廊 ↗</a> •
  <a href="https://video.qidianforge.com/">AI 视频提示词画廊 ↗</a>
</p>

---

## 真实效果

流水线直接推送到公众号后台的**真实草稿箱成稿**，以及不同风格的 `21:9` 封面实战对比：

<p align="center">
  <img src="assets/showcase-draftbox.jpg" alt="微信公众号真实草稿箱成稿展示" width="640" style="border-radius: 8px; border: 1px solid #e5e7eb;" />
</p>

<table align="center">
  <tr>
    <td align="center"><img src="assets/showcase-cover-1.jpg" width="240" alt="暗调实机面板风" style="border-radius: 6px;" /></td>
    <td align="center"><img src="assets/showcase-cover-2.jpg" width="240" alt="浅冷红圈实测风" style="border-radius: 6px;" /></td>
    <td align="center"><img src="assets/showcase-cover-3.jpg" width="240" alt="斜切撞色真机风" style="border-radius: 6px;" /></td>
  </tr>
</table>

---

## 核心能力

- **三引擎选题**：联动 `aihot`（24h 热点）、`last30days`（近 30 天社区讨论）和 X 热门原贴，一次给出 6～8 个带切角方案。
- **去 AI 味写作 & 标题**：支持自然拟题与老稿审改重写（模式 E），去掉模板套话和违禁风险词。
- **封面与配图**：生成 `21:9` 公众号封面（**`1:1` 中央安全区居中锚点**，转发群聊不裁字）及小绿书 `3:4` 图卡；API `429` 自动切 Chrome 网页端兜底。
- **排版与离线质检**：内置 **3 套独立排版皮肤**（默认推荐 **`center_editorial` 居中短句风** / `olive_journal` 橄榄刊物风 / `tool_review` 裸感实测风），支持 **2 分钟用自己头像 DIY 10 枚透明底行内小贴纸**（详见 [`diy_stickers_and_themes.md`](gzh-article-pipeline/references/diy_stickers_and_themes.md) 与 `scripts/slice_stickers.py`，没贴纸时自动 Emoji 兜底）；自带 9 项离线质检。
- **复盘与多平台改写**：免密钥直连 Chrome 后台拉取完读率与推荐占比；支持把长文真改成小红书图文和抖音口播稿。

---

## 一键安装与配置

### 1. 安装 Skill（三选一）

**最省事 — 直接发给你的 AI 助手：**

```text
请帮我安装这个 skill：https://github.com/lukaizj/gzh-article-pipeline
```

**macOS / Linux：**

```bash
curl -fsSL https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.sh | bash
```

**Windows（PowerShell）：**

```powershell
irm https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.ps1 | iex
```

> 重复运行即可更新；已有同名目录会自动备份，并保留本地配置与数据。只想装到某一个 Agent 可加 `--agent codex|claude|antigravity`（Windows 用 `-Agent`）。

### 2. 微信凭据配置（仅推草稿箱需要，离线写作/质检可跳过）

1. 登录 [微信开发者平台](https://developers.weixin.qq.com/platform)（管理员扫码）→「我的业务」→ 选择公众号 →「开发密钥 / 基础信息」。
2. 获取 **`AppID`** 与 **`AppSecret`**，并把本机公网 IP（终端跑 `curl ifconfig.me`）填入 **API IP 白名单**。
3. 把 [`config.example.json`](gzh-article-pipeline/references/config.example.json) 复制为同目录 `config.json` 填入（或直接让 AI 按引导写入）。

<details>
<summary><strong>展开：手动安装、Windows 调试模式与目录结构</strong></summary>

```bash
git clone https://github.com/lukaizj/gzh-article-pipeline.git
cd gzh-article-pipeline
bash install.sh            # 或手动把下面 4 个目录复制到 ~/.codex/skills/（或 ~/.claude/skills/、~/.gemini/config/skills/）
pip3 install -r requirements.txt
```

- **macOS** 后台复盘与 `429` 网页接管走原生 AppleScript，零额外依赖。
- **Windows** 需安装 `playwright`，推荐用 `chrome.exe --remote-debugging-port=9222 --user-data-dir="<专用目录>"` 启动以复用登录态，详见 `gzh-article-pipeline/scripts/chrome_bridge.py`。

```text
gzh-article-pipeline/
├── install.sh / install.ps1     # 一键安装脚本
├── CLIENT_PROMPT_CARD.md        # 常用大白话指令卡（中/英）
├── requirements.txt             # Python 依赖
├── gzh-article-pipeline/        # 主 Skill（SKILL.md / scripts / references）
├── wechat-content-analysis/     # 公众号后台数据分析与复盘 Skill
├── aihot/                       # 联动热点 Skill（Virxact / KKKKhazix）
└── last30days/                  # 联动社区讨论 Skill（mvanhorn）
```

</details>

---

## 常用指令

安装后重启 Agent，直接说大白话即可（完整版见 [`CLIENT_PROMPT_CARD.md`](CLIENT_PROMPT_CARD.md)）：

| 场景 | 直接对 AI 说 |
| :--- | :--- |
| **找选题** | `今天选个题` |
| **写一篇** | `用 gzh-article-pipeline 写这篇：<URL>` |
| **老稿重写** | `帮我批改重写这篇：<旧稿/链接>` |
| **发小绿书** | `用 gzh-article-pipeline 发一篇小绿书：<主题>` |
| **数据复盘** | `分析一下我的公众号数据` |

<details>
<summary><strong>展开：命令行直跑脚本（离线质检 / 皮肤提取 / 后台拉数）</strong></summary>

```bash
# 9 项离线质检与标题打分（支持 brief / tool_review / standard / deep）
python3 gzh-article-pipeline/scripts/validate_article.py --input article.html --title "标题" --profile standard

# 从任意公众号文章提取排版主题
python3 gzh-article-pipeline/scripts/learn_theme.py --url "<公众号文章URL>" --name custom

# 拉取后台最近 30 篇发表数据（需本机 Chrome 登录 mp.weixin.qq.com）
python3 wechat-content-analysis/scripts/pull_and_analyze_mp.py --limit 30
```

</details>

---

## 常见问题

- **没有 `AppID` / `AppSecret` 能用吗？** 能。选题、写稿、离线质检和排版都不需要微信凭据，只有直推草稿箱时需要。
- **会自动群发吗？** 不会。只推到草稿箱，由你手动确认发布。
- **密钥和账号数据安全吗？** 全部本地运行；`config.json`、`account_empirical_profile.json` 默认被 `.gitignore` 屏蔽。
- **怎么更新？** 重新运行安装命令即可，已有配置会被保留。

---

## 鸣谢

| 项目 | 作者 | 用途 |
| :--- | :--- | :--- |
| [aihot (`khazix-skills`)](https://github.com/KKKKhazix/khazix-skills) | Virxact (@KKKKhazix) | 24h 中文 AI 热点与日报（MIT） |
| [last30days](https://github.com/mvanhorn/last30days-skill) | mvanhorn | 近 30 天跨社区讨论聚合（MIT） |
| [lengyi-title](https://github.com/woyin2024/lengyi-title) | 冷逸（沃垠AI） | 标题分流与去空洞词库参考（MIT） |
| [ponyo-cover-anchor-system](https://github.com/lukaizj/ponyo-cover-anchor-system) | lukaizj | 高点击视觉锚点封面参考（MIT） |

---

## Star History

<a href="https://www.star-history.com/#lukaizj/gzh-article-pipeline&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=lukaizj/gzh-article-pipeline&type=Date&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=lukaizj/gzh-article-pipeline&type=Date" />
    <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=lukaizj/gzh-article-pipeline&type=Date" width="760" />
  </picture>
</a>

---

## 同作者开源 · AI 配图提示词库

写推文需要封面、海报、插画或写真配图灵感？欢迎顺手逛逛我的另一个开源项目 **[Prompt Gallery](https://github.com/lukaizj/prompt-gallery)** ![Stars](https://img.shields.io/github/stars/lukaizj/prompt-gallery?style=flat-square&color=c9a96e&labelColor=181614)：

- 收录 **27,035 条** AI 图像与可复制提示词（14 大类 / 100 小类，含海报设计、插画艺术、人像写真、产品电商、视频画风图鉴等）
- 即开即用的 **[在线画廊 ↗](https://image.qidianforge.com/)**（支持中英同义词检索、模型筛选、本地收藏与随机翻牌灵感抽签）

同时也在维护姐妹站 **[Video Prompt Hub](https://github.com/lukaizj/video-prompt-hub)** ![Stars](https://img.shields.io/github/stars/lukaizj/video-prompt-hub?style=flat-square&color=d2b483&labelColor=111110) — 收录 **6,279 条**带真实画面的 AI 视频提示词（覆盖 Seedance 2.5 / Veo 3.1 / Sora 2 / Kling 4.0 与 377 条 Muse 专区），**[在线体验 ↗](https://video.qidianforge.com/)**。

---

## 交流支持

MIT 协议开源，欢迎 [Issue](https://github.com/lukaizj/gzh-article-pipeline/issues) / PR 或点 [Star](https://github.com/lukaizj/gzh-article-pipeline)。

> **商务合作 / 赞助 / 代部署**：赞助位合作、AI 工具推广、1v1 环境代部署或流程定制，请加主理人微信并备注 **`合作`**（非诚勿扰）。

<table>
  <tr>
    <th align="center" width="50%">公众号：奇点造物所</th>
    <th align="center" width="50%">主理人微信（备注 <code>开源</code> 或 <code>部署</code>）</th>
  </tr>
  <tr>
    <td align="center"><img src="assets/mp-qidian-card.png" width="180" alt="微信搜一搜：奇点造物所" /></td>
    <td align="center"><img src="assets/wechat-card.png" width="180" alt="微信搜一搜：lukai391424" /></td>
  </tr>
</table>

<details open>
<summary><strong>微信交流群与赞赏支持</strong></summary>

| AI 好用工具交流群（1 群） | AI 交流群（2 群） | 赞赏支持 |
| :---: | :---: | :---: |
| <img src="assets/wechat-group-0105.jpg" width="140" alt="奇点造物所 AI 好用工具交流群 1 群" style="border-radius: 8px;" /> | <img src="assets/wechat-group-2-0107.png" width="140" alt="奇点造物所 AI 交流群 2 群" style="border-radius: 8px;" /> | <img src="assets/sponsor.png" width="140" alt="微信赞赏支持" style="border-radius: 8px;" /> |
| **1 群（若满/过期请扫 2 群）** | **2 群（失效请备注 <code>开源</code> 拉群）** | **觉得省时，请作者喝杯冰美式** |

</details>
