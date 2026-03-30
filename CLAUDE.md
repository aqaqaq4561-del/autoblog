# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

네이버 블로그 자동 포스팅 시스템 for 엑스블록(XBlock). AI(Claude/GPT)로 SEO 최적화된 블로그 글을 생성하고 Selenium으로 네이버 블로그에 자동 업로드하는 tkinter GUI 프로그램. Windows Task Scheduler 연동으로 매일 자동 예약 발행 가능.

## Commands

```bash
# Run GUI
python blog_auto.py

# Run headless scheduled post (called by Windows Task Scheduler)
pythonw blog_auto.py --run-schedule

# Capture Naver login cookies (run once for session persistence)
python save_cookies.py

# Install dependencies
pip install openai anthropic selenium pyperclip chromedriver-autoinstaller pillow requests beautifulsoup4 google-genai python-dotenv

# Register/remove Windows Task Scheduler job
schtasks /create /tn "NaverBlogAutoPost" /tr "pythonw.exe blog_auto.py --run-schedule" /sc DAILY /mo 1 /st 13:00 /f
schtasks /delete /tn "NaverBlogAutoPost" /f
```

## Architecture

**Single-file app**: Everything lives in `blog_auto.py` (~3,275 lines). No modules or packages.

### Core Flow

```
Keyword → AI Generation (OpenAI/Claude) → HTML Content + Tags
  → Optional: Competitor Analysis (scrape top Naver results)
  → Optional: Image Generation (Gemini → DALL-E → Unsplash fallback chain)
  → Optional: Thumbnail (Pillow overlay on background image)
  → Selenium: Cookie Auth → Open Editor → Paste Title → Insert Blocks → Add Tags → Publish
```

### Key Functions (blog_auto.py)

| Function | Purpose |
|----------|---------|
| `generate_with_openai()` / `generate_with_claude()` | AI content generation with SEO prompt |
| `expand_with_ai()` | Re-expand if content < 1,500 chars |
| `post_to_naver_blog()` | Full Selenium posting automation (~300 lines) |
| `parse_html_to_blocks()` | Convert HTML to block list for SmartEditor insertion |
| `run_headless_schedule()` | Headless mode entry point for scheduled posts |
| `generate_thumbnail()` | Pillow-based title overlay on background image |
| `fetch_gemini_image()` / `fetch_dalle_image()` / `fetch_unsplash_image()` | Image generation/fetching with fallback chain |
| `human_paste()` | Chunked clipboard paste simulating human typing |
| `insert_link()` | 3-method fallback for hyperlink insertion in SmartEditor |
| `analyze_competitor_posts()` | Scrape top Naver blog results for keyword research |
| `build_utm_url()` | Append UTM tracking params to company URLs |

### GUI Class: `NaverBlogAutoApp`

5-tab tkinter notebook: 글 생성 → 설정 → 예약 발행 → 히스토리 → 도움말. All long operations run in daemon threads; UI updates via `root.after()`.

### Naver SmartEditor Insertion

Content is parsed into typed blocks (`heading`, `paragraph`, `bold`, `quote`, `divider`, `image`, `mixed_paragraph`) and inserted sequentially using Selenium actions. Text goes through `pyperclip` + Ctrl+V (not `send_keys`) to avoid input method issues. Links use JS `insertHTML` → TreeWalker → URL-only fallback.

### Bot Detection Avoidance

Selenium is configured with `--disable-blink-features=AutomationControlled`, `excludeSwitches=["enable-automation"]`, and `navigator.webdriver` override. Cookie-based auth (`naver_cookies.json`) avoids repeated logins/CAPTCHAs.

## Data Files

| File | Purpose |
|------|---------|
| `config.json` | All settings: API keys, credentials, schedule config, URLs |
| `history.json` | Post history (date, keyword, title, status) |
| `naver_cookies.json` | Saved Naver session cookies |
| `used_keywords.json` | Keyword dedup log with dates |
| `schedule_state.json` | Current keyword rotation index |
| `schedule_log.txt` | Append-only log of scheduled post results |
| `.env` | API keys (loaded via python-dotenv) |

## Content Rules (SEO_SYSTEM_PROMPT)

- Essay-style prose only — no `<li>`, `<ul>`, `<ol>`, `<em>`, `<i>`, `<a>` tags
- 1,500–2,000 chars (pure text, excluding HTML)
- Intro must start with "안녕하세요 앱개발사 엑스블록입니다"
- 4-5 `<h3>` subheadings (no numbers), each section 400-600 chars
- Keyword density 0.8-1.2%, placed in title + intro + 1-2 subheadings + outro
- CTA rotated from 5 templates linking to company estimate/portfolio pages
- AI output format: `{"title": "...", "content": "HTML...", "tags": [...]}`

## Error Handling Patterns

- AI provider auto-fallback: OpenAI fails → try Claude (and vice versa)
- Image fallback chain: Gemini → DALL-E → Unsplash → skip
- Selenium elements: CSS selector list with fallback to generic `[contenteditable]`
- Link insertion: 3 fallback methods (JS insertHTML → TreeWalker → plain URL)
- Debug HTML saved on title/content insertion failures
