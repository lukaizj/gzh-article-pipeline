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
  <b>Dual-Track WeChat Official Account Pipeline: Hot-Search Mining, Story/`3:4` 4K Visuals, 9-Point QA, Draft Push & Analytics</b><br>
  <sub>Refined from ~200 published posts (Long-Form + Little Green Book `newspic`) on "奇点造物所". Built for Codex, Antigravity, and Claude Code.</sub>
</p>

<p align="center">
  <a href="#showcase">Showcase</a> •
  <a href="#features">Features</a> •
  <a href="#quick-start">Quick Start</a> •
  <a href="#installation">Installation</a> •
  <a href="#contact">Contact</a>
</p>

---

## Showcase

Real articles generated end-to-end by this pipeline and pushed into the WeChat MP **Draft Box** (live screenshot, draft-only—never auto-published):

<p align="center">
  <img src="assets/showcase-draftbox.jpg" alt="Real WeChat Official Account Draft Box Output" width="760" style="border-radius: 8px; border: 1px solid #e5e7eb;" />
</p>

---

## Features

- **3-Mode Topic & Title Gate (New Mode C Hot-Search Engine)**: Supports Auto-Mining, URL-to-Draft, and **Cross-Platform Hot-Search Selection for `newspic`**. Checks repo liveliness, targets high-eCPM verticals, prevents same-day topic duplication, and enforces `<= 26` char long-form titles (`< 75/100` rejected) and `<= 20` char `newspic` titles.
- **De-AI Human-Voice Writing**: Eliminates RLHF synonym cycling, fake colloquial crutches, and robotic report templates with natural diary-style flow while preserving crisp `01/02/03` Olive Journal mobile scannability.
- **Anti-Spoiler Flow & 9-Point QA**: Holds repo names/links out of the first 250 chars to protect completion rates, enforces `950~1300` CJK short paragraphs, strips duplicate `alt` captions, and scans both titles and body in `validate_article.py` (blocking urgent clickbait phrases like `速看/马上删`).
- **Story `21:9` Covers & `429` Failover**: Alternates distinct-lit action scenes per post (`8–10%` balanced top headroom, zero bottom cutoff) and seamlessly fails over to local Chrome Gemini Web on API `429` quota errors.
- **High-CTR `3:4` 4K `newspic` Engine & Chrome Finalize**: Drops low-contrast fine-type magazine covers that blur in mobile thumbnails in favor of **real photos/official screenshots + bold punchy hooks + title-complementary covers** rendered at 4K (`3240×4320`); `upload_newspic.py` auto-triggers Chrome Web Editor draft-save so WeChat activates full `cdn_3_4_url` without cropping.
- **Keyless Backend Analytics**: No `appid`/`appsecret` needed—`pull_and_analyze_mp.py` reuses your signed-in Chrome session to pull completion, recommendation splits, and Ad RPM (`eCPM`).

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
| **Ideation** | `Pick 3 WeChat article topics for today` | Suggests 3 high-fit long-form topics calibrated to past data |
| **Hot-Search `newspic`** | `Cross-search trending topics and pick 5 high-CTR newspic ideas` | Fetches multi-platform live trends, filters risks, outputs numbered picks |
| **URL to Draft** | `Use gzh-article-pipeline to write: <URL>` | Verifies repo, drafts, illustrates, runs QA, pushes draft |
| **Little Green Book** | `Use gzh-article-pipeline to create a newspic post: <topic>` | Real-evidence 4K `3:4` high-CTR cover, `<= 20` char title, Chrome `cdn_3_4_url` check |
| **Offline QA** | `python3 gzh-article-pipeline/scripts/validate_article.py --input article.html --title "Title"` | Zero-key 9-point check & title scoring |
| **Analytics** | `python3 wechat-content-analysis/scripts/pull_and_analyze_mp.py --limit 30` | Pulls traffic split from signed-in Chrome `mp.weixin.qq.com` |

