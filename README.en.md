# GZH Article Pipeline

<p align="center">
  <a href="README.md">简体中文</a> • <strong>English</strong>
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
</p>

<p align="center">
  <b>One prompt in Claude Code / Codex / Antigravity: pick a topic, draft the article, design the cover, run QA, and push it to your WeChat Official Account draft box.</b><br>
  <sub>Refined from ~200 published posts on "奇点造物所" · Real draft-box output · Drafts only, never auto-published</sub>
</p>

<p align="center">
  <a href="#installation">Install</a> •
  <a href="#showcase">Showcase</a> •
  <a href="#features">Features</a> •
  <a href="#quick-start">Quick Start</a> •
  <a href="#faq">FAQ</a> •
  <a href="#contact">Contact</a> •
  <a href="https://qidianforge.com/">Qidian Forge Hub ↗</a>
</p>

**One-click install (macOS / Linux):**

```bash
curl -fsSL https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.sh | bash
```

**Windows (PowerShell):**

```powershell
irm https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.ps1 | iex
```

Then restart your agent and ask it to pick today's topics, or say `Use gzh-article-pipeline to write: <URL>`. You can also install individual skills with `npx skills add lukaizj/gzh-article-pipeline`. See [Installation](#installation) for options and WeChat credential setup.

> If this project saves you time, a [Star](https://github.com/lukaizj/gzh-article-pipeline) ⭐ helps more WeChat creators find it.

---

## Showcase

Real articles generated end-to-end by this pipeline and pushed into the WeChat MP **Draft Box** (live screenshot, draft-only—never auto-published):

<p align="center">
  <img src="assets/showcase-draftbox.jpg" alt="Real WeChat Official Account Draft Box Output" width="760" style="border-radius: 8px; border: 1px solid #e5e7eb;" />
</p>

**High-Contrast `21:9` Anti-Fatigue Cover Showcase (Dark Result Panel × Cool Red-Circle UI × Diagonal Smartphone Slash):**

<p align="center">
  <img src="assets/showcase-covers-v2.jpg" alt="Three Distinct High-Impact 21:9 WeChat Covers" width="760" style="border-radius: 8px; border: 1px solid #e5e7eb;" />
</p>

---

## Features

- **Topic picking**: 6–8 angled ideas mined from 24h hot news and 30 days of community discussion, so you never start from a blank page.
- **Writing & titles**: turns hard tech into language regular readers care about, with 6 title candidates, automatic QA, and de-AI rewriting.
- **Covers & visuals**: high-contrast `21:9` WeChat covers and `3:4` Little Green Book (`newspic`) cards.
- **Layout & QA**: WeChat-compatible formatting and 9-point offline checks, then straight into the draft box (never auto-published).
- **Analytics & repurposing**: see which posts broke out and why, and rewrite one article for Xiaohongshu or Douyin.

<details>
<summary><strong>Full feature list (9 items, with implementation details)</strong></summary>

- **3-Mode Topic Engine (`aihot × last30days`, 6–8 Diverse Picks)**: Supports Auto-Mining, URL-to-Draft, and Cross-Platform Hot-Search Selection for `newspic`. Crosses live `aihot` 24h AI news with `last30days` 30-day community discussions, categorizes picks across `2h / 24h / 7d` windows with rhetorical angles and share rationale, and enforces a pre-draft **Title → Outline Confirm** gate.
- **Human-Voice Title Engine (6 Candidates + Front-15 Gate)**: Chooses title paradigms by goal (**Read Reach vs. Share/Follow**), delivers **6 `<= 26` char candidates** (with diagnosis when polishing old titles), enforces standalone punch in the **first 15 characters**, single-hook compression, and flags rhetorical Q&A clichés or empty clickbait words in `validate_article.py` (`< 75/100` rejected; `<= 20` chars for `newspic`).
- **"Why Should Regular People Care?" Guardrail & Dual-Pass De-AI Fidelity Check**: Prevents tech/hardware news from reading like a machinery manual (`<= 20%` engineering specs, **`>= 80%` focused on everyday wallet, mobile, travel & long-term human impact**). Runs an independent de-AI colloquial pass strictly cross-checked against primary facts, paired with Olive Journal mobile formatting and `meme_card()` reaction stickers.
- **Anti-Spoiler Flow & 9-Point QA**: Holds repo names/links out of the first 250 chars to protect completion rates, enforces short paragraphs (`--profile brief/tool_review/standard/deep`), strips duplicate `alt` captions, and scans titles + body in `validate_article.py`.
- **WeChat Compatibility Auto-Cleaner & Style Theme Extractor (`learn_theme.py`)**: During `<span leaf="">` wrapping, `olive_journal_template.py` automatically fixes **CJK–Latin/digit spacing (preserving URLs & code blocks), trailing punctuation inside `</strong>`, stray external `<a>` tags converted to numbered footnotes, and `data-darkmode-*` attributes for WeChat Dark Mode**. Use `learn_theme.py` to extract inline typography & accent tokens from any public WeChat article URL into reusable presets.
- **Multi-Platform Rewrite & Anti-Duplicate Gate (`multiplatform_rewrite` + `check_rewrite_similarity.py`)**: Rewrites a finished WeChat article from scratch into **Xiaohongshu graphic notes (`600–1000` chars)** and **Douyin oral scripts** (restructuring hooks & pacing instead of synonym-swapping), checked via `4-gram` & sequence similarity (`<= 0.60`).
- **4 Visual Anchor Archetypes × Commercial Poster Prompt Formulas & 5-Point Thumbnail Critique (`429` Failover)**: Enforces a pre-layout **Conflict / Giant-Number / Red-Circle UI & Data Panel / Emotion** anchor gate paired with battle-tested `0.05` poster prompt formulas (`-3°` slanted heavy type + paint-brush accent tags/stripes with radiating burst ticks + hand-drawn chalk/red marker ovals + `>= 7:1` thumbnail contrast), restricting cream `#FAF6EE` paper strictly to `>= 3`-logo bundles and eliminating dull muted UI boxes—plus seamless Chrome Gemini Web failover on API `429` limits.
- **`3:4` 4K `newspic` Engine & Article-to-Card Repurposing**: Enforces **"one takeaway per card" (bold conclusion headline + plain sentence + 3 factual source tags at the bottom)** and structure-only remixing without copying visuals; `upload_newspic.py` auto-triggers Chrome Web Editor draft-save to activate uncropped `cdn_3_4_url`.
- **Keyless Analytics & Burst Multiplier Scoring**: No `appid`/`appsecret` needed—`pull_and_analyze_mp.py` reuses your signed-in Chrome session to pull completion, recommendation splits, Ad RPM (`eCPM`), and per-post **burst multiplier (`reads ÷ baseline max(median, 35% × mean)`, `>= 5×` breakout threshold)**.

</details>

<details>
<summary><strong>Expand: Architecture Diagrams, Module Breakdown & Empirical Insights (~180 Articles)</strong></summary>

<br>

```text
[Auto Topic Mining / URL]
           │
           ▼
[21:9 Cover (API + 429 Web Failover)] ➔ [Inline HTML + 9-Point QA] ➔ [upload_to_wechat Draft Box]
           ▲                                                                       │
           └────── [Empirical JSON] ◄──── [pull_and_analyze_mp Keyless] ◄──────────┘
```

<p align="center">
  <img src="assets/workflow-architecture.jpg" alt="Workflow Architecture" width="680" style="border-radius: 6px;" />
</p>

| Topic Gate & Title Scoring | `21:9` Cover & `429` Failover |
| :---: | :---: |
| <img src="assets/01-topic-gate.jpg" width="340" alt="Topic Gate & Title Scoring" style="border-radius: 6px;" /> | <img src="assets/02-visual-429.jpg" width="340" alt="21:9 Cover & 429 Failover" style="border-radius: 6px;" /> |
| **Short-Rhythm Copy & 9-Point QA** | **Keyless Local Backend Analytics** |
| <img src="assets/03-quality-validator.jpg" width="340" alt="Short-Rhythm Copy & 9-Point QA" style="border-radius: 6px;" /> | <img src="assets/04-closed-loop-review.jpg" width="340" alt="Keyless Local Backend Analytics" style="border-radius: 6px;" /> |

> Note: "Web Pro 自动接管" in diagram 02 refers to failing over to your signed-in Chrome Gemini Web session on macOS.

**4 Empirical Rules from ~200 Published Posts:**
1. **Sequential Gate Funnel**: WeChat algorithms evaluate `0–30m` public CTR ➔ `30–120m` completion rate ➔ `2–24h` share rate in strict order.
2. **High Shares ≠ Distribution**: A 2,600-char router guide hit a `25.96%` share rate but `0.0%` recommendation traffic because jargon hurt CTR and length tanked completion (`< 20%`).
3. **Dual-High eCPM × CTR**: Prioritize high-RPM verticals (office, finance, knowledge) wrapped in everyday, zero-jargon action hooks.
4. **High `newspic` Completion & No Same-Day Collisions**: Controlled side-by-side tests show `newspic` cards achieve up to 2.5× higher completion (`84.9%` vs `33.6%`) than long-form posts on the same topic, while repeating the same topic on the same day kills clicks. Always run independent hot-search topics for `16:00–18:00` `newspic` posts.

</details>

---

## Quick Start

| Use Case | Prompt / CLI Command | What It Does |
| :--- | :--- | :--- |
| **Ideation** | `Pick WeChat article topics for today` | Crosses `aihot × last30days` for 6–8 diverse picks with 2h/24h/7d windows |
| **Hot-Search `newspic`** | `Cross-search trending topics and pick 5 high-CTR newspic ideas` | Fetches multi-platform live trends, filters risks, outputs numbered picks |
| **URL to Draft** | `Use gzh-article-pipeline to write: <URL>` | Verifies repo, drafts, illustrates, runs QA, pushes draft |
| **Little Green Book** | `Use gzh-article-pipeline to create a newspic post: <topic>` | Real-evidence 4K `3:4` high-CTR cover, `<= 20` char title, Chrome `cdn_3_4_url` check |
| **Offline QA** | `python3 gzh-article-pipeline/scripts/validate_article.py --input article.html --title "Title" --profile tool_review` | Zero-key 9-point check & title scoring (`brief` / `tool_review` / `standard` / `deep`) |
| **Learn Theme** | `python3 gzh-article-pipeline/scripts/learn_theme.py --url "<WeChat URL>" --name custom` | Extracts body colors, typography & accents into reusable theme presets |
| **Multi-Platform** | `Rewrite this WeChat post for Xiaohongshu notes & Douyin oral script` | Rebuilds hook & structure per platform and verifies similarity (`<= 0.60`) |
| **Analytics** | `python3 wechat-content-analysis/scripts/pull_and_analyze_mp.py --limit 30` | Pulls traffic split from signed-in Chrome `mp.weixin.qq.com` |

> 📌 **Path Note**: This repository bundles four sibling skill folders (`gzh-article-pipeline/`, `wechat-content-analysis/`, `aihot/`, `last30days/`). **`SKILL.md` and `scripts/validate_article.py` live inside the `gzh-article-pipeline/` subfolder** (`gzh-article-pipeline/scripts/validate_article.py`), not at the top-level root. Prefer copy-paste prompts? See [`CLIENT_PROMPT_CARD.en.md`](CLIENT_PROMPT_CARD.en.md) ([中文版](CLIENT_PROMPT_CARD.md)).

---

## Installation

**Step 1: One-click install**

macOS / Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.sh | bash
```

Windows (PowerShell):

```powershell
irm https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.ps1 | iex
```

The installer places all four bundled skills (`gzh-article-pipeline`, `wechat-content-analysis`, `aihot`, `last30days`) into the Codex, Claude Code and Antigravity skills folders and installs the Python dependencies. Existing folders with the same name are backed up first, and re-running the same command updates the install.

Install for one agent only, or skip the Python dependencies:

```bash
curl -fsSL https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.sh | bash -s -- --agent codex
bash install.sh --agent claude --no-deps   # from a cloned checkout
```

You can also pick individual skills with the Skills CLI, or ask your AI assistant to install it:

```bash
npx skills add lukaizj/gzh-article-pipeline
```

```text
Please install this skill for me: https://github.com/lukaizj/gzh-article-pipeline
```

**Step 2: Configure WeChat Developer Credentials (required for pushing drafts; optional for offline QA / Chrome analytics)**

Before using automated draft publishing, open the official WeChat backend to enable these 3 settings (~3 minutes):

1. Sign in to the [WeChat Developer Platform](https://developers.weixin.qq.com/platform) with your Official Account admin WeChat, then open **My Business (我的业务) ➔ Official Account ➔ Basic Info / Developer Key (开发密钥)**;
2. Copy your **`AppID`** and generate/copy your **`AppSecret`** (shown once upon reset—store it safely);
3. Add your machine's public IP to the **API IP Whitelist** (run `curl ifconfig.me` in terminal to check; missing/changed IPs trigger error `40164`);
   > 📖 New to WeChat Official Account setup? See the official [WeChat Official Account Dev Guide](https://developers.weixin.qq.com/doc/subscription/guide/dev/) and [Access Token & IP Whitelist Docs](https://developers.weixin.qq.com/doc/subscription/api/base/api_getaccesstoken.html).
4. Install dependencies (`pip3 install -r requirements.txt`), copy [`config.example.json`](gzh-article-pipeline/references/config.example.json) to `config.json`, and fill in your `appid`, `appsecret`, and `default_author` (optionally add your own `mp_profile` if you want your WeChat Official Account profile card auto-appended; otherwise skipped safely—or export `WECHAT_APPID` / `WECHAT_APPSECRET`).

<details>
<summary><strong>Manual Install, Multi-Agent Paths, Tiered Requirements & Repo Tree</strong></summary>

**1. Tiered Prerequisites**
- **Zero-Config**: `Python 3.9+` runs `validate_article.py` & `olive_journal_template.py`.
- **Draft Push**: Complete Step 2 above (`AppID`, `AppSecret`, IP whitelist) + `pip3 install -r requirements.txt` (`requests`, `Pillow`).
- **Keyless Analytics & `429` Web Failover**: **Google Chrome** (signed into `mp.weixin.qq.com` / `gemini.google.com`).
  - **macOS**: native AppleScript, zero extra dependencies.
  - **Windows**: requires `pip install playwright`. Start Chrome with `--remote-debugging-port=9222 --user-data-dir="<dedicated-profile>"` to reuse your login; otherwise a dedicated persistent profile is used (first-run login required). See `gzh-article-pipeline/scripts/chrome_bridge.py`.

**2. Install from a Clone / Manual Install**
```bash
git clone https://github.com/lukaizj/gzh-article-pipeline.git
cd gzh-article-pipeline
bash install.sh                    # all agents; or --agent codex|claude|antigravity
# Windows PowerShell: .\install.ps1 -Agent codex (if execution policy blocks it: powershell -ExecutionPolicy Bypass -File .\install.ps1 -Agent codex)
```

Prefer not to use the script? Copy the four skill folders manually:

```bash
SKILLS_DIR="${CODEX_HOME:-$HOME/.codex}/skills"   # Claude Code: ~/.claude/skills | Antigravity: ~/.gemini/config/skills
mkdir -p "$SKILLS_DIR"
cp -R gzh-article-pipeline wechat-content-analysis aihot last30days "$SKILLS_DIR/"
pip3 install -r requirements.txt
```

**3. Repository Tree (All Linked Skills Bundled)**
```text
gzh-article-pipeline/
├── install.sh / install.ps1                  # One-click installers (macOS/Linux, Windows)
├── CLIENT_PROMPT_CARD(.en).md                # Natural-language prompt cards
├── requirements.txt                          # requests / Pillow
├── gzh-article-pipeline/                     # Full end-to-end publishing skill
│   ├── SKILL.md
│   ├── scripts/                              # upload_to_wechat / upload_newspic / validate_article / learn_theme / check_rewrite_similarity / gemini_web_bridge
│   └── references/                           # topic_selection / writing_playbook / visual_system / multiplatform_rewrite / olive_journal_template
├── wechat-content-analysis/                  # Standalone analytics & burst-ratio skill
├── aihot/                                    # Linked skill: real-time 24h AI news & daily radar (MIT · Virxact / KKKKhazix)
└── last30days/                               # Linked skill: 30-day HN/Reddit/V2EX/GitHub research engine (MIT · mvanhorn/last30days-skill, Python 3.12+)
```

</details>

---

## Acknowledgements

This repository bundles two third-party open-source skills for cross-checking **24h breaking AI news × 30-day community discussions**. **Neither skill is authored by us**—we preserve their original source files and MIT licenses with full gratitude to the original creators:

- **`aihot`** by **[Virxact (@KKKKhazix)](https://github.com/KKKKhazix/khazix-skills)** — Real-time AI news, story threads, and daily briefings.
  - Upstream repo: <https://github.com/KKKKhazix/khazix-skills> (powered by [KKKKhazix/AIHOT](https://github.com/KKKKhazix/AIHOT) · [aihot.news](https://aihot.news) · MIT License)
- **`last30days`** by **[mvanhorn](https://github.com/mvanhorn)** — Multi-platform 30-day community research & engagement-scoring engine across Hacker News, Reddit, YouTube, GitHub, V2EX, Juejin, and more.
  - Upstream repo: <https://github.com/mvanhorn/last30days-skill> (MIT License)
- **`lengyi-title`** by **Lengyi (沃垠AI)** — Inspired the Reach-vs-Share title paradigm split, front-15-character standalone check, single-hook compression, and anti-clickbait oral lexicon integrated into our pipeline.
  - Upstream repo: <https://github.com/woyin2024/lengyi-title> (MIT License)
- **`ponyo-cover-anchor-system`** — Xiaohongshu & WeChat high-CTR cover "Information Density × Visual Anchors" system, inspiring our `0.05` commercial poster prompt templates, paint-brush banners with burst ticks, `>= 7:1` contrast threshold, and 5-point quick rescue checklist.
  - Upstream repo: <https://github.com/lukaizj/ponyo-cover-anchor-system> (MIT License)

---

## FAQ

**Can I use it without a WeChat AppID / AppSecret?**
Yes. Topic picking, writing, offline QA and layout need no WeChat credentials. You only need them (Step 2 above) to push finished articles into the draft box.

**Will it publish automatically?**
No. The pipeline only pushes to the WeChat draft box; publishing is always your manual decision.

**Does it work on Windows?**
Yes — use the PowerShell one-click installer above. Features that reuse your Chrome login (analytics, image failover) rely on Playwright and your local Chrome; the installer sets up the Python dependencies for you.

**Are my credentials and account data safe?**
Everything runs locally. `config.json`, account data and token caches are excluded by `.gitignore` by default; never paste real secrets into issues or group chats.

**How do I update?**
Re-run the one-click install command. Your existing configuration and account data are preserved, and same-named folders are backed up first.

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

## Companion Project · Prompt Gallery

Looking for AI cover, poster, illustration, or portrait prompt inspiration? Check out my companion open-source project **[Prompt Gallery](https://github.com/lukaizj/prompt-gallery)** ![Stars](https://img.shields.io/github/stars/lukaizj/prompt-gallery?style=flat-square&color=c9a96e&labelColor=181614):

- **27,035** curated AI images & copy-ready prompts across 14 categories / 100 subcategories
- Fast **[Live Gallery ↗](https://image.qidianforge.com/)** with bilingual search, model filters, local favorites, and random shuffle inspiration

---

## Contact

Local-first by design (`.gitignore` excludes `config.json`, `account_empirical_profile.json`, and token caches). MIT Licensed—PRs, [Issues](https://github.com/lukaizj/gzh-article-pipeline/issues), and [Stars](https://github.com/lukaizj/gzh-article-pipeline) are welcome.

<table>
  <tr>
    <th align="center" width="50%">WeChat Official Account: 奇点造物所</th>
    <th align="center" width="50%">Maintainer WeChat (note <code>开源</code> or <code>部署</code>)</th>
  </tr>
  <tr>
    <td align="center"><img src="assets/mp-qidian-card.png" width="260" alt="WeChat Search: 奇点造物所" /></td>
    <td align="center"><img src="assets/wechat-card.png" width="260" alt="WeChat Search: lukai391424" /></td>
  </tr>
</table>

<details open>
<summary><strong>WeChat Community Group & Sponsorship</strong></summary>

| AI Tools WeChat Group | Sponsor |
| :---: | :---: |
| <img src="assets/wechat-group-0105.jpg" width="160" alt="AI Tools WeChat Group" style="border-radius: 8px;" /> | <img src="assets/sponsor.png" width="160" alt="WeChat Sponsor" style="border-radius: 8px;" /> |
| **Scan to join (if expired, add maintainer WeChat with note <code>开源</code>)** | **Buy the author an iced Americano** |

</details>
