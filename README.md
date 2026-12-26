# GZH Article Pipeline

<p align="center">
  <strong>简体中文</strong> • <a href="README.en.md">English</a>
</p>

<p align="center">
  <img src="assets/hero-banner.jpg" alt="GZH Article Pipeline Banner" width="760" style="border-radius: 8px;" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square" alt="License: MIT" /></a>
  <a href="https://github.com/openai/codex"><img src="https://img.shields.io/badge/Codex-Skill-green.svg?style=flat-square" alt="Codex Skill" /></a>
  <a href="https://deepmind.google"><img src="https://img.shields.io/badge/Google-Antigravity-orange.svg?style=flat-square" alt="Google Antigravity" /></a>
  <a href="https://docs.anthropic.com/en/docs/claude-code"><img src="https://img.shields.io/badge/Claude%20Code-Skill-7C3AED.svg?style=flat-square" alt="Claude Code Skill" /></a>
  <a href="https://mp.weixin.qq.com"><img src="https://img.shields.io/badge/WeChat-Official%20Account%20API-07C160.svg?style=flat-square" alt="WeChat Official Account API" /></a>
  <a href="https://github.com/lukaizj/gzh-article-pipeline/stargazers"><img src="https://img.shields.io/github/stars/lukaizj/gzh-article-pipeline?style=flat-square&logo=github&label=Stars" alt="GitHub Stars" /></a>
  <a href="https://linux.do"><img src="https://img.shields.io/badge/LINUX%20DO-%E5%BC%80%E6%BA%90%E7%A4%BE%E5%8C%BA-F5B041.svg?style=flat-square" alt="LINUX DO" /></a>
</p>

<p align="center">
  <b>一句话让 Claude Code / Codex / Antigravity 帮你选题、写稿、做封面、排版质检，并把文章推到微信公众号草稿箱。</b><br>
  <sub>基于「奇点造物所」近 200 篇长图文与小绿书实操数据打磨 · 真实草稿箱成稿 · 只推草稿，不自动群发</sub>
</p>

<p align="center">
  <a href="#安装配置-installation">一键安装</a> •
  <a href="#真实效果-showcase">真实效果</a> •
  <a href="#核心能力-features">核心能力</a> •
  <a href="#快速上手-quick-start">快速上手</a> •
  <a href="#常见问题-faq">常见问题</a> •
  <a href="#交流支持-contact">交流支持</a>
</p>

**一键安装（macOS / Linux）：**

```bash
curl -fsSL https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.sh | bash
```

**Windows（PowerShell）：**

```powershell
irm https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.ps1 | iex
```