> Prefer copy-paste prompts? See [`CLIENT_PROMPT_CARD.en.md`](CLIENT_PROMPT_CARD.en.md) ([中文版](CLIENT_PROMPT_CARD.md)).

---

## Installation

**Step 1: One-line install via Codex / Antigravity / Claude Code**
```text
Please install this skill for me: https://github.com/lukaizj/gzh-article-pipeline
```

**Step 2: Configure WeChat Developer Credentials (required for pushing drafts; optional for offline QA / Chrome analytics)**

Before using automated draft publishing, open the official WeChat backend to enable these 3 settings (~3 minutes):

1. Sign in to the [WeChat Developer Platform](https://developers.weixin.qq.com/platform) with your Official Account admin WeChat, then open **My Business (我的业务) ➔ Official Account ➔ Basic Info / Developer Key (开发密钥)**;
2. Copy your **`AppID`** and generate/copy your **`AppSecret`** (shown once upon reset—store it safely);
3. Add your machine's public IP to the **API IP Whitelist** (run `curl ifconfig.me` in terminal to check; missing/changed IPs trigger error `40164`);
   > 📖 New to WeChat Official Account setup? See the official [WeChat Official Account Dev Guide](https://developers.weixin.qq.com/doc/subscription/guide/dev/) and [Access Token & IP Whitelist Docs](https://developers.weixin.qq.com/doc/subscription/api/base/api_getaccesstoken.html).
4. Install dependencies (`pip3 install -r requirements.txt`), copy [`config.example.json`](gzh-article-pipeline/references/config.example.json) to `config.json` with your `appid` and `appsecret` (or export `WECHAT_APPID` / `WECHAT_APPSECRET`).

<details>
<summary><strong>Manual Install, Multi-Agent Paths, Tiered Requirements & Repo Tree</strong></summary>

**1. Tiered Prerequisites**
- **Zero-Config**: `Python 3.9+` runs `validate_article.py` & `olive_journal_template.py`.
- **Draft Push**: Complete Step 2 above (`AppID`, `AppSecret`, IP whitelist) + `pip3 install -r requirements.txt` (`requests`, `Pillow`).
- **Keyless Analytics & `429` Web Failover**: **macOS + Google Chrome** (signed into `mp.weixin.qq.com` / `gemini.google.com`).

**2. Manual CLI Install**
```bash
git clone https://github.com/lukaizj/gzh-article-pipeline.git /tmp/gzh-pipeline
SKILLS_DIR="${CODEX_HOME:-$HOME/.codex}/skills"   # Claude Code: ~/.claude/skills | Antigravity: ~/.gemini/antigravity/skills
mkdir -p "$SKILLS_DIR"
cp -R /tmp/gzh-pipeline/gzh-article-pipeline /tmp/gzh-pipeline/wechat-content-analysis "$SKILLS_DIR/"
pip3 install -r /tmp/gzh-pipeline/requirements.txt
```

**3. Repository Tree**
```text
gzh-article-pipeline/
├── CLIENT_PROMPT_CARD(.en).md                # Natural-language prompt cards
├── requirements.txt                          # requests / Pillow
├── gzh-article-pipeline/                     # Full end-to-end publishing skill
│   ├── SKILL.md
│   ├── scripts/                              # upload_to_wechat / upload_newspic / validate_article / gemini_web_bridge / pull_and_analyze_mp
│   └── references/                           # topic_selection / writing_playbook / visual_system / olive_journal_template
└── wechat-content-analysis/                  # Standalone analytics skill
```

</details>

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

<details>
<summary><strong>WeChat Community Group & Sponsorship</strong></summary>

| AI Tools WeChat Group | Sponsor |
| :---: | :---: |
| <img src="assets/wechat-group-1210.jpg" width="160" alt="AI Tools WeChat Group" style="border-radius: 8px;" /> | <img src="assets/sponsor.png" width="160" alt="WeChat Sponsor" style="border-radius: 8px;" /> |
| **Scan to join (if expired, add maintainer WeChat with note <code>开源</code>)** | **Buy the author an iced Americano** |

</details>