安装后重启 Agent，对它说 `今天选个题`，或 `用 gzh-article-pipeline 写这篇：<URL>`。也可以用 `npx skills add lukaizj/gzh-article-pipeline` 按需挑选 Skill。详细选项与微信凭据配置见 [安装配置](#安装配置-installation)。

> 如果这个项目帮你省了时间，欢迎点个 [Star](https://github.com/lukaizj/gzh-article-pipeline) ⭐，让更多公众号作者看到它。

---

## 真实效果 (Showcase)

流水线直接生成并推送至公众号后台的**真实草稿箱成稿**（非概念图，仅存草稿箱不擅自群发）：

<p align="center">
  <img src="assets/showcase-draftbox.jpg" alt="微信公众号真实草稿箱成稿展示" width="760" style="border-radius: 8px; border: 1px solid #e5e7eb;" />
</p>

**高张力 `21:9` 防撞脸封面实战对比（暗调实机面板风 × 浅冷界面红圈风 × 斜切撞色真机风）：**

<p align="center">
  <img src="assets/showcase-covers-v2.jpg" alt="一文一风格高张力21:9封面实战展示" width="760" style="border-radius: 8px; border: 1px solid #e5e7eb;" />
</p>

---

## 核心能力 (Features)

- **选题**：联动 24 小时热点、近 30 天社区讨论和 **X 平台热门原贴**，挑出 6～8 个带切角的选题，不用对着空白页发呆。
- **写稿与标题**：支持 5 维差异化自然拟题和「老稿毒舌审稿重写（模式 E）」，去掉方括号模板和 AI 味。
- **封面与配图**：生成高对比 `21:9` 公众号封面（含暗调实机面板风 / 官方原帧直出）和小绿书 `3:4` 图文卡片。
- **排版质检**：微信兼容排版、9 项离线质检，内置禁副业网赚 / 反 AI 内容检测三铁律 / 防 Prompt 注入隔离，通过后直推草稿箱（不自动群发）。
- **复盘与改写**：拉取公众号后台数据看哪篇爆了、为什么爆；一篇文章还能改写成小红书图文和抖音口播稿。

<details>
<summary><strong>展开完整能力清单（9 项，含实现细节）</strong></summary>

- **多轨智能选题 & `aihot × last30days × X 热门原贴` 三引擎（6～8 个跨风格方案）**：支持「自主规划 / 链接直写 / 全网热搜交叉挑小绿书 / 一稿多平台改写 / 老稿审改重写（模式 E）」；AI 热点强制联动 `aihot` 抓 24 小时首发脉络、`last30days` 挖 30 天社区真吐槽与 **X 站内高互动原贴**，按 **`2h 突发 / 24h 发酵 / 7d 长尾`** 三档时间窗输出 **6～8 个带切角标签与转发归因**的选题，写前先过大纲确认门禁；
- **老稿 / 翻车文毒舌审稿与重写（模式 E）**：贴入旧稿或链接即可走 **`Critique → Fix → Rewrite` 三步主编审改流**（6 维 100 分诊断 + 分级硬伤 + 原句改写处方 + 直接交付重写成稿与「发布前核对」）。
- **5 维差异化自然拟题 & 体裁首屏动作**：从直接收益、痛点解决、信息差/反差、具体场景、收藏指南 5 个切面出 **5～6 个 `<= 26` 字候选**（彻底戒掉方括号拼接模板），并按工具 / 教程 / 观点 / 盘点卡死首屏动作与 `validate_article.py` 门禁（`< 75` 分打回，贴图 `<= 20` 字）。
- **反 AI 检测三铁律 & 安全风控升级**：内置禁副业/网赚/赚钱指导（推荐封杀红线）、反微信「可能为 AI 生成内容」检测三铁律（禁套皮连发、必有真实在场证据、AI 图开启声明提示）以及防外部素材 Prompt 注入隔离。
- **「关我啥事」小白翻译铁律 & 双轮去 AI 味保真复核**：前沿科技/硬核工具新闻禁止写成机器说明书（参数占 `<= 20%`，**`>= 80%` 篇幅直面普通人的钱包、手机体验、出行安全与深远意义**）；成稿前独立跑一轮去 AI 味口语化并逐项反核一手数据不篡改，保留 `01/02/03` 橄榄手记手机节奏与 `meme_card()` 后台实拍梗图。
- **防剧透短段 & 9 项离线质检**：前 250 字不提前抖出工具名保完读率，锁定 `950~1300` 纯汉字与 2–3 行短段；`validate_article.py` 覆盖标题+正文全链路扫描（含 `--profile brief/tool_review/standard/deep` 四档字数与风格模式），自动清除图片 `alt` 复制重影。
- **微信兼容性自动清洗 & 对标排版皮肤学习 (`learn_theme.py`)**：`olive_journal_template.py` 在 `<span leaf="">` 封装时默认自动完成 **中英文/数字呼吸空格（保护 URL 与代码块）、`</strong>` 结尾标点外移、误写外链自动转底部脚注、以及微信夜间模式 `data-darkmode-*` 属性注入**；看到对标账号排版好看，可用 `learn_theme.py` 一键提取其正文配色与字号间距生成可切换主题预设。
- **一稿多平台真改 & 原创度门控 (`multiplatform_rewrite` + `check_rewrite_similarity.py`)**：支持把已写好的公众号文章按平台语境重构为**小红书图文笔记（`600~1000` 字）**与**抖音口播分镜稿**（不覆盖原稿，非同义替换洗稿），并通过 `4-gram` / 序列相似度脚本卡死 `<= 0.60` 防平台判重限流。
- **4 大视觉锚点 × 商业海报高张力封面公式 & 5 维缩略图诊断（`429` 自动容灾）**：先卡死 **「冲突 / 巨型数字 / 红圈截图与数据面板 / 情绪」** 单一停眼焦点，再注入 **`0.05` 高点击成品海报公式**（`-3°` 倾斜超粗主标 + 笔刷角标/高亮条与两侧辐射强调线 `\ | /` + 手绘感红/黄圈箭头 + `>= 7:1` 反差），并严格限制 `#FAF6EE` 暖纸仅用于 `>= 3` 个大牌 Logo 聚合，彻底消灭“千篇一律暖纸黄条”和“素面灰弹窗”惯性；API 遇 `429` 自动接管 Chrome 网页端原图直出。
- **小绿书 `3:4` 4K 引擎 & 「一鱼两吃」要点卡片**：摒弃缩略图发虚的细字海报，采用 **「一图一要点：大号结论标题 + 一句白话解释 + 底部 3 枚原文事实标签」** 或真实对比实图（拆结构、不复制画面）；`upload_newspic.py` 自动调本机 Chrome 网页编辑器保存过水激活完整 `cdn_3_4_url`。
- **免密钥后台复盘与「爆发倍率」黑马识别**：无需 `appid`/`appsecret`，直接复用 Chrome 登录态拉取完读率、推荐流占比、流量主 `eCPM` 与**相对账号常态基线（`max(中位数, 35%×均值)`）的爆发倍率（`>= 5×` 黑马标尺）**，回写经验库校准下期选题。

</details>

<details>
<summary><strong>展开查看：闭环架构图、4 大模块图解与 180 篇实证规则</strong></summary>

<br>

```text
[自动挖题 / 给定链接]
       │
       ▼
[21:9 封面 (API + 429网页接管)] ➔ [千字内联排版 + 9项离线质检] ➔ [upload_to_wechat 推草稿箱]
       ▲                                                                            │
       └────────── [经验库 JSON] ◄────── [pull_and_analyze_mp 免密钥复盘] ◄─────────┘
```

<p align="center">
  <img src="assets/workflow-architecture.jpg" alt="工作流总览" width="680" style="border-radius: 6px;" />
</p>

| 选品核验与标题评分 | `21:9` 封面与 `429` 容灾 |
| :---: | :---: |
| <img src="assets/01-topic-gate.jpg" width="340" alt="选品核验与标题评分" style="border-radius: 6px;" /> | <img src="assets/02-visual-429.jpg" width="340" alt="21:9封面与429容灾" style="border-radius: 6px;" /> |
| **短段排版与 9 项离线质检** | **免密钥直连后台数据复盘** |
| <img src="assets/03-quality-validator.jpg" width="340" alt="短段排版与9项离线质检" style="border-radius: 6px;" /> | <img src="assets/04-closed-loop-review.jpg" width="340" alt="免密钥直连后台数据复盘" style="border-radius: 6px;" /> |

> 图 02 中的“Web Pro 自动接管”即复用本机已登录 Chrome 的 Gemini 网页版会话。

**近 200 篇后台数据沉淀的 4 条关键规律：**
1. **三道递进闸门**：算法依次卡「`0~30m` 公域 CTR ➔ `30~120m` 完读率 ➔ `2~24h` 分享率」，前一关未过直接熔断。
2. **高分享 ≠ 能进推荐流**：实测某篇 2,600 字路由器教程分享率高达 `25.96%`，但因门槛词 + 过长导致“收藏吃灰”中途跳出（完读 `< 20%`），推荐流仍为 `0.0%`——这是死卡千字短段的原因。
3. **双高 eCPM × CTR**：优先办公、金融、知识类高单价题材，用零门槛痛点动作做标题外层包装。
4. **小绿书天然高完读与严禁同日撞车**：实测同题内容贴图版在公域池完读率可达长图文版的 2.5 倍（`84.9%` vs `33.6%`），但同天早发长文、下午又发同题贴图极易造成粉丝审美疲劳直接冷场；贴图必须独立走多平台热搜选品并错峰 `16:00~18:00` 发。

</details>

---

## 快速上手 (Quick Start)

| 场景 | 对 AI 说 / 终端命令 | 说明 |
| :--- | :--- | :--- |
| **找选题** | `今天选个题` | 联动 `aihot × last30days × X 热门原贴` 输出 6～8 个跨风格、含三档时间窗的选题 |
| **老稿审改重写** | `帮我批改重写这篇：<旧稿/链接>` | 走模式 E：`Critique → Fix → Rewrite` 三步审改并交付成稿 |
| **热搜挑贴图** | `帮我从全网热搜交叉挑 5 个适合做贴图的高点击选题` | 联网交叉核验热榜，过滤风控后按编号秒选 |
| **写一篇** | `用 gzh-article-pipeline 写这篇：<URL>` | 验活、写稿、配图、9 项质检并推草稿箱 |
| **发小绿书** | `用 gzh-article-pipeline 发一篇小绿书：<主题>` | 4K 真图实证 + 高反差封面、`<= 20` 字标题、Chrome 过水激活 `cdn_3_4_url` |
| **离线质检** | `python3 gzh-article-pipeline/scripts/validate_article.py --input article.html --title "标题" --profile tool_review` | 零密钥直接输出 9 项质检与标题评分（支持 `brief` / `tool_review` / `standard` / `deep`） |
| **提取排版主题** | `python3 gzh-article-pipeline/scripts/learn_theme.py --url "<公众号文章URL>" --name custom` | 提取任意公众号正文配色、字号、行高与强调样式供 `load_theme()` 切换 |
| **一稿多平台改写** | `把这篇公众号文章改写成小红书图文和抖音口播稿` | 按平台重构开头与口语节奏并用 `check_rewrite_similarity.py` 检查防判重 |
| **后台复盘** | `python3 wechat-content-analysis/scripts/pull_and_analyze_mp.py --limit 30` | 本机 Chrome 登录 `mp.weixin.qq.com` 即可出数 |

> 📌 **目录路径提醒**：本仓库外层打包了 `gzh-article-pipeline`、`wechat-content-analysis`、`aihot`、`last30days` 四个子技能目录；主脚本 **`validate_article.py` 与 `SKILL.md` 均位于二层 `gzh-article-pipeline/` 目录内**（完整路径：`gzh-article-pipeline/scripts/validate_article.py`），切勿仅在最外层根目录寻找 `scripts/`。不会记参数？直接复制 [`CLIENT_PROMPT_CARD.md`](CLIENT_PROMPT_CARD.md) 里的 6 组大白话指令发给助手即可。

---

## 安装配置 (Installation)

**第一步：一键安装 Skill**

macOS / Linux：

```bash
curl -fsSL https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.sh | bash
```

Windows（PowerShell）：

```powershell
irm https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.ps1 | iex
```

脚本会把四个子技能（`gzh-article-pipeline`、`wechat-content-analysis`、`aihot`、`last30days`）安装到 Codex、Claude Code 和 Antigravity 的 skills 目录，并安装 Python 依赖。已有同名目录会先自动备份；重复运行同一条命令即可更新。

只想装到某一个 Agent，或者不想自动装依赖：

```bash
curl -fsSL https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.sh | bash -s -- --agent codex
bash install.sh --agent claude --no-deps   # 已克隆仓库时
```

也可以用 Skills CLI 按需挑选，或直接让 AI 助手帮你安装：

```bash
npx skills add lukaizj/gzh-article-pipeline
```

```text
请帮我安装这个 skill：https://github.com/lukaizj/gzh-article-pipeline
```

**第二步：开通微信开发者凭据（首次推草稿箱必做；仅跑离线质检 / 后台数据分析可跳过）**

在使用全自动推草稿箱之前，需要先到微信官方后台开通以下 3 项配置（**小白按顺序点即可，约 3 分钟**）：

1. 登录 [微信开发者平台](https://developers.weixin.qq.com/platform)（管理员微信扫码），点击左侧 **「我的业务」➔ 选择你的「公众号」➔「开发密钥 / 基础信息」**；
2. 获取 **`AppID`（开发者 ID）** 与 **`AppSecret`（开发者密钥）**（若从未生成或忘记，点击“生成/重置”，该密钥仅展示一次请妥善保存）；
3. 添加 **API IP 白名单**：把你运行脚本的电脑公网 IP 填进白名单（本机终端运行 `curl ifconfig.me` 或让 AI 助手跑一次 `python3 scripts/check_setup.py` 会直接查出你的公网 IP；不填或换网后会触发 `40164` 报错）；
   > 📖 不懂如何开通与配置？可直接对照微信官方 [公众号开发接入指南](https://developers.weixin.qq.com/doc/subscription/guide/dev/) 与 [获取凭据及 IP 白名单说明](https://developers.weixin.qq.com/doc/subscription/api/base/api_getaccesstoken.html)。
4. 安装依赖并写入密钥：运行 `pip3 install -r requirements.txt`，然后把 [`config.example.json`](gzh-article-pipeline/references/config.example.json) 复制为同目录下的 `config.json`（或**首次使用直接让 AI 运行 `SKILL.md` 里的配置引导**，自动帮你生成并写入 `appid`、`appsecret` 与你的公众号名称 `default_author`；如需文末自动附带自己的公众号名片，可一并填写 `mp_profile`；未填则自动跳过，不会插入他人名片；也支持环境变量 `WECHAT_APPID` / `WECHAT_APPSECRET`）。

<details>
<summary><strong>手动安装、多平台路径、运行门槛与目录结构</strong></summary>

**1. 分级使用门槛**
- **零配置**：`Python 3.9+` 即可运行 `validate_article.py` 离线质检与 `olive_journal_template.py` 排版。
- **推草稿箱**：需完成上方「微信开发者平台 AppID / 密钥 / IP 白名单」配置并安装 `pip3 install -r requirements.txt`（`requests`, `Pillow`）。
- **免密钥复盘 & 429 网页接管**：需 **Google Chrome**（保持登录 `mp.weixin.qq.com` / `gemini.google.com`）。
  - **macOS**：原生 AppleScript 直接控制已登录的 Chrome，零额外依赖。
  - **Windows**：依赖 `playwright`（`pip install playwright`）。推荐以调试模式启动 Chrome 以复用登录态：`chrome.exe --remote-debugging-port=9222 --user-data-dir="<专用配置目录>"`；未开启调试端口时桥接会自动使用独立持久配置目录，首次需手动登录。详见 `gzh-article-pipeline/scripts/chrome_bridge.py`。

**2. 克隆后安装 / 手动安装**
```bash
git clone https://github.com/lukaizj/gzh-article-pipeline.git
cd gzh-article-pipeline
bash install.sh                    # 全部 Agent；只装一个用 --agent codex|claude|antigravity
# Windows PowerShell: .\install.ps1 -Agent codex（若被执行策略拦截，改用 powershell -ExecutionPolicy Bypass -File .\install.ps1 -Agent codex）
```

不想用脚本时，也可以手动复制四个子技能目录：

```bash
SKILLS_DIR="${CODEX_HOME:-$HOME/.codex}/skills"   # Claude Code 用 ~/.claude/skills；Antigravity 用 ~/.gemini/config/skills
mkdir -p "$SKILLS_DIR"
cp -R gzh-article-pipeline wechat-content-analysis aihot last30days "$SKILLS_DIR/"
pip3 install -r requirements.txt
```

**3. 仓库结构（开箱即用联动全家桶）**
```text
gzh-article-pipeline/
├── install.sh / install.ps1                  # macOS/Linux 与 Windows 一键安装
├── CLIENT_PROMPT_CARD.md                     # 日常大白话指令卡（中/英）
├── requirements.txt                          # requests / Pillow
├── gzh-article-pipeline/                     # 全流程主 Skill
│   ├── SKILL.md
│   ├── scripts/                              # check_setup / upload_to_wechat / upload_newspic / validate_article / learn_theme / check_rewrite_similarity / gemini_web_bridge
│   └── references/                           # topic_selection / writing_playbook / visual_system / multiplatform_rewrite / olive_journal_template
├── wechat-content-analysis/                  # 独立公众号后台复盘与爆发倍率分析 Skill
├── aihot/                                    # 联动热点 Skill：AIHOT 中文 24h AI 热点与日报 (MIT · Virxact / KKKKhazix)
└── last30days/                               # 联动社区 Skill：近 30 天 HN/Reddit/V2EX/GitHub 讨论引擎 (MIT · mvanhorn/last30days-skill，需 Python 3.12+)
```

</details>

---

## 鸣谢与联动 Skill (Acknowledgements)

本仓库打包了两个用于**“24 小时一手 AI 热点 × 30 天社区真讨论”**交叉选题的联动开源 Skill。**这两个 Skill 均非本仓库作者编写**，仓库内保留了原作者的原始代码与 MIT 开源协议，特此致谢并附上原项目链接：

- **`aihot`**：由 **[Virxact (@KKKKhazix)](https://github.com/KKKKhazix/khazix-skills)** 创作开源 —— 实时追踪 AIHOT 中文 AI 资讯、热点脉络与日报。
  - 原仓库地址：<https://github.com/KKKKhazix/khazix-skills>（对应 [AIHOT 项目](https://github.com/KKKKhazix/AIHOT) · [aihot.news](https://aihot.news) · MIT License）
- **`last30days`**：由 **[mvanhorn](https://github.com/mvanhorn)** 创作开源 —— 跨 Hacker News、Reddit、YouTube、GitHub、V2EX、掘金等社区检索近 30 天真实讨论并按互动热度聚合评分。
  - 原仓库地址：<https://github.com/mvanhorn/last30days-skill>（MIT License）
- **`lengyi-title`**：由 **冷逸（沃垠AI）** 创作开源 —— 启发了本流水线的「冲阅读 vs 冲分享」标题范式分流、前 15 字独立成立校验、单钩子收字三刀与去空洞标题党口语词库设计。
  - 原仓库地址：<https://github.com/woyin2024/lengyi-title>（MIT License）
- **`ponyo-cover-anchor-system`**：高点击封面「信息密度 × 视觉锚点」生成系统 —— 启发了本流水线的 `0.05` 高张力成品海报渲染模板、斜向笔刷撞色条与辐射强调线、`>= 7:1` 缩略图反差阈值与 5 维快速救场诊断表。
  - 原仓库地址：<https://github.com/lukaizj/ponyo-cover-anchor-system>（MIT License）

---

## 常见问题 (FAQ)

**没有公众号 AppID / AppSecret，能用吗？**
能。选题、写稿、离线质检和排版都不需要微信凭据；只有把成稿推到草稿箱时，才需要按上方第二步配置。

**会自动群发吗？**
不会。流水线只把成稿推到公众号草稿箱，是否发布由你手动确认。

**Windows 能用吗？**
能，用上方 PowerShell 一键安装。涉及 Chrome 登录态的功能（后台复盘、图片容灾）依赖 Playwright 和本机 Chrome，安装脚本会一并装好 Python 依赖。

**我的密钥和账号数据安全吗？**
全部在本机运行。`config.json`、账号经验数据和 Token 缓存默认被 `.gitignore` 屏蔽，不会随仓库提交；请不要把真实密钥发到 Issue 或群聊里。

**怎么更新？**
重新运行一键安装命令即可。已有配置和账号数据会被保留，同名旧目录会先备份。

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

## 交流支持 (Contact)

本地运行，`.gitignore` 默认屏蔽 `config.json`、`account_empirical_profile.json` 与 Token 缓存；MIT 协议开源，欢迎 [Issue](https://github.com/lukaizj/gzh-article-pipeline/issues) / PR 或 [Star](https://github.com/lukaizj/gzh-article-pipeline) 支持。

<table>
  <tr>
    <th align="center" width="50%">公众号：奇点造物所</th>
    <th align="center" width="50%">主理人微信（备注 <code>开源</code> 或 <code>部署</code>）</th>
  </tr>
  <tr>
    <td align="center"><img src="assets/mp-qidian-card.png" width="260" alt="微信搜一搜：奇点造物所" /></td>
    <td align="center"><img src="assets/wechat-card.png" width="260" alt="微信搜一搜：lukai391424" /></td>
  </tr>
</table>

<details open>
<summary><strong>微信交流群与赞赏支持</strong></summary>

| AI 好用工具交流群 | 赞赏支持 |
| :---: | :---: |
| <img src="assets/wechat-group-1230.jpg" width="160" alt="奇点造物所 AI 好用工具交流群" style="border-radius: 8px;" /> | <img src="assets/sponsor.png" width="160" alt="微信赞赏支持" style="border-radius: 8px;" /> |
| **扫码入群（过期请加主理人微信备注 <code>开源</code> 拉群）** | **觉得省时，请作者喝杯冰美式** |

</details>
