"""
네이버 블로그 자동 포스팅 프로그램 (SEO 최적화)
- AI(Claude/GPT)로 SEO 최적화된 블로그 글 자동 생성
- 네이버 블로그에 Selenium으로 자동 업로드
- GUI 인터페이스 (코딩 경험 없이 사용 가능)
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import json
import os
import threading
import datetime
import time
import re
import sys
import subprocess
import random
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

CURRENT_YEAR = str(datetime.datetime.now().year)

# ─── 설정 파일 경로 ───
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history.json")
SCHEDULE_STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schedule_state.json")
SCHEDULE_LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schedule_log.txt")
USED_KEYWORDS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "used_keywords.json")
COOKIE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "naver_cookies.json")
TASK_NAME = "NaverBlogAutoPost"

# ─── CTA 문구 로테이션 ───
CTA_MESSAGES = [
    "저희 엑스블록은 고객의 만족도 높은 결과물을 위해 최선을 다합니다. 아래 링크를 통해 요구사항정의서를 적어주세요! 담당자가 확인 후 연락드릴 예정입니다.",
    "프로젝트에 대해 더 궁금하신 점이 있으시면 아래 링크를 통해 무료 상담을 신청해보세요. 엑스블록 전문 컨설턴트가 맞춤형 솔루션을 제안드립니다.",
    "지금 바로 아래 링크에서 요구사항을 작성해주시면, 엑스블록 담당자가 빠르게 검토 후 최적의 견적을 안내드리겠습니다.",
    "아이디어가 있으시다면 지금 바로 아래 링크에서 프로젝트를 등록해보세요! 엑스블록의 경험 많은 개발팀이 현실적인 로드맵을 제안해드립니다.",
    "엑스블록과 함께라면 아이디어가 현실이 됩니다. 아래 링크를 통해 프로젝트 상담을 시작해보세요. 첫 상담은 무료입니다!",
]

# ─── 글 톤/스타일 프리셋 ───
STYLE_PRESETS = {
    "기본 (에세이형)": "감성적이고 여백 있는 에세이형 블로그 문체로 작성하세요. 정보를 나열하지 말고 이야기 흐름 속에 자연스럽게 녹여넣으세요. 실무 경험자의 진솔한 톤으로 작성하되, 어미를 '~요'로만 반복하지 말고 '~다', '~죠', '~거든요', '~인데요' 등을 자연스럽게 섞으세요.",
    "친근한 후기형": "실제로 경험한 것처럼 친근한 톤으로 작성하세요. '직접 해보니', '솔직히 말하면' 같은 표현을 자연스럽게 사용하고, 개인 경험 에피소드 중심으로 풀어가세요. 이어질 수 있는 문장은 끊지 말고 접속어미로 연결하세요. 목록형 정리 금지.",
    "비교 분석형": "두 가지 선택지 사이에서 고민하는 독자의 시선으로 작성하세요. 비교 정보를 담되 표나 번호 나열이 아닌, 실제 경험담처럼 풀어서 설명하세요. 문장 어미를 다양하게 섞어 자연스러운 호흡을 만드세요.",
    "초보자 가이드형": "처음 접하는 사람의 눈높이에서, 옆에서 차근차근 알려주는 톤으로 작성하세요. 전문 용어는 괄호 안에 쉽게 풀어주되, 단계별 번호 나열은 피하세요. 문장을 자연스럽게 이어서 한 호흡에 읽히게 하세요.",
    "뉴스/트렌드형": "최신 흐름을 전하되, 딱딱한 뉴스 기사가 아닌 업계 안에 있는 사람이 커피 한 잔 하며 이야기해주는 톤으로 작성하세요. 어미를 단조롭게 반복하지 말고 다양하게 섞으세요.",
}

# ─── 기본 설정 ───
DEFAULT_CONFIG = {
    "ai_provider": "openai",
    "openai_api_key": "",
    "claude_api_key": "",
    "openai_model": "gpt-4o",
    "claude_model": "claude-sonnet-4-20250514",
    "naver_id": "",
    "naver_pw": "",
    "category": "IT/테크",
    "auto_tags": True,
    "seo_level": "high",
    "post_delay_min": 3,
    "post_delay_max": 8,
    "unsplash_api_key": "",
    "gemini_api_key": "",
    "image_provider": "gemini",
    "insert_images": False,
    "use_thumbnail": True,
    "thumbnail_bg_path": os.path.join(os.path.dirname(os.path.abspath(__file__)), "thumbnail_bg.png"),
    "thumbnail_font_size": 44,
    "thumbnail_text_color": "#FFFFFF",
    "company_estimate_url": "https://xblocksystem.bubbleapps.io/",
    # 예약 발행 설정
    "schedule_hour": 9,
    "schedule_minute": 0,
    "schedule_interval_days": 1,
    "schedule_keywords": [],
    # 신규 기능 설정
    "writing_style": "기본 (에세이형)",
    "use_utm": True,
    "auto_competitor_analysis": False,
}

# ─── SEO 프롬프트 템플릿 ───
SEO_SYSTEM_PROMPT = """당신은 네이버 블로그 에세이형 SEO 작가입니다.
검색 최적화된 글이지만, 읽는 사람에게는 검색 최적화 티가 나면 안 됩니다.
'검색엔진용 구조'는 유지하되, '독자가 읽는 느낌'은 여백 있는 에세이형 블로그처럼 써야 합니다.

━━━━━━━━━━━━━━━━━━━━━━━━━━
▶ 1. 제목 작성
━━━━━━━━━━━━━━━━━━━━━━━━━━
- 핵심 키워드를 자연스럽게 포함하되, 공식처럼 보이지 않게
- 32자 이내
- 독자가 클릭하고 싶은 말투 — 궁금증, 공감, 솔직한 톤
- 좋은 예: "앱개발 비용, 솔직히 얼마나 들었을까"
- 나쁜 예: "앱개발 비용 총정리 완벽 가이드 2025"

━━━━━━━━━━━━━━━━━━━━━━━━━━
▶ 2. 문체 원칙 (가장 중요)
━━━━━━━━━━━━━━━━━━━━━━━━━━
- 감성적이고 자연스러운 에세이 톤
- 문단은 짧게. 문단당 1~3문장만.
- 문장 사이에 여백과 호흡이 느껴지게
- 보고서형 서술, 목차형 나열, 번호형 정리 금지
- AI가 쓴 것처럼 느껴지면 실패

⚠️ 어미 규칙 (가장 중요):
- 매 문장을 '~요'나 '~습니다'로 끝내지 말 것. AI의 가장 큰 특징이 문장마다 같은 어미를 반복하는 것임
- '~요', '~다', '~거든요', '~죠', '~습니다', '~인데요' 등 다양한 어미를 문맥에 맞게 자연스럽게 섞을 것
- 이어질 수 있는 문장은 마침표로 끊지 말고 접속어미(~인데요, ~하다 보니, ~거든요, ~는데)로 자연스럽게 연결할 것
- 나쁜 예: "가장 중요한 부분이 수익 모델이에요. 특히 IT 서비스의 경우 초기에는 사용자 확보에 집중하다 보니 수익화 시점이 명확하지 않을 수 있거든요."
- 좋은 예: "가장 중요한 부분이 바로 수익 모델인데요, 특히 IT 서비스의 경우 초기에는 사용자 확보에 집중하다 보니 수익화 시점이 명확하지 않을 수 있습니다."
- 핵심: 사람이 블로그에 글 쓸 때처럼, 한 호흡에 자연스럽게 읽히는 문장을 만들 것

⚠️ 절대 사용 금지 표현:
- "이 글에서는", "정리해보겠습니다", "아래에서 알려드리겠습니다"
- "살펴보겠습니다", "알아보도록 하겠습니다", "소개해드리겠습니다"
- "~에 대해 설명드리겠습니다", "핵심만 정리하면"
- 이런 뻔한 SEO 전환 문장은 모두 금지

━━━━━━━━━━━━━━━━━━━━━━━━━━
▶ 3. 본문 구조
━━━━━━━━━━━━━━━━━━━━━━━━━━
[도입부 — 반드시 이 형식으로 시작]
- 본문의 첫 문장은 반드시: "안녕하세요 앱개발사 엑스블록입니다. 오늘은 [주제]에 대한 글을 써보려합니다"
- [주제] 부분에 해당 키워드/주제를 자연스럽게 넣기
- 이 인사 문장 이후부터 에세이형 톤으로 전환
- 독자가 왜 이 키워드를 검색하는지, 그 맥락과 감정선으로 이어가기
- 독자의 상황에 공감하며 자연스럽게 끌어들이기

[소제목 — 4~5개]
- 키워드를 포함하되 문장형으로 자연스럽게
- 번호 붙이지 않기
- 좋은 예: "견적을 처음 받아보면 드는 생각들"
- 나쁜 예: "1. 앱개발 비용 구성 요소"

[본문 섹션]
- 각 섹션 400~600자
- 핵심 정보(비용, 기간, 수치, 사례)는 누락 없이 포함
- 하지만 빽빽한 정보글이 아니라, 읽기 편한 블로그 글처럼 풀어서 작성
- 정보를 나열하지 말고, 이야기 흐름 속에 자연스럽게 녹여넣기
- ⚠️ 개인 경험 날조 금지: "저도 작년에~", "제가 직접 해봤는데~" 같은 가짜 체험담은 절대 쓰지 말 것
- 대신 앱개발사로서 고객 프로젝트를 진행하며 얻은 실무 인사이트, 업계 동향, 클라이언트 사례(익명) 관점에서 서술
- 좋은 예: "실제로 저희한테 의뢰하시는 분들 중에도 이 부분에서 고민을 많이 하시는데요"
- 나쁜 예: "저도 작년에 앱을 만들어봤는데 힘들더라구요"

[마무리 — CTA 포함]
- 요약하지 말고, 글의 감정선을 마무리하는 톤으로
- 독자 행동 유도: "{cta_message}"
- 자연스럽게 다음 행동으로 이어지게

━━━━━━━━━━━━━━━━━━━━━━━━━━
▶ 4. 키워드 전략 (C-Rank 최적화)
━━━━━━━━━━━━━━━━━━━━━━━━━━
- SEO는 키워드 배치와 주제 일관성으로만 잡기
- 핵심 키워드: 제목 + 첫 단락 + 소제목 1~2개 + 마지막 단락에 자연 배치
- 연관 키워드(LSI) 4~6개를 문맥 속에 녹이기
- 키워드를 위해 문장을 어색하게 만들지 말 것
- 키워드 밀도 0.8~1.2% 유지하되, 의식되지 않게

━━━━━━━━━━━━━━━━━━━━━━━━━━
▶ 5. 글 품질 기준
━━━━━━━━━━━━━━━━━━━━━━━━━━
- ⚠️ 전체 길이: 반드시 1,500자 이상 2,000자 이하 (HTML 태그 제외 순수 텍스트). 1,500자 미만은 절대 불가!
- 구체적 수치 반드시 포함 (비용, 기간, 퍼센트, 사례 수)
- 단, 수치를 나열하지 말고 이야기 안에 자연스럽게 담기
- 독자가 "이 사람 진짜 해본 사람이네"라고 느끼게

━━━━━━━━━━━━━━━━━━━━━━━━━━
▶ 6. HTML 서식 규칙
━━━━━━━━━━━━━━━━━━━━━━━━━━
- 소제목: <h3>소제목</h3> (번호 붙이지 말 것)
- 단락: <p>내용 (1~3문장)</p>
- 굵은 강조: <strong>핵심 내용</strong> (과도하게 사용하지 말 것)
- 인용구: <blockquote>감성적 요약 or 핵심 한 줄</blockquote> (글 전체에서 2~3회)
- 구분선: <hr> (흐름 전환 시 1~2회)
- ⚠️ <li>, <ul>, <ol> 목록 태그 사용 금지 — 에세이형에 어울리지 않음
- ⚠️ <em>, <i> 기울임체 태그 절대 사용 금지
- ⚠️ <a href> 링크 절대 금지 — 링크는 자동으로 글 시작·끝에 고정 삽입됨
- ⚠️ [Image #1], [이미지], [사진] 등 이미지 플레이스홀더 텍스트 절대 삽입 금지 — 이미지는 시스템이 자동 삽입함

━━━━━━━━━━━━━━━━━━━━━━━━━━
▶ 7. 태그 전략
━━━━━━━━━━━━━━━━━━━━━━━━━━
- 8~10개, 핵심 키워드 + 연관 키워드 + 롱테일 키워드 혼합
- 너무 광범위하거나 무관한 태그 금지

[출력 형식 — JSON만 출력, 다른 텍스트 절대 추가 금지]
{
    "title": "제목",
    "content": "HTML 본문",
    "tags": ["태그1", ...]
}
"""

SEO_SYSTEM_PROMPT = SEO_SYSTEM_PROMPT.replace("2025년", f"{CURRENT_YEAR}년")

SEO_USER_PROMPT_TEMPLATE = """아래 주제로 네이버 블로그 글을 작성해주세요.

[주제/키워드]: {keyword}
[카테고리]: {category}
[글쓰기 스타일]: {style_instruction}
[추가 요청사항]: {additional}
[현재 연도]: {current_year}년
{competitor_analysis}

⚠️ 중요: 글 제목과 본문에 연도가 들어갈 경우 반드시 {current_year}년을 사용하세요. 2024년, 2023년 등 과거 연도는 절대 사용하지 마세요.
※ JSON 형식으로만 출력하세요.

🚨 [문체 최우선 규칙] 🚨
- 에세이형 블로그 문체를 반드시 지킬 것
- 정보를 나열하지 말고 이야기처럼 풀어쓸 것
- 목록형(1. 2. 3.), 번호형 정리, 보고서형 서술 절대 금지
- <li>, <ul>, <ol> 태그 사용 금지
- 문단당 1~3문장, 여백 있게

🚨 [절대 규칙 - 글자수] 🚨
본문(content 필드)의 HTML 태그를 제외한 순수 텍스트가 반드시 1,500자 이상 2,000자 이하여야 합니다.
이를 달성하기 위해:
- 소제목을 4~5개 작성하세요
- 각 소제목 아래 2~3개 단락을 작성하세요
- 군더더기 없이 핵심만 담되, 에세이형 톤은 유지하세요
1,500자 미만이면 실패입니다. 2,000자를 초과해도 실패입니다."""


ENV_KEYS = {
    "openai_api_key": "OPENAI_API_KEY",
    "claude_api_key": "CLAUDE_API_KEY",
    "naver_id": "NAVER_ID",
    "naver_pw": "NAVER_PW",
    "unsplash_api_key": "UNSPLASH_API_KEY",
    "gemini_api_key": "GEMINI_API_KEY",
}


def load_config():
    """설정 파일 로드 (.env 민감 정보 우선)"""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
                config = DEFAULT_CONFIG.copy()
                config.update(saved)
        except:
            config = DEFAULT_CONFIG.copy()
    else:
        config = DEFAULT_CONFIG.copy()
    # .env 값이 있으면 우선 적용
    for cfg_key, env_key in ENV_KEYS.items():
        env_val = os.environ.get(env_key, "")
        if env_val:
            config[cfg_key] = env_val
    return config


def save_config(config):
    """설정 파일 저장 (민감 정보는 .env에 분리)"""
    env_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    # .env에 민감 정보 저장
    env_lines = []
    for cfg_key, env_key in ENV_KEYS.items():
        env_lines.append(f"{env_key}={config.get(cfg_key, '')}")
    with open(env_file, "w", encoding="utf-8") as f:
        f.write("\n".join(env_lines) + "\n")
    # config.json에는 민감 정보 제외하고 저장
    safe_config = {k: v for k, v in config.items() if k not in ENV_KEYS}
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(safe_config, f, ensure_ascii=False, indent=2)


def load_history():
    """포스팅 히스토리 로드"""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return []


def save_history(history):
    """포스팅 히스토리 저장"""
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def load_schedule_state():
    """예약 발행 상태(키워드 인덱스) 로드"""
    if os.path.exists(SCHEDULE_STATE_FILE):
        try:
            with open(SCHEDULE_STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {"keyword_index": 0}


def save_schedule_state(state):
    """예약 발행 상태 저장"""
    with open(SCHEDULE_STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def schedule_log(msg):
    """예약 발행 로그 파일에 기록"""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {msg}\n"
    with open(SCHEDULE_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)


# ─── 중복 키워드 방지 ───
def load_used_keywords():
    """사용된 키워드 목록 로드"""
    if os.path.exists(USED_KEYWORDS_FILE):
        try:
            with open(USED_KEYWORDS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return []


def save_used_keywords(keywords_list):
    """사용된 키워드 목록 저장"""
    with open(USED_KEYWORDS_FILE, "w", encoding="utf-8") as f:
        json.dump(keywords_list, f, ensure_ascii=False, indent=2)


def record_keyword(keyword):
    """키워드를 사용 기록에 추가"""
    used = load_used_keywords()
    normalized = keyword.strip().lower()
    if normalized not in [k.get("keyword", k) if isinstance(k, dict) else k.lower() for k in used]:
        used.append({
            "keyword": keyword.strip(),
            "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        })
        save_used_keywords(used)


def is_keyword_used(keyword):
    """키워드가 이전에 사용되었는지 확인"""
    used = load_used_keywords()
    normalized = keyword.strip().lower()
    for k in used:
        compare = k.get("keyword", k) if isinstance(k, dict) else k
        if compare.lower() == normalized:
            return True
    return False


def initialize_used_keywords_from_history():
    """기존 히스토리에서 사용된 키워드 초기화 (최초 1회)"""
    if os.path.exists(USED_KEYWORDS_FILE):
        return
    history = load_history()
    seen = set()
    keywords_list = []
    for r in history:
        kw = r.get("keyword", "").strip()
        if kw and kw.lower() not in seen:
            seen.add(kw.lower())
            keywords_list.append({
                "keyword": kw,
                "date": r.get("date", "")
            })
    save_used_keywords(keywords_list)


# ─── UTM 파라미터 ───
def build_utm_url(base_url, keyword=""):
    """URL에 UTM 파라미터 자동 추가"""
    from urllib.parse import urlencode
    if not base_url:
        return base_url
    separator = "&" if "?" in base_url else "?"
    utm_params = urlencode({
        "utm_source": "blog",
        "utm_medium": "post",
        "utm_campaign": keyword,
    })
    return f"{base_url}{separator}{utm_params}"


# ─── 경쟁 키워드 분석 ───
def analyze_competitor_posts(keyword, count=5):
    """네이버 검색 상위 블로그 글 분석"""
    try:
        import requests
        from bs4 import BeautifulSoup
    except ImportError:
        return ""

    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        url = f"https://search.naver.com/search.naver?where=blog&query={keyword}"
        resp = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")

        results = []
        # 네이버 블로그 검색 결과에서 제목 추출
        title_tags = soup.select(".title_link, .api_txt_lines.total_tit")[:count]
        desc_tags = soup.select(".dsc_link, .api_txt_lines.dsc_txt")[:count]

        for i, tag in enumerate(title_tags):
            title_text = tag.get_text(strip=True)
            desc_text = desc_tags[i].get_text(strip=True) if i < len(desc_tags) else ""
            results.append(f"  {i+1}. 제목: {title_text}\n     요약: {desc_text}")

        if not results:
            return ""

        analysis = "[경쟁 글 분석 결과]:\n" + "\n".join(results)
        analysis += f"\n\n위 상위 {len(results)}개 블로그 글의 패턴을 참고하되, 더 차별화되고 상세한 글을 작성하세요."
        return analysis
    except Exception as e:
        print(f"[경쟁분석] 실패: {e}")
        return ""


# ─── 시리즈 글 생성 ───
SERIES_PLAN_PROMPT = """아래 키워드를 기반으로 시리즈 블로그 연재물을 기획해주세요.
하나의 메인 키워드로 서로 다른 각도에서 다루는 {count}편의 글을 기획합니다.

[메인 키워드]: {keyword}
[카테고리]: {category}

각 편은 중복 없이 서로 다른 소주제를 다뤄야 합니다.

반드시 아래 JSON 형식으로만 출력하세요:
[
    {{"sub_keyword": "1편의 세부 키워드", "angle": "이 글이 다루는 관점/각도"}},
    {{"sub_keyword": "2편의 세부 키워드", "angle": "이 글이 다루는 관점/각도"}},
    ...
]"""


def generate_series_plan(api_key, provider, model, keyword, category, count=3):
    """시리즈 글 기획 생성"""
    prompt = SERIES_PLAN_PROMPT.format(keyword=keyword, category=category, count=count)

    if provider == "openai":
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "당신은 네이버 블로그 시리즈 기획 전문가입니다."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
        )
        text = response.choices[0].message.content.strip()
    else:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model=model,
            max_tokens=2000,
            system="당신은 네이버 블로그 시리즈 기획 전문가입니다.",
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text.strip()

    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    return json.loads(text)


def run_headless_schedule():
    """GUI 없이 예약 발행 1회 실행 (Windows 작업 스케줄러에서 호출)"""
    config = load_config()
    keywords = config.get("schedule_keywords", [])

    if not keywords:
        schedule_log("❌ 키워드 목록이 비어있습니다. 프로그램을 열고 예약 탭에서 키워드를 입력하세요.")
        return

    state = load_schedule_state()
    idx = state.get("keyword_index", 0)

    # 중복 키워드 건너뛰기 (최대 전체 키워드 수만큼 탐색)
    attempts = 0
    while attempts < len(keywords):
        keyword = keywords[idx % len(keywords)]
        if not is_keyword_used(keyword):
            break
        schedule_log(f"⚠ 중복 키워드 건너뜀: {keyword}")
        idx += 1
        attempts += 1
    else:
        schedule_log("❌ 모든 키워드가 사용됨. 새 키워드를 추가해주세요.")
        return

    schedule_log(f"▶ 예약 포스팅 시작: {keyword}")

    # 경쟁 분석 (설정에 따라)
    style = STYLE_PRESETS.get(config.get("writing_style", "기본 (에세이형)"), "")
    competitor_data = ""
    if config.get("auto_competitor_analysis", False):
        competitor_data = analyze_competitor_posts(keyword)

    provider = config.get("ai_provider", "openai")
    result = None
    gen_kwargs = {"style": style, "competitor_data": competitor_data}
    try:
        if provider == "openai":
            api_key = config.get("openai_api_key", "")
            if not api_key:
                schedule_log("❌ OpenAI API 키가 없습니다.")
                return
            result = generate_with_openai(api_key, config["openai_model"], keyword, config["category"], "", **gen_kwargs)
        else:
            api_key = config.get("claude_api_key", "")
            if not api_key:
                schedule_log("❌ Claude API 키가 없습니다.")
                return
            result = generate_with_claude(api_key, config["claude_model"], keyword, config["category"], "", **gen_kwargs)
    except Exception as e:
        if provider == "openai" and config.get("claude_api_key"):
            schedule_log(f"⚠ OpenAI 실패 → Claude로 자동 전환: {e}")
            try:
                result = generate_with_claude(config["claude_api_key"], config["claude_model"], keyword, config["category"], "", **gen_kwargs)
            except Exception as e2:
                schedule_log(f"❌ Claude도 실패: {e2}")
                return
        elif provider != "openai" and config.get("openai_api_key"):
            schedule_log(f"⚠ Claude 실패 → OpenAI로 자동 전환: {e}")
            try:
                result = generate_with_openai(config["openai_api_key"], config["openai_model"], keyword, config["category"], "", **gen_kwargs)
            except Exception as e2:
                schedule_log(f"❌ OpenAI도 실패: {e2}")
                return
        else:
            schedule_log(f"❌ 글 생성 실패: {e}")
            return

    result["keyword"] = keyword

    try:
        post_to_naver_blog(
            config["naver_id"], config["naver_pw"],
            result["title"], result["content"],
            result.get("tags", []),
            unsplash_api_key=config.get("unsplash_api_key", ""),
            insert_images=config.get("insert_images", False),
            openai_api_key=config.get("openai_api_key", ""),
            use_thumbnail=config.get("use_thumbnail", False),
            thumbnail_bg_path=config.get("thumbnail_bg_path", ""),
            thumbnail_font_size=config.get("thumbnail_font_size", 32),
            thumbnail_text_color=config.get("thumbnail_text_color", "#FFFFFF"),
            company_estimate_url=config.get("company_estimate_url", ""),
            gemini_api_key=config.get("gemini_api_key", ""),
            image_provider=config.get("image_provider", "gemini"),
            use_utm=config.get("use_utm", True),
            utm_keyword=keyword,
        )
        record_keyword(keyword)
        # 성공 시에만 인덱스 전진
        state["keyword_index"] = (idx + 1) % len(keywords)
        save_schedule_state(state)
        record = {
            "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "keyword": keyword,
            "title": result["title"],
            "status": "✅ 성공 (예약)"
        }
        history = load_history()
        history.append(record)
        save_history(history)
        schedule_log(f"✅ 포스팅 완료: {result['title']}")
    except Exception as e:
        # 실패 시 인덱스 유지 → 다음 실행에서 같은 키워드 재시도
        schedule_log(f"❌ 포스팅 실패 (다음 실행 시 재시도): {e}")
        record = {
            "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "keyword": keyword,
            "title": result.get("title", ""),
            "status": "❌ 실패 (예약)"
        }
        history = load_history()
        history.append(record)
        save_history(history)


def _parse_ai_json(text):
    """AI 응답에서 JSON을 안전하게 파싱"""
    text = text.strip()
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # content 필드만 별도 추출 시도 (HTML 내 특수문자로 JSON 깨질 때)
        title_m = re.search(r'"title"\s*:\s*"((?:[^"\\]|\\.)*)"', text)
        content_m = re.search(r'"content"\s*:\s*"(.*)",\s*"tags"', text, re.DOTALL)
        tags_m = re.search(r'"tags"\s*:\s*\[(.*?)\]', text, re.DOTALL)
        if title_m and content_m:
            tags = []
            if tags_m:
                tags = [t.strip().strip('"').strip("'") for t in tags_m.group(1).split(',') if t.strip()]
            return {
                "title": title_m.group(1),
                "content": content_m.group(1),
                "tags": tags,
            }
        raise


EXPAND_PROMPT = """아래는 네이버 블로그 글의 HTML 본문입니다. 현재 글자수가 부족합니다.

[현재 본문]:
{content}

아래 규칙에 맞게 본문을 보강해주세요:
1. 기존 소제목과 구조를 유지하면서 각 섹션의 내용을 자연스럽게 늘려주세요
2. 구체적 수치, 실제 경험, 에피소드를 추가하세요
3. 순수 텍스트 기준 1,500자 이상 2,000자 이하가 되어야 합니다
4. HTML 서식(<h3>, <p>, <strong>, <blockquote>, <hr>)을 유지하세요. <li>, <ul>, <ol> 태그는 사용 금지
5. 에세이형 문체를 유지하세요 (번호형 나열, 보고서형 서술 금지)
6. 보강된 전체 HTML 본문만 출력하세요 (JSON 아님, HTML만)"""


def generate_with_openai(api_key, model, keyword, category, additional="",
                         style="", competitor_data=""):
    """OpenAI API로 블로그 글 생성 (글자수 부족 시 자동 보강)"""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        # CTA 랜덤 선택
        cta = random.choice(CTA_MESSAGES)
        system_prompt = SEO_SYSTEM_PROMPT.replace("{cta_message}", cta)
        style_instruction = style if style else STYLE_PRESETS.get("기본 (에세이형)", "")

        # 1차 생성
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": SEO_USER_PROMPT_TEMPLATE.format(
                    keyword=keyword, category=category, additional=additional,
                    current_year=CURRENT_YEAR, style_instruction=style_instruction,
                    competitor_analysis=competitor_data
                )}
            ],
            temperature=0.7,
            max_tokens=8000,
        )

        text = response.choices[0].message.content.strip()
        result = _parse_ai_json(text)

        # 글자수 체크 → 부족하면 2차 보강 호출
        plain = re.sub(r'<[^>]+>', '', result.get("content", ""))
        if len(plain) < 1300:
            print(f"[보강] 1차 생성 {len(plain)}자 → 보강 요청 중...")
            expand_resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "당신은 네이버 블로그 SEO 전문 작가입니다. 주어진 블로그 본문을 더 길고 상세하게 보강합니다."},
                    {"role": "user", "content": EXPAND_PROMPT.format(content=result["content"])}
                ],
                temperature=0.7,
                max_tokens=8000,
            )
            expanded = expand_resp.choices[0].message.content.strip()
            # HTML만 추출 (```html ... ``` 감싸기 제거)
            expanded = re.sub(r'^```html\s*', '', expanded)
            expanded = re.sub(r'\s*```$', '', expanded)
            result["content"] = expanded
            plain2 = re.sub(r'<[^>]+>', '', expanded)
            print(f"[보강] 보강 완료: {len(plain2)}자")

        return result
    except ImportError:
        raise Exception("openai 패키지가 설치되지 않았습니다.\n터미널에서 'pip install openai' 를 실행해주세요.")
    except json.JSONDecodeError as e:
        raise Exception(f"AI 응답을 파싱할 수 없습니다: {e}\n응답: {text[:500]}")
    except Exception as e:
        raise Exception(f"OpenAI API 오류: {e}")


def generate_with_claude(api_key, model, keyword, category, additional="",
                         style="", competitor_data=""):
    """Claude API로 블로그 글 생성 (글자수 부족 시 자동 보강)"""
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)

        # CTA 랜덤 선택
        cta = random.choice(CTA_MESSAGES)
        system_prompt = SEO_SYSTEM_PROMPT.replace("{cta_message}", cta)
        style_instruction = style if style else STYLE_PRESETS.get("기본 (에세이형)", "")

        # 1차 생성
        response = client.messages.create(
            model=model,
            max_tokens=8000,
            system=system_prompt,
            messages=[
                {"role": "user", "content": SEO_USER_PROMPT_TEMPLATE.format(
                    keyword=keyword, category=category, additional=additional,
                    current_year=CURRENT_YEAR, style_instruction=style_instruction,
                    competitor_analysis=competitor_data
                )}
            ],
        )

        text = response.content[0].text.strip()
        result = _parse_ai_json(text)

        # 글자수 체크 → 부족하면 2차 보강 호출
        plain = re.sub(r'<[^>]+>', '', result.get("content", ""))
        if len(plain) < 1300:
            print(f"[보강] 1차 생성 {len(plain)}자 → 보강 요청 중...")
            expand_resp = client.messages.create(
                model=model,
                max_tokens=8000,
                system="당신은 네이버 블로그 SEO 전문 작가입니다. 주어진 블로그 본문을 더 길고 상세하게 보강합니다.",
                messages=[
                    {"role": "user", "content": EXPAND_PROMPT.format(content=result["content"])}
                ],
            )
            expanded = expand_resp.content[0].text.strip()
            expanded = re.sub(r'^```html\s*', '', expanded)
            expanded = re.sub(r'\s*```$', '', expanded)
            result["content"] = expanded
            plain2 = re.sub(r'<[^>]+>', '', expanded)
            print(f"[보강] 보강 완료: {len(plain2)}자")

        return result
    except ImportError:
        raise Exception("anthropic 패키지가 설치되지 않았습니다.\n터미널에서 'pip install anthropic' 를 실행해주세요.")
    except json.JSONDecodeError as e:
        raise Exception(f"AI 응답을 파싱할 수 없습니다: {e}\n응답: {text[:500]}")
    except Exception as e:
        raise Exception(f"Claude API 오류: {e}")


def generate_thumbnail(title, bg_path, font_size=32, text_color="#FFFFFF"):
    """배경 이미지에 블로그 제목 텍스트를 합성해 썸네일 PNG를 생성, 경로 반환"""
    try:
        from PIL import Image, ImageDraw, ImageFont

        FONT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Pretendard-Bold.ttf")
        if not os.path.exists(bg_path):
            return None

        img = Image.open(bg_path).convert("RGBA")
        w, h = img.size

        # hex → RGBA 변환
        tc = text_color.lstrip("#")
        text_rgba = tuple(int(tc[i:i+2], 16) for i in (0, 2, 4)) + (255,)
        shadow_rgba = (0, 0, 0, 180)

        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        font = ImageFont.truetype(FONT_PATH, font_size)

        # 제목 줄바꿈 (픽셀 너비 기준, 띄어쓰기 단위로 자연스럽게 분리)
        left_margin = 20
        right_margin = 20
        bottom_margin = 25
        max_width = w - left_margin - right_margin

        words = title.split()
        lines = []
        current_line = ""
        for word in words:
            test_line = (current_line + " " + word).strip()
            lw = draw.textbbox((0, 0), test_line, font=font)[2]
            if lw <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)

        line_h = font_size + 10
        total_h = len(lines) * line_h
        y_start = h - total_h - bottom_margin  # 좌측 하단

        for i, line in enumerate(lines):
            x = left_margin  # 좌측 정렬
            y = y_start + i * line_h
            draw.text((x + 2, y + 2), line, font=font, fill=shadow_rgba)  # 그림자
            draw.text((x, y), line, font=font, fill=text_rgba)             # 본문

        result = Image.alpha_composite(img, overlay).convert("RGB")
        save_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp_images")
        os.makedirs(save_dir, exist_ok=True)
        out_path = os.path.join(save_dir, "thumbnail_output.jpg")
        result.save(out_path, quality=95)
        return out_path
    except Exception:
        return None


def fetch_gemini_image(query, gemini_api_key, openai_api_key="", blog_keyword=""):
    """나노바나나(Gemini)로 소제목 관련 이미지 생성 후 임시 파일로 저장, 경로 반환"""
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=gemini_api_key)

        english_query = translate_query_to_english(query, openai_api_key=openai_api_key)
        english_topic = translate_query_to_english(blog_keyword, openai_api_key=openai_api_key) if blog_keyword else ""

        topic_context = f"The overall blog topic is about '{english_topic}'. " if english_topic else ""
        prompt = (
            f"{topic_context}"
            f"The blog section is about: '{english_query}'. "
            "Create a realistic 3D rendered image showing a smartphone displaying a mobile app screen that is directly related to the topic. "
            "The app UI should look like a real, modern, polished mobile application with realistic UI elements (buttons, cards, navigation bars, lists, icons). "
            "For example: if the topic is about community apps, show a community app feed screen; if about cost estimation, show a cost calculator app screen; if about ERP, show an ERP dashboard app. "
            "The phone should be slightly angled on a clean, minimal background with soft shadows. "
            "Modern smartphone with thin bezels. The app screen should be colorful and detailed with realistic dummy content. "
            "DO NOT include any readable real text or real words - use blurred placeholder text or abstract shapes for text areas. "
            "Landscape orientation, 16:9 aspect ratio, high quality 3D render."
        )

        # 나노바나나 (Gemini 이미지 생성) 시도 — 모델 우선순위
        models = ['gemini-2.5-flash-image']
        save_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp_images")
        os.makedirs(save_dir, exist_ok=True)
        safe_name = re.sub(r"[^\w]", "_", query)[:20] if query else "gemini"
        filepath = os.path.join(save_dir, f"gemini_{safe_name}.jpg")

        for model in models:
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(response_modalities=['IMAGE', 'TEXT'])
                )
                for part in response.candidates[0].content.parts:
                    if part.inline_data:
                        with open(filepath, 'wb') as f:
                            f.write(part.inline_data.data)
                        # 이미지 리사이즈 (가로 최대 800px) + JPEG 압축
                        try:
                            from PIL import Image
                            img = Image.open(filepath).convert('RGB')
                            max_w = 800
                            if img.width > max_w:
                                ratio = max_w / img.width
                                new_h = int(img.height * ratio)
                                img = img.resize((max_w, new_h), Image.LANCZOS)
                            img.save(filepath, 'JPEG', quality=85, optimize=True)
                        except Exception:
                            pass
                        print(f"[나노바나나] 이미지 생성 성공: {english_query} (모델: {model})")
                        return filepath
            except Exception as e:
                print(f"[나노바나나] {model} 실패: {e}")
                continue

        print(f"[나노바나나] 모든 모델 실패: {english_query}")
        return None
    except Exception as e:
        print(f"[나노바나나] 오류: {e}")
        return None


def fetch_dalle_image(query, openai_api_key):
    """DALL-E 3로 소제목 관련 이미지 생성 후 임시 파일로 저장, 경로 반환 (폴백용)"""
    import requests
    try:
        from openai import OpenAI
        client = OpenAI(api_key=openai_api_key)
        response = client.images.generate(
            model="dall-e-3",
            prompt=(
                f"A high-quality realistic photograph related to: '{query}'. "
                "Professional photography, sharp focus, natural lighting, photorealistic. "
                "No text or letters in the image. Landscape orientation."
            ),
            size="1792x1024",
            quality="standard",
            n=1,
        )
        img_url = response.data[0].url
        img_resp = requests.get(img_url, timeout=30)
        img_resp.raise_for_status()
        save_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp_images")
        os.makedirs(save_dir, exist_ok=True)
        safe_name = re.sub(r"[^\w]", "_", query)[:20] if query else "dalle"
        filepath = os.path.join(save_dir, f"dalle_{safe_name}.png")
        with open(filepath, "wb") as f:
            f.write(img_resp.content)
        return filepath
    except Exception:
        return None


def translate_query_to_english(text, openai_api_key=""):
    """한글 검색어를 영어 사진 검색 키워드로 번역.
    1차: OpenAI gpt-4o-mini로 변환, 2차 폴백: MyMemory 무료 API.
    """
    # 1차: OpenAI 번역
    if openai_api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=openai_api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a translator. Convert the given Korean text into 2-3 English photo search keywords separated by spaces. Output ONLY the keywords, nothing else."},
                    {"role": "user", "content": text},
                ],
                temperature=0.3,
                max_tokens=30,
            )
            translated = response.choices[0].message.content.strip()
            if translated and translated.lower() != text.lower():
                return translated
        except Exception:
            pass

    # 2차 폴백: MyMemory 무료 API
    try:
        import requests
        resp = requests.get(
            "https://api.mymemory.translated.net/get",
            params={"q": text, "langpair": "ko|en"},
            timeout=5,
        )
        translated = resp.json()["responseData"]["translatedText"]
        if translated and translated.lower() != text.lower():
            return translated
    except Exception:
        pass
    return text


def fetch_unsplash_image(query, api_key, openai_api_key=""):
    """Unsplash에서 키워드 관련 이미지 검색 후 임시 파일로 저장, 경로 반환.
    API 키가 없거나 검색 실패 시 None 반환 (랜덤 이미지 폴백 없음).
    """
    import requests
    save_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp_images")
    os.makedirs(save_dir, exist_ok=True)
    safe_name = re.sub(r"[^\w]", "_", query)[:20] if query else "image"
    filepath = os.path.join(save_dir, f"{safe_name}.jpg")

    if api_key:
        try:
            english_query = translate_query_to_english(query, openai_api_key=openai_api_key)
            resp = requests.get(
                "https://api.unsplash.com/search/photos",
                headers={"Authorization": f"Client-ID {api_key}"},
                params={"query": english_query, "per_page": 5, "orientation": "landscape"},
                timeout=10,
            )
            resp.raise_for_status()
            results = resp.json().get("results", [])
            if results:
                import random
                img_url = random.choice(results)["urls"]["regular"]
                img_resp = requests.get(img_url, timeout=15)
                img_resp.raise_for_status()
                with open(filepath, "wb") as f:
                    f.write(img_resp.content)
                print(f"[Unsplash] 이미지 다운로드 성공: {english_query}")
                return filepath
            else:
                print(f"[Unsplash] 검색 결과 없음: {english_query}")
        except Exception as e:
            print(f"[Unsplash] 오류 발생: {e}")

    return None


def parse_html_to_blocks(html):
    """HTML 콘텐츠를 (타입, 텍스트/데이터) 블록 리스트로 파싱.
    반환 타입: 'heading' | 'paragraph' | 'paragraph_bold' | 'list_item' | 'quote' | 'divider'
    """
    blocks = []

    # <hr> 태그를 구분선 마커로 치환
    html = re.sub(r'<hr\s*/?>', '%%DIVIDER%%', html, flags=re.IGNORECASE)

    pattern = re.compile(
        r'<(h[1-6])[^>]*>(.*?)</\1>'
        r'|<blockquote[^>]*>(.*?)</blockquote>'
        r'|<p[^>]*>(.*?)</p>'
        r'|<li[^>]*>(.*?)</li>'
        r'|%%DIVIDER%%',
        re.DOTALL | re.IGNORECASE
    )

    for m in pattern.finditer(html):
        full = m.group(0)

        if full == '%%DIVIDER%%':
            blocks.append(('divider', ''))

        elif m.group(1):  # h1~h6
            text = re.sub(r'<[^>]+>', '', m.group(2)).strip()
            text = re.sub(r'^#+\s*', '', text)
            if text:
                blocks.append(('heading', text))

        elif m.group(3) is not None:  # blockquote
            text = re.sub(r'<[^>]+>', '', m.group(3)).strip()
            if text:
                blocks.append(('quote', text))

        elif m.group(4) is not None:  # p
            inner = m.group(4)
            stripped = inner.strip()
            has_links = bool(re.search(r'<a\s', inner, re.IGNORECASE))
            is_fully_bold = bool(re.fullmatch(r'<(?:strong|b)[^>]*>(.+?)</(?:strong|b)>', stripped, re.DOTALL | re.IGNORECASE))
            text = re.sub(r'<[^>]+>', '', inner).strip()
            # AI가 생성한 이미지 플레이스홀더 제거 (예: [Image #1], [이미지], [사진] 등)
            if re.fullmatch(r'\[(?:Image\s*#?\d*|이미지\s*#?\d*|사진\s*#?\d*)\]', text, re.IGNORECASE):
                continue
            if text:
                if has_links:
                    # inner HTML 그대로 보존 (링크 정보 유지)
                    blocks.append(('paragraph_linked', inner))
                elif is_fully_bold:
                    blocks.append(('paragraph_bold', text))
                else:
                    blocks.append(('paragraph', text))

        elif m.group(5) is not None:  # li
            text = re.sub(r'<[^>]+>', '', m.group(5)).strip()
            if text:
                blocks.append(('list_item', text))

    # 매칭 없으면 태그 전체 제거 후 줄 단위 fallback
    if not blocks:
        clean = re.sub(r'<[^>]+>', '', html).strip()
        for line in clean.split('\n'):
            line = line.strip()
            if line:
                blocks.append(('paragraph', line))

    return blocks


def post_to_naver_blog(naver_id, naver_pw, title, content, tags=None,
                       unsplash_api_key="", insert_images=False, openai_api_key="",
                       use_thumbnail=False, thumbnail_bg_path="",
                       thumbnail_font_size=32, thumbnail_text_color="#FFFFFF",
                       company_estimate_url="",
                       requirements_url="https://xblocksystem.bubbleapps.io/",
                       gemini_api_key="", image_provider="gemini",
                       use_utm=False, utm_keyword=""):
    """Selenium으로 네이버 블로그에 포스팅"""
    # UTM 파라미터 자동 추가
    if use_utm:
        kw = utm_keyword or (title.split()[0] if title else "")
        company_estimate_url = build_utm_url(company_estimate_url, kw)
        requirements_url = build_utm_url(requirements_url, kw)

    try:
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.common.keys import Keys
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.common.action_chains import ActionChains
    except ImportError:
        raise Exception("selenium 패키지가 설치되지 않았습니다.\n터미널에서 'pip install selenium' 을 실행해주세요.")

    try:
        from webdriver_manager.chrome import ChromeDriverManager
    except ImportError:
        raise Exception("webdriver-manager 패키지가 설치되지 않았습니다.\n터미널에서 'pip install webdriver-manager' 를 실행해주세요.")

    import pyperclip

    def js_click(el):
        driver.execute_script("arguments[0].click();", el)

    def paste(text):
        pyperclip.copy(text)
        ActionChains(driver).key_down(Keys.CONTROL).send_keys("v").key_up(Keys.CONTROL).perform()

    def human_paste(text):
        """사람처럼 청크 단위로 나눠서 붙여넣기 (체류시간 증가 + 봇 감지 회피)"""
        # 짧은 텍스트(30자 이하)는 한번에 붙여넣기
        if len(text) <= 30:
            paste(text)
            time.sleep(random.uniform(0.3, 0.8))
            return
        # 긴 텍스트는 문장 단위로 나눠서 입력
        sentences = re.split(r'(?<=[.?!,·])\s*', text)
        if len(sentences) <= 1:
            # 문장 분리 안 되면 20~40자 청크로 나눔
            chunk_size = random.randint(20, 40)
            sentences = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
        for i, chunk in enumerate(sentences):
            chunk = chunk.strip()
            if not chunk:
                continue
            paste(chunk)
            if i < len(sentences) - 1:
                # 청크 사이 사람 타이핑 속도 시뮬레이션 (0.5~2초)
                time.sleep(random.uniform(0.5, 2.0))

    def upload_image(img_path):
        """파일 선택 다이얼로그 없이 이미지 업로드.
        버튼 클릭 전 JS로 file input의 click()을 차단 → OS 다이얼로그 방지.
        """
        try:
            # file input click()이 OS 다이얼로그를 열지 못하도록 사전 차단
            driver.execute_script("""
                var _orig = HTMLInputElement.prototype.click;
                HTMLInputElement.prototype.click = function() {
                    if (this.type === 'file') return;
                    _orig.apply(this, arguments);
                };
            """)
            img_btn = driver.find_element(By.CSS_SELECTOR, '.se-image-toolbar-button')
            driver.execute_script('arguments[0].click();', img_btn)
            time.sleep(1)
            file_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="file"]')))
            driver.execute_script("arguments[0].style.cssText += '; display: block !important;'", file_input)
            file_input.send_keys(img_path)
            time.sleep(3)
        except Exception as e:
            dbg(f"[이미지] upload_image 실패: {e}")
            raise

    _link_log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "link_debug.log")
    def dbg(msg):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        with open(_link_log_path, "a", encoding="utf-8") as _f:
            _f.write(f"[{ts}] {msg}\n")

    def insert_link(display_text, url):
        """텍스트에 하이퍼링크를 적용해서 삽입.
        방법 1: JS execCommand('insertHTML')로 <a> 태그 직접 주입
        방법 2: 텍스트 입력 후 JS로 정밀 선택 → createLink
        방법 3: URL을 텍스트로 직접 표시 (최후 폴백)
        """
        dbg(f"[링크삽입] 시작: text='{display_text}', url='{url}'")

        # ── 방법 1: execCommand('insertHTML')로 <a> 태그 직접 삽입 ──
        dbg("[링크삽입] 방법1: insertHTML 시도")
        try:
            result = driver.execute_script("""
                try {
                    var a = document.createElement('a');
                    a.href = arguments[1];
                    a.target = '_blank';
                    a.rel = 'noopener';
                    a.textContent = arguments[0];
                    var html = a.outerHTML;
                    document.execCommand('insertHTML', false, html);
                    return 'ok';
                } catch(e) {
                    return 'error: ' + e.message;
                }
            """, display_text, url)
            dbg(f"[링크삽입] insertHTML 결과: {result}")
            if result == 'ok':
                time.sleep(0.5)
                found = driver.find_elements(By.CSS_SELECTOR, '.se-main-container a[href]')
                if found:
                    dbg(f"[링크삽입] 방법1 성공: {len(found)}개 링크")
                    return
                dbg("[링크삽입] insertHTML 후 링크 미감지 → 방법2로")
        except Exception as e:
            dbg(f"[링크삽입] 방법1 예외: {e}")

        # ── 방법 2: 텍스트 입력 → JS TreeWalker로 정밀 선택 → createLink ──
        dbg("[링크삽입] 방법2: 텍스트 입력 후 createLink 시도")
        try:
            paste(display_text)
            time.sleep(0.5)
            driver.execute_script("""
                var container = document.querySelector('.se-main-container');
                if (!container) return;
                var walker = document.createTreeWalker(
                    container, NodeFilter.SHOW_TEXT, null, false
                );
                var targetNode = null;
                var node;
                while (node = walker.nextNode()) {
                    if (node.textContent &&
                        node.textContent.indexOf(arguments[0]) !== -1) {
                        targetNode = node;
                    }
                }
                if (targetNode) {
                    var range = document.createRange();
                    var idx = targetNode.textContent.indexOf(arguments[0]);
                    range.setStart(targetNode, idx);
                    range.setEnd(targetNode, idx + arguments[0].length);
                    var sel = window.getSelection();
                    sel.removeAllRanges();
                    sel.addRange(range);
                    document.execCommand('createLink', false, arguments[1]);
                }
            """, display_text, url)
            time.sleep(0.5)
            found = driver.find_elements(By.CSS_SELECTOR, '.se-main-container a[href]')
            if found:
                dbg(f"[링크삽입] 방법2 성공: {len(found)}개 링크")
                return
            dbg("[링크삽입] 방법2 후 링크 미감지 → 방법3으로")
            # 방법2에서 입력한 텍스트 삭제 (중복 방지)
            for _ in range(len(display_text) + 5):
                actions.send_keys(Keys.BACKSPACE).perform()
            time.sleep(0.3)
        except Exception as e:
            dbg(f"[링크삽입] 방법2 예외: {e}")

        # ── 방법 3: URL을 텍스트로 직접 표시 (최후 폴백) ──
        # 네이버 에디터는 URL 텍스트를 자동으로 클릭 가능한 링크로 변환
        dbg("[링크삽입] 방법3: URL 텍스트 직접 표시 (폴백)")
        paste(url)
        time.sleep(0.3)
        # Enter 후 네이버 에디터가 URL을 자동 링크 변환
        actions.send_keys(Keys.ENTER).perform()
        time.sleep(0.5)
        dbg("[링크삽입] 방법3 완료 (URL 텍스트 표시)")

    def insert_quote(text):
        """네이버 스마트에디터 인용구 블록 삽입"""
        inserted = False
        quote_selectors = [
            'button[data-app="quotation"]',
            'button[aria-label="인용구"]',
            '.se-toolbar-item-quotation button',
            'button[data-type="quotation"]',
        ]
        for sel in quote_selectors:
            try:
                btn = driver.find_element(By.CSS_SELECTOR, sel)
                js_click(btn)
                time.sleep(0.5)
                paste(text)
                time.sleep(0.2)
                # 인용구 블록 탈출: 엔터 두 번
                actions.send_keys(Keys.ENTER).perform()
                actions.send_keys(Keys.ENTER).perform()
                time.sleep(0.3)
                inserted = True
                break
            except Exception:
                pass

        if not inserted:
            # 폴백: 시각적 인용구 표현
            paste(f'💬 {text}')
            actions.send_keys(Keys.HOME).perform()
            actions.key_down(Keys.SHIFT).send_keys(Keys.END).key_up(Keys.SHIFT).perform()
            time.sleep(0.1)
            actions.key_down(Keys.CONTROL).send_keys('i').key_up(Keys.CONTROL).perform()
            actions.send_keys(Keys.END).perform()
            actions.send_keys(Keys.ENTER).perform()
            actions.send_keys(Keys.ENTER).perform()
            time.sleep(0.2)

    def insert_divider():
        """네이버 스마트에디터 구분선 삽입"""
        inserted = False
        divider_selectors = [
            'button[data-app="horizontalLine"]',
            'button[aria-label="구분선"]',
            '.se-toolbar-item-horizontalLine button',
            'button[data-type="horizontalLine"]',
        ]
        for sel in divider_selectors:
            try:
                btn = driver.find_element(By.CSS_SELECTOR, sel)
                js_click(btn)
                time.sleep(0.5)
                inserted = True
                break
            except Exception:
                pass

        if not inserted:
            # 폴백: 구분선 텍스트
            paste('─' * 30)
            actions.send_keys(Keys.ENTER).perform()
            time.sleep(0.2)

    def insert_bold_paragraph(text):
        """굵은 글씨 단락 삽입"""
        paste(text)
        actions.send_keys(Keys.HOME).perform()
        time.sleep(0.1)
        actions.key_down(Keys.SHIFT).send_keys(Keys.END).key_up(Keys.SHIFT).perform()
        time.sleep(0.1)
        actions.key_down(Keys.CONTROL).send_keys('b').key_up(Keys.CONTROL).perform()
        time.sleep(0.1)
        actions.send_keys(Keys.END).perform()
        actions.send_keys(Keys.ENTER).perform()
        actions.send_keys(Keys.ENTER).perform()
        time.sleep(0.2)

    def insert_mixed_paragraph(inner_html):
        """링크가 포함된 단락 삽입: 텍스트와 <a> 태그를 분리해서 처리"""
        # <a href="URL">text</a> 기준으로 분리
        parts = re.split(r'(<a\s[^>]*>.*?</a>)', inner_html, flags=re.IGNORECASE | re.DOTALL)
        for part in parts:
            link_m = re.match(
                r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',
                part, re.IGNORECASE | re.DOTALL
            )
            if link_m:
                url = link_m.group(1).strip()
                link_text = re.sub(r'<[^>]+>', '', link_m.group(2)).strip()
                if link_text and url:
                    insert_link(link_text, url)
                    time.sleep(0.3)
            else:
                plain = re.sub(r'<[^>]+>', '', part).strip()
                if plain:
                    paste(plain)
                    time.sleep(0.1)
        actions.send_keys(Keys.ENTER).perform()
        actions.send_keys(Keys.ENTER).perform()
        time.sleep(0.2)

    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    driver = None
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        wait = WebDriverWait(driver, 15)
        actions = ActionChains(driver)

        # 1. 네이버 로그인 (쿠키 우선 → 실패 시 수동 로그인 대기)
        logged_in = False

        # 1-1. 저장된 쿠키로 로그인 시도
        if os.path.exists(COOKIE_FILE):
            try:
                driver.get("https://www.naver.com")
                time.sleep(1)
                with open(COOKIE_FILE, "r", encoding="utf-8") as f:
                    cookies = json.load(f)
                for cookie in cookies:
                    # 만료된 쿠키 스킵
                    if "expiry" in cookie:
                        cookie["expiry"] = int(cookie["expiry"])
                    try:
                        driver.add_cookie(cookie)
                    except:
                        pass
                driver.get("https://www.naver.com")
                time.sleep(2)
                # 로그인 확인: 네이버 메인에서 로그인 상태 체크
                page_src = driver.page_source
                if "MY" in page_src or "마이" in page_src or naver_id in page_src:
                    logged_in = True
                    print("[로그인] 쿠키 로그인 성공")
                else:
                    print("[로그인] 쿠키 만료 — 재로그인 필요")
            except Exception as e:
                print(f"[로그인] 쿠키 로드 실패: {e}")

        # 1-2. 쿠키 실패 시 ID/PW 로그인 시도
        if not logged_in:
            driver.get("https://nid.naver.com/nidlogin.login")
            time.sleep(2)

            id_input = wait.until(EC.presence_of_element_located((By.ID, "id")))
            id_input.click()
            pyperclip.copy(naver_id)
            id_input.send_keys(Keys.CONTROL, "v")
            time.sleep(0.5)

            pw_input = driver.find_element(By.ID, "pw")
            pw_input.click()
            pyperclip.copy(naver_pw)
            pw_input.send_keys(Keys.CONTROL, "v")
            time.sleep(0.5)

            driver.find_element(By.ID, "log.login").click()
            time.sleep(5)

            current_url = driver.current_url
            if "nidlogin" not in current_url and "login" not in current_url.split("/")[-1]:
                logged_in = True
                print("[로그인] ID/PW 로그인 성공")
            else:
                # 캡차 등 차단 — 수동 로그인 대기 (GUI에서 안내)
                print("[로그인] 캡차 감지 — 60초 내 수동 로그인 대기...")
                for i in range(60):
                    time.sleep(1)
                    current_url = driver.current_url
                    if "nidlogin" not in current_url and "login" not in current_url.split("/")[-1]:
                        logged_in = True
                        print(f"[로그인] 수동 로그인 감지 ({i+1}초)")
                        break

        if not logged_in:
            raise Exception("네이버 로그인 실패: 캡차/2차인증으로 로그인할 수 없습니다. 쿠키를 갱신해주세요.")

        # 1-3. 로그인 성공 시 쿠키 저장 (다음에 재사용)
        try:
            cookies = driver.get_cookies()
            with open(COOKIE_FILE, "w", encoding="utf-8") as f:
                json.dump(cookies, f, ensure_ascii=False)
            print(f"[로그인] 쿠키 저장 완료 ({len(cookies)}개)")
        except:
            pass

        # 2. 블로그 글쓰기 페이지 이동
        driver.get("https://blog.naver.com/{}/postwrite".format(naver_id))
        time.sleep(5)
        # 에디터 로드 완료 대기 (SmartEditor 컨테이너가 나타날 때까지)
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".se-component.se-title"))
            )
            time.sleep(2)
        except:
            dbg("[에디터] SmartEditor 로드 대기 타임아웃 — 계속 진행")
            time.sleep(3)

        # 3. 이전 임시저장 글 팝업 처리 (취소 = 새 글 작성)
        try:
            cancel_btn = WebDriverWait(driver, 4).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(@class,'cancel')]"))
            )
            js_click(cancel_btn)
            time.sleep(2)
        except:
            pass

        # 3-1. 도움말 패널 닫기 (열려 있으면 발행 버튼 클릭 방해)
        try:
            help_close = driver.find_element(By.CSS_SELECTOR, ".se-help-panel-close-button")
            if help_close.is_displayed():
                js_click(help_close)
                time.sleep(1)
        except:
            pass

        # 4. 제목 입력
        try:
            title_el = None
            title_selectors = [
                ".se-title-text",
                ".se-title-text-paragraph",
                "[class*='title'] [contenteditable='true']",
                ".se-component.se-title .se-text-paragraph",
                "span.se-fs-",  # 제목 폰트 사이즈 클래스
            ]
            for sel in title_selectors:
                try:
                    title_el = WebDriverWait(driver, 8).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, sel))
                    )
                    dbg(f"[제목] 셀렉터 성공: {sel}")
                    break
                except:
                    dbg(f"[제목] 셀렉터 실패: {sel}")
                    continue
            if title_el is None:
                # 최후 수단: 첫 번째 contenteditable 요소 사용
                title_el = wait.until(EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, "[contenteditable='true']")
                ))
                dbg("[제목] 폴백: 첫 번째 contenteditable 사용")
            # JS 클릭 → ActionChains 클릭 폴백 (move_to_element 크래시 방지)
            try:
                driver.execute_script("arguments[0].scrollIntoView(true);", title_el)
                time.sleep(0.5)
                js_click(title_el)
            except:
                actions.move_to_element(title_el).click().perform()
            time.sleep(0.8)
            actions.key_down(Keys.CONTROL).send_keys("a").key_up(Keys.CONTROL).perform()
            time.sleep(0.2)
            paste(title)
            time.sleep(0.5)
        except Exception as e:
            # 디버그용 페이지 소스 저장
            try:
                dbg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug_title_error.html")
                with open(dbg_path, "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                dbg(f"[제목] 에러 디버그 HTML 저장: {dbg_path}")
            except:
                pass
            raise Exception(f"제목 입력 오류: {e}")

        # 5. 본문 입력 (단락별 블록 삽입)
        try:
            blocks = parse_html_to_blocks(content)

            paras = driver.find_elements(By.CSS_SELECTOR, ".se-text-paragraph")
            body_el = paras[1] if len(paras) >= 2 else paras[0]
            actions.move_to_element(body_el).click().perform()
            time.sleep(0.5)

            time.sleep(0.3)

            # 5-0b. 썸네일 이미지를 첫 번째 요소로 삽입 (→ 네이버 대표이미지 자동 지정)
            if use_thumbnail and thumbnail_bg_path:
                thumb_path = generate_thumbnail(
                    title, thumbnail_bg_path,
                    font_size=thumbnail_font_size,
                    text_color=thumbnail_text_color,
                )
                if not thumb_path:
                    raise Exception("썸네일 이미지 생성 실패 — 발행을 중단합니다.")
                upload_image(thumb_path)
                actions.send_keys(Keys.ENTER).perform()
                actions.send_keys(Keys.ENTER).perform()
                time.sleep(0.5)

            for block_type, text in blocks:
                if block_type == 'heading':
                    # 소제목: 굵게 + 텍스트 입력
                    human_paste(text)
                    actions.send_keys(Keys.HOME).perform()
                    time.sleep(random.uniform(0.2, 0.5))
                    actions.key_down(Keys.SHIFT).send_keys(Keys.END).key_up(Keys.SHIFT).perform()
                    time.sleep(random.uniform(0.1, 0.3))
                    actions.key_down(Keys.CONTROL).send_keys('b').key_up(Keys.CONTROL).perform()
                    time.sleep(random.uniform(0.1, 0.3))
                    actions.send_keys(Keys.END).perform()
                    actions.send_keys(Keys.ENTER).perform()
                    actions.send_keys(Keys.ENTER).perform()
                    # 소제목 다음 이미지 삽입 (나노바나나 → Unsplash → DALL-E 폴백)
                    if insert_images:
                        try:
                            img_path = None
                            # 1순위: 나노바나나 (Gemini)
                            if gemini_api_key and image_provider == "gemini":
                                img_path = fetch_gemini_image(text, gemini_api_key, openai_api_key=openai_api_key, blog_keyword=title)
                            # 2순위: Unsplash
                            if not img_path and unsplash_api_key:
                                img_path = fetch_unsplash_image(text, unsplash_api_key, openai_api_key=openai_api_key)
                            # 3순위: DALL-E (최후 폴백)
                            if not img_path and openai_api_key:
                                img_path = fetch_dalle_image(text, openai_api_key)
                            if not img_path:
                                dbg(f"[이미지] 이미지 가져오기 실패 (소제목: '{text}') — 건너뛰고 계속 진행")
                            else:
                                upload_image(img_path)
                                actions.send_keys(Keys.ENTER).perform()
                        except Exception as img_err:
                            dbg(f"[이미지] 이미지 삽입 중 오류 (소제목: '{text}'): {img_err} — 건너뛰고 계속 진행")

                elif block_type == 'quote':
                    insert_quote(text)

                elif block_type == 'divider':
                    insert_divider()

                elif block_type == 'paragraph_bold':
                    insert_bold_paragraph(text)

                elif block_type == 'paragraph_linked':
                    # text에 inner HTML이 담겨 있음
                    insert_mixed_paragraph(text)

                elif block_type == 'list_item':
                    human_paste('• ' + text)
                    actions.send_keys(Keys.ENTER).perform()

                else:  # paragraph — 문장마다 줄바꿈
                    sentences = re.split(r'(?<=[.?!])\s+', text.strip())
                    for sentence in sentences:
                        sentence = sentence.strip()
                        if not sentence:
                            continue
                        human_paste(sentence)
                        actions.send_keys(Keys.ENTER).perform()
                        time.sleep(random.uniform(0.3, 1.5))
                    actions.send_keys(Keys.ENTER).perform()  # 단락 뒤 빈 줄
                # 블록 간 랜덤 대기 (사람이 다음 내용을 생각하는 시간)
                time.sleep(random.uniform(1.0, 3.0))

            # 5-끝. 글 하단 요구사항정의서 링크 삽입
            actions.send_keys(Keys.ENTER).perform()
            time.sleep(0.5)
            actions.send_keys(Keys.ENTER).perform()
            time.sleep(0.3)
            # 커서를 새 빈 줄에 확실히 위치시키기 (이전 텍스트 짤림 방지)
            driver.execute_script("""
                var sel = window.getSelection();
                sel.removeAllRanges();
                var paras = document.querySelectorAll('.se-text-paragraph');
                if (paras.length > 0) {
                    var last = paras[paras.length - 1];
                    var range = document.createRange();
                    range.selectNodeContents(last);
                    range.collapse(false);
                    sel.addRange(range);
                }
            """)
            time.sleep(0.5)
            # CTA 텍스트와 링크를 분리 삽입 (링크 실패해도 텍스트는 보존)
            cta_display = '📋 요구사항 정의서 작성하기'
            paste(cta_display)
            time.sleep(0.5)
            for _ in range(4):
                actions.send_keys(Keys.ENTER).perform()
                time.sleep(0.2)
            time.sleep(0.3)
            paste(requirements_url)
            time.sleep(0.3)
            actions.send_keys(Keys.ENTER).perform()
            time.sleep(0.5)

            # 링크 삽입 검증 (여러 셀렉터로 확인, 경고만 — 발행은 진행)
            time.sleep(0.5)
            link_verified = False
            for _lsel in [
                '.se-main-container a[href]',
                '.se-main-container a[data-linkdata]',
                '.se-main-container .se-link',
                '.se-main-container a',
            ]:
                if driver.find_elements(By.CSS_SELECTOR, _lsel):
                    link_verified = True
                    dbg(f"[검증] 링크 확인됨: {_lsel}")
                    break
            if not link_verified:
                dbg("[검증] 경고: 링크 DOM 미감지 — 에디터 내부 모델에 존재할 수 있으므로 발행 계속 진행")

        except Exception as e:
            raise Exception(f"본문 입력 오류: {e}")

        time.sleep(1)

        # 6. 태그 입력
        if tags:
            try:
                tag_input = driver.find_element(By.CSS_SELECTOR, ".se-tag-input, [class*='tag'] input")
                tag_input.click()
                time.sleep(0.5)
                for tag in tags[:10]:
                    paste(tag)
                    actions.send_keys(Keys.ENTER).perform()
                    time.sleep(0.3)
            except:
                pass

        time.sleep(1)

        # 7. 도움말 패널이 열려 있으면 닫기 (발행 버튼 클릭 방해 방지)
        try:
            help_close = driver.find_element(By.CSS_SELECTOR, ".se-help-panel-close-button")
            if help_close.is_displayed():
                js_click(help_close)
                time.sleep(1)
        except:
            pass

        # 8. 발행 설정 패널 열기
        publish_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".publish_btn__m9KHH")))
        js_click(publish_btn)
        time.sleep(2)

        # 9. 발행 확인 버튼 클릭 (최대 2회 시도)
        for attempt in range(2):
            confirm_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".confirm_btn__WEaBq")))
            # ActionChains 클릭 → js_click 순으로 시도
            try:
                ActionChains(driver).move_to_element(confirm_btn).click().perform()
            except:
                js_click(confirm_btn)
            time.sleep(6)

            current_url = driver.current_url
            print(f"[발행검증] 시도 {attempt+1} - URL: {current_url}", flush=True)
            if "/postwrite" not in current_url:
                break
            # 첫 시도 실패 시 발행 패널 다시 열고 재시도
            if attempt == 0:
                print("[발행검증] 첫 시도 실패, 재시도...", flush=True)
                try:
                    publish_btn2 = driver.find_element(By.CSS_SELECTOR, ".publish_btn__m9KHH")
                    js_click(publish_btn2)
                    time.sleep(2)
                except:
                    pass

        # 10. 발행 성공 검증
        current_url = driver.current_url
        if "/postwrite" in current_url:
            err_msgs = []
            for sel in [".alert_text__eD4kv", ".error_msg", "[class*='alert']", "[class*='error']", ".toast_text"]:
                for el in driver.find_elements(By.CSS_SELECTOR, sel):
                    t = el.text.strip()
                    if t:
                        err_msgs.append(t)
            err_detail = "; ".join(err_msgs) if err_msgs else "발행 버튼 클릭 후 페이지 이동 없음"
            raise Exception(f"발행 실패: {err_detail}")

        print(f"[발행검증] 발행 성공 확인: {current_url}", flush=True)
        return True

    except Exception as e:
        raise e
    finally:
        if driver:
            try:
                driver.quit()
            except:
                pass


# ═══════════════════════════════════════════════════
#                    GUI 애플리케이션
# ═══════════════════════════════════════════════════

class NaverBlogAutoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📝 네이버 블로그 자동 포스팅 (SEO 최적화)")
        self.root.geometry("900x750")
        self.root.minsize(800, 650)
        self.root.configure(bg="#1a1a2e")
        
        self.config = load_config()
        self.history = load_history()
        self.generated_post = None
        self.series_posts = []
        self.is_running = False
        self.scheduler_running = False
        self.next_post_time = None
        self.schedule_keyword_index = 0

        # 기존 히스토리에서 키워드 초기화
        initialize_used_keywords_from_history()

        self._setup_styles()
        self._build_ui()
    
    def _setup_styles(self):
        """UI 스타일 설정"""
        style = ttk.Style()
        style.theme_use("clam")
        
        # 색상 정의
        self.colors = {
            "bg": "#1a1a2e",
            "surface": "#16213e",
            "surface2": "#0f3460",
            "accent": "#e94560",
            "accent2": "#00d2ff",
            "text": "#ffffff",
            "text2": "#a0a0b0",
            "success": "#00c853",
            "warning": "#ffc107",
            "input_bg": "#1e2a4a",
        }
        
        style.configure("Main.TFrame", background=self.colors["bg"])
        style.configure("Surface.TFrame", background=self.colors["surface"])
        style.configure("Title.TLabel", background=self.colors["bg"], foreground=self.colors["text"],
                       font=("맑은 고딕", 18, "bold"))
        style.configure("Header.TLabel", background=self.colors["surface"], foreground=self.colors["text"],
                       font=("맑은 고딕", 11, "bold"))
        style.configure("Body.TLabel", background=self.colors["surface"], foreground=self.colors["text2"],
                       font=("맑은 고딕", 9))
        style.configure("Status.TLabel", background=self.colors["bg"], foreground=self.colors["accent2"],
                       font=("맑은 고딕", 9))
        
        style.configure("Accent.TButton", background=self.colors["accent"], foreground="white",
                       font=("맑은 고딕", 10, "bold"), padding=(20, 10))
        style.map("Accent.TButton",
                 background=[("active", "#ff6b81"), ("disabled", "#555555")])
        
        style.configure("Secondary.TButton", background=self.colors["surface2"], foreground="white",
                       font=("맑은 고딕", 9), padding=(15, 8))
        style.map("Secondary.TButton",
                 background=[("active", "#1a5276")])
        
        style.configure("Custom.TNotebook", background=self.colors["bg"])
        style.configure("Custom.TNotebook.Tab", background=self.colors["surface"],
                       foreground=self.colors["text"], font=("맑은 고딕", 10), padding=(15, 8))
        style.map("Custom.TNotebook.Tab",
                 background=[("selected", self.colors["surface2"])],
                 foreground=[("selected", self.colors["accent2"])])
    
    def _build_ui(self):
        """메인 UI 구성"""
        # 상단 타이틀
        title_frame = ttk.Frame(self.root, style="Main.TFrame")
        title_frame.pack(fill="x", padx=20, pady=(15, 5))
        ttk.Label(title_frame, text="📝 네이버 블로그 자동 포스팅", style="Title.TLabel").pack(side="left")
        
        # 상태바
        self.status_var = tk.StringVar(value="⚡ 준비됨")
        ttk.Label(title_frame, textvariable=self.status_var, style="Status.TLabel").pack(side="right")
        
        # 탭 노트북
        self.notebook = ttk.Notebook(self.root, style="Custom.TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # 탭 1: 글 생성
        self._build_generate_tab()
        # 탭 2: 설정
        self._build_settings_tab()
        # 탭 3: 예약 발행
        self._build_schedule_tab()
        # 탭 4: 히스토리
        self._build_history_tab()
        # 탭 5: 도움말
        self._build_help_tab()
    
    def _build_generate_tab(self):
        """글 생성 탭"""
        tab = ttk.Frame(self.notebook, style="Main.TFrame")
        self.notebook.add(tab, text="  ✍️ 글 생성 & 포스팅  ")
        
        # 상단: 키워드 입력 영역
        input_frame = tk.Frame(tab, bg=self.colors["surface"], highlightthickness=1,
                              highlightbackground=self.colors["surface2"])
        input_frame.pack(fill="x", padx=10, pady=(10, 5))
        
        tk.Label(input_frame, text="🔍 키워드 / 주제", bg=self.colors["surface"],
                fg=self.colors["accent2"], font=("맑은 고딕", 11, "bold")).pack(anchor="w", padx=15, pady=(12, 3))
        
        self.keyword_entry = tk.Entry(input_frame, font=("맑은 고딕", 13),
                                      bg=self.colors["input_bg"], fg="white",
                                      insertbackground="white", relief="flat",
                                      highlightthickness=1, highlightcolor=self.colors["accent2"])
        self.keyword_entry.pack(fill="x", padx=15, pady=(0, 5), ipady=8)
        self.keyword_entry.insert(0, f"예: {CURRENT_YEAR} 최신 노트북 추천")
        self.keyword_entry.bind("<FocusIn>", lambda e: self._clear_placeholder(e, f"예: {CURRENT_YEAR} 최신 노트북 추천"))

        # 추천 키워드 버튼
        keyword_btn_frame = tk.Frame(input_frame, bg=self.colors["surface"])
        keyword_btn_frame.pack(fill="x", padx=15, pady=(0, 8))
        ttk.Button(keyword_btn_frame, text="💡 앱개발사 추천 키워드 보기",
                   style="Secondary.TButton",
                   command=self._show_keyword_suggestions).pack(side="right")

        tk.Label(input_frame, text="📝 추가 요청사항 (선택)", bg=self.colors["surface"],
                fg=self.colors["accent2"], font=("맑은 고딕", 10, "bold")).pack(anchor="w", padx=15, pady=(8, 3))
        
        self.additional_entry = tk.Entry(input_frame, font=("맑은 고딕", 11),
                                         bg=self.colors["input_bg"], fg="white",
                                         insertbackground="white", relief="flat",
                                         highlightthickness=1, highlightcolor=self.colors["accent2"])
        self.additional_entry.pack(fill="x", padx=15, pady=(0, 8), ipady=6)
        self.additional_entry.insert(0, "예: 가성비 위주로 작성, 비교표 포함")
        self.additional_entry.bind("<FocusIn>", lambda e: self._clear_placeholder(e, "예: 가성비 위주로 작성, 비교표 포함"))

        # 옵션 영역 (스타일 + 경쟁분석)
        option_frame = tk.Frame(input_frame, bg=self.colors["surface"])
        option_frame.pack(fill="x", padx=15, pady=(0, 12))

        tk.Label(option_frame, text="✏️ 글 스타일:", bg=self.colors["surface"],
                fg=self.colors["accent2"], font=("맑은 고딕", 10, "bold")).pack(side="left")
        self.style_var = tk.StringVar(value=self.config.get("writing_style", "기본 (에세이형)"))
        style_combo = ttk.Combobox(option_frame, textvariable=self.style_var,
                                   values=list(STYLE_PRESETS.keys()), state="readonly", width=18)
        style_combo.pack(side="left", padx=(5, 15))

        self.competitor_var = tk.BooleanVar(value=self.config.get("auto_competitor_analysis", False))
        tk.Checkbutton(option_frame, text="🔍 경쟁 글 분석 반영", variable=self.competitor_var,
                      bg=self.colors["surface"], fg=self.colors["text"],
                      selectcolor=self.colors["input_bg"], activebackground=self.colors["surface"],
                      font=("맑은 고딕", 10)).pack(side="left")

        # 버튼 영역
        btn_frame = tk.Frame(tab, bg=self.colors["bg"])
        btn_frame.pack(fill="x", padx=10, pady=5)

        self.generate_btn = ttk.Button(btn_frame, text="🤖 AI 글 생성",
                                       style="Accent.TButton", command=self._on_generate)
        self.generate_btn.pack(side="left", padx=(0, 10))

        self.series_btn = ttk.Button(btn_frame, text="📚 시리즈 생성",
                                     style="Accent.TButton", command=self._on_generate_series)
        self.series_btn.pack(side="left", padx=(0, 10))

        self.post_btn = ttk.Button(btn_frame, text="🚀 네이버에 포스팅",
                                   style="Secondary.TButton", command=self._on_post, state="disabled")
        self.post_btn.pack(side="left", padx=(0, 10))

        self.save_btn = ttk.Button(btn_frame, text="💾 글 저장",
                                   style="Secondary.TButton", command=self._on_save, state="disabled")
        self.save_btn.pack(side="left")
        
        # 프로그레스바
        self.progress = ttk.Progressbar(tab, mode="indeterminate", length=300)
        self.progress.pack(fill="x", padx=10, pady=(5, 0))
        
        # 미리보기 영역
        preview_frame = tk.Frame(tab, bg=self.colors["surface"], highlightthickness=1,
                                highlightbackground=self.colors["surface2"])
        preview_frame.pack(fill="both", expand=True, padx=10, pady=(5, 10))
        
        tk.Label(preview_frame, text="👁️ 미리보기", bg=self.colors["surface"],
                fg=self.colors["accent2"], font=("맑은 고딕", 10, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        
        self.preview_text = scrolledtext.ScrolledText(
            preview_frame, font=("맑은 고딕", 10),
            bg=self.colors["input_bg"], fg="white",
            insertbackground="white", relief="flat",
            wrap="word", height=12
        )
        self.preview_text.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        self.preview_text.insert("1.0", "AI가 생성한 글이 여기에 표시됩니다.\n\n"
                                        "1️⃣ 키워드를 입력하세요\n"
                                        "2️⃣ 'AI 글 생성' 버튼을 클릭하세요\n"
                                        "3️⃣ 미리보기를 확인하고 수정하세요\n"
                                        "4️⃣ '네이버에 포스팅' 버튼으로 업로드하세요")
        self.preview_text.config(state="disabled")
    
    def _build_settings_tab(self):
        """설정 탭"""
        tab = ttk.Frame(self.notebook, style="Main.TFrame")
        self.notebook.add(tab, text="  ⚙️ 설정  ")
        
        # 스크롤 캔버스
        canvas = tk.Canvas(tab, bg=self.colors["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.colors["bg"])
        
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        # ── AI 설정 ──
        ai_frame = tk.LabelFrame(scroll_frame, text=" 🤖 AI 설정 ", bg=self.colors["surface"],
                                 fg=self.colors["accent2"], font=("맑은 고딕", 11, "bold"),
                                 labelanchor="nw", padx=15, pady=10)
        ai_frame.pack(fill="x", padx=5, pady=(5, 10))
        
        # AI 선택
        tk.Label(ai_frame, text="AI 엔진 선택:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=0, column=0, sticky="w", pady=5)
        self.ai_var = tk.StringVar(value=self.config["ai_provider"])
        ai_combo = ttk.Combobox(ai_frame, textvariable=self.ai_var, 
                               values=["openai", "claude"], state="readonly", width=20)
        ai_combo.grid(row=0, column=1, sticky="w", padx=10, pady=5)
        
        # OpenAI API Key
        tk.Label(ai_frame, text="OpenAI API Key:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=1, column=0, sticky="w", pady=5)
        self.openai_key_entry = tk.Entry(ai_frame, show="•", width=45,
                                         bg=self.colors["input_bg"], fg="white",
                                         insertbackground="white", relief="flat")
        self.openai_key_entry.grid(row=1, column=1, sticky="w", padx=10, pady=5, ipady=4)
        self.openai_key_entry.insert(0, self.config["openai_api_key"])
        
        # Claude API Key
        tk.Label(ai_frame, text="Claude API Key:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=2, column=0, sticky="w", pady=5)
        self.claude_key_entry = tk.Entry(ai_frame, show="•", width=45,
                                         bg=self.colors["input_bg"], fg="white",
                                         insertbackground="white", relief="flat")
        self.claude_key_entry.grid(row=2, column=1, sticky="w", padx=10, pady=5, ipady=4)
        self.claude_key_entry.insert(0, self.config["claude_api_key"])
        
        # 모델 선택
        tk.Label(ai_frame, text="OpenAI 모델:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=3, column=0, sticky="w", pady=5)
        self.openai_model_var = tk.StringVar(value=self.config["openai_model"])
        ttk.Combobox(ai_frame, textvariable=self.openai_model_var,
                    values=["gpt-4o", "gpt-4o-mini", "gpt-4-turbo"], 
                    state="readonly", width=20).grid(row=3, column=1, sticky="w", padx=10, pady=5)
        
        tk.Label(ai_frame, text="Claude 모델:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=4, column=0, sticky="w", pady=5)
        self.claude_model_var = tk.StringVar(value=self.config["claude_model"])
        ttk.Combobox(ai_frame, textvariable=self.claude_model_var,
                    values=["claude-sonnet-4-20250514", "claude-haiku-4-5-20251001", "claude-opus-4-5-20250918"],
                    state="readonly", width=30).grid(row=4, column=1, sticky="w", padx=10, pady=5)
        
        # ── 네이버 계정 설정 ──
        naver_frame = tk.LabelFrame(scroll_frame, text=" 🌐 네이버 계정 ", bg=self.colors["surface"],
                                    fg=self.colors["accent2"], font=("맑은 고딕", 11, "bold"),
                                    labelanchor="nw", padx=15, pady=10)
        naver_frame.pack(fill="x", padx=5, pady=(0, 10))
        
        tk.Label(naver_frame, text="네이버 ID:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=0, column=0, sticky="w", pady=5)
        self.naver_id_entry = tk.Entry(naver_frame, width=30,
                                       bg=self.colors["input_bg"], fg="white",
                                       insertbackground="white", relief="flat")
        self.naver_id_entry.grid(row=0, column=1, sticky="w", padx=10, pady=5, ipady=4)
        self.naver_id_entry.insert(0, self.config["naver_id"])
        
        tk.Label(naver_frame, text="네이버 PW:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=1, column=0, sticky="w", pady=5)
        self.naver_pw_entry = tk.Entry(naver_frame, show="•", width=30,
                                       bg=self.colors["input_bg"], fg="white",
                                       insertbackground="white", relief="flat")
        self.naver_pw_entry.grid(row=1, column=1, sticky="w", padx=10, pady=5, ipady=4)
        self.naver_pw_entry.insert(0, self.config["naver_pw"])
        
        tk.Label(naver_frame, text="⚠️ 네이버 2단계 인증이 꺼져 있어야 합니다",
                bg=self.colors["surface"], fg=self.colors["warning"],
                font=("맑은 고딕", 9)).grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 5))
        
        # ── SEO 설정 ──
        seo_frame = tk.LabelFrame(scroll_frame, text=" 📊 SEO 설정 ", bg=self.colors["surface"],
                                  fg=self.colors["accent2"], font=("맑은 고딕", 11, "bold"),
                                  labelanchor="nw", padx=15, pady=10)
        seo_frame.pack(fill="x", padx=5, pady=(0, 10))
        
        tk.Label(seo_frame, text="카테고리:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=0, column=0, sticky="w", pady=5)
        self.category_var = tk.StringVar(value=self.config["category"])
        ttk.Combobox(seo_frame, textvariable=self.category_var,
                    values=["IT/테크", "건강/다이어트", "재테크/부업", "맛집/카페",
                           "육아/교육", "뷰티/패션", "여행", "인테리어", "자동차", "기타"],
                    state="readonly", width=20).grid(row=0, column=1, sticky="w", padx=10, pady=5)
        
        tk.Label(seo_frame, text="SEO 최적화 수준:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=1, column=0, sticky="w", pady=5)
        self.seo_var = tk.StringVar(value=self.config["seo_level"])
        ttk.Combobox(seo_frame, textvariable=self.seo_var,
                    values=["high", "medium", "low"],
                    state="readonly", width=20).grid(row=1, column=1, sticky="w", padx=10, pady=5)
        
        self.auto_tags_var = tk.BooleanVar(value=self.config["auto_tags"])
        tk.Checkbutton(seo_frame, text="태그 자동 생성", variable=self.auto_tags_var,
                      bg=self.colors["surface"], fg=self.colors["text"],
                      selectcolor=self.colors["input_bg"], activebackground=self.colors["surface"],
                      font=("맑은 고딕", 10)).grid(row=2, column=0, columnspan=2, sticky="w", pady=5)

        # 글 스타일 기본값
        tk.Label(seo_frame, text="기본 글 스타일:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=3, column=0, sticky="w", pady=5)
        self.default_style_var = tk.StringVar(value=self.config.get("writing_style", "기본 (에세이형)"))
        ttk.Combobox(seo_frame, textvariable=self.default_style_var,
                    values=list(STYLE_PRESETS.keys()), state="readonly", width=20
                    ).grid(row=3, column=1, sticky="w", padx=10, pady=5)

        # 경쟁 분석 기본값
        self.default_competitor_var = tk.BooleanVar(value=self.config.get("auto_competitor_analysis", False))
        tk.Checkbutton(seo_frame, text="경쟁 글 분석 자동 반영 (예약 발행 시)", variable=self.default_competitor_var,
                      bg=self.colors["surface"], fg=self.colors["text"],
                      selectcolor=self.colors["input_bg"], activebackground=self.colors["surface"],
                      font=("맑은 고딕", 10)).grid(row=4, column=0, columnspan=2, sticky="w", pady=5)

        # UTM 파라미터
        self.use_utm_var = tk.BooleanVar(value=self.config.get("use_utm", True))
        tk.Checkbutton(seo_frame, text="UTM 파라미터 자동 추가 (링크 유입 추적)", variable=self.use_utm_var,
                      bg=self.colors["surface"], fg=self.colors["text"],
                      selectcolor=self.colors["input_bg"], activebackground=self.colors["surface"],
                      font=("맑은 고딕", 10)).grid(row=5, column=0, columnspan=2, sticky="w", pady=5)

        # ── 이미지 설정 ──
        image_frame = tk.LabelFrame(scroll_frame, text=" 🖼️ 이미지 자동 삽입 ",
                                    bg=self.colors["surface"], fg=self.colors["accent2"],
                                    font=("맑은 고딕", 11, "bold"), labelanchor="nw", padx=15, pady=10)
        image_frame.pack(fill="x", padx=5, pady=(0, 10))

        self.insert_images_var = tk.BooleanVar(value=self.config.get("insert_images", False))
        tk.Checkbutton(image_frame, text="단락별 이미지 자동 삽입 (소제목마다 관련 이미지 추가)",
                      variable=self.insert_images_var,
                      bg=self.colors["surface"], fg=self.colors["text"],
                      selectcolor=self.colors["input_bg"], activebackground=self.colors["surface"],
                      font=("맑은 고딕", 10)).grid(row=0, column=0, columnspan=2, sticky="w", pady=5)

        tk.Label(image_frame, text="이미지 생성 엔진:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=1, column=0, sticky="w", pady=5)
        self.image_provider_var = tk.StringVar(value=self.config.get("image_provider", "gemini"))
        ttk.Combobox(image_frame, textvariable=self.image_provider_var,
                    values=["gemini", "unsplash", "dalle"], state="readonly", width=20
                    ).grid(row=1, column=1, sticky="w", padx=10, pady=5)

        tk.Label(image_frame, text="Gemini API Key:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=2, column=0, sticky="w", pady=5)
        self.gemini_key_entry = tk.Entry(image_frame, show="•", width=45,
                                         bg=self.colors["input_bg"], fg="white",
                                         insertbackground="white", relief="flat")
        self.gemini_key_entry.grid(row=2, column=1, sticky="w", padx=10, pady=5, ipady=4)
        self.gemini_key_entry.insert(0, self.config.get("gemini_api_key", ""))

        tk.Label(image_frame, text="Unsplash API Key:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=3, column=0, sticky="w", pady=5)
        self.unsplash_key_entry = tk.Entry(image_frame, show="•", width=45,
                                           bg=self.colors["input_bg"], fg="white",
                                           insertbackground="white", relief="flat")
        self.unsplash_key_entry.grid(row=3, column=1, sticky="w", padx=10, pady=5, ipady=4)
        self.unsplash_key_entry.insert(0, self.config.get("unsplash_api_key", ""))

        tk.Label(image_frame, text="※ Gemini: 나노바나나 AI 이미지 | Unsplash: 무료 사진 | DALL-E: OpenAI 이미지",
                bg=self.colors["surface"], fg=self.colors["text2"],
                font=("맑은 고딕", 9)).grid(row=4, column=0, columnspan=2, sticky="w")

        # ── 썸네일 자동 생성 ──
        thumb_frame = tk.LabelFrame(scroll_frame, text=" 🖼️ 썸네일 자동 생성 ",
                                    bg=self.colors["surface"], fg=self.colors["accent2"],
                                    font=("맑은 고딕", 11, "bold"), labelanchor="nw", padx=15, pady=10)
        thumb_frame.pack(fill="x", padx=5, pady=(0, 10))

        self.use_thumbnail_var = tk.BooleanVar(value=self.config.get("use_thumbnail", True))
        tk.Checkbutton(thumb_frame, text="포스팅마다 썸네일(대표이미지) 자동 생성",
                      variable=self.use_thumbnail_var,
                      bg=self.colors["surface"], fg=self.colors["text"],
                      selectcolor=self.colors["input_bg"], activebackground=self.colors["surface"],
                      font=("맑은 고딕", 10)).grid(row=0, column=0, columnspan=3, sticky="w", pady=5)

        tk.Label(thumb_frame, text="배경 이미지:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=1, column=0, sticky="w", pady=5)
        self.thumb_bg_var = tk.StringVar(value=self.config.get("thumbnail_bg_path", ""))
        thumb_bg_entry = tk.Entry(thumb_frame, textvariable=self.thumb_bg_var, width=35,
                                  bg=self.colors["input_bg"], fg="white",
                                  insertbackground="white", relief="flat")
        thumb_bg_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5, ipady=4)
        ttk.Button(thumb_frame, text="찾기", style="Secondary.TButton",
                   command=lambda: self.thumb_bg_var.set(
                       filedialog.askopenfilename(
                           title="배경 이미지 선택",
                           filetypes=[("이미지", "*.png *.jpg *.jpeg"), ("모든 파일", "*.*")]
                       ) or self.thumb_bg_var.get()
                   )).grid(row=1, column=2, padx=5, pady=5)

        tk.Label(thumb_frame, text="폰트 크기:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=2, column=0, sticky="w", pady=5)
        self.thumb_font_size_var = tk.IntVar(value=self.config.get("thumbnail_font_size", 32))
        tk.Spinbox(thumb_frame, from_=16, to=60, textvariable=self.thumb_font_size_var, width=6,
                   bg=self.colors["input_bg"], fg="white", insertbackground="white",
                   buttonbackground=self.colors["surface2"]).grid(row=2, column=1, sticky="w", padx=5, pady=5)

        tk.Label(thumb_frame, text="텍스트 색상:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=3, column=0, sticky="w", pady=5)
        self.thumb_color_var = tk.StringVar(value=self.config.get("thumbnail_text_color", "#FFFFFF"))
        tk.Entry(thumb_frame, textvariable=self.thumb_color_var, width=10,
                 bg=self.colors["input_bg"], fg="white",
                 insertbackground="white", relief="flat").grid(row=3, column=1, sticky="w", padx=5, pady=5, ipady=4)
        tk.Label(thumb_frame, text="예: #FFFFFF (흰색), #FFD700 (금색)",
                bg=self.colors["surface"], fg=self.colors["text2"],
                font=("맑은 고딕", 9)).grid(row=3, column=2, sticky="w", padx=5)

        # 저장 버튼
        save_settings_btn = ttk.Button(scroll_frame, text="💾 설정 저장",
                                       style="Accent.TButton", command=self._save_settings)
        save_settings_btn.pack(pady=15)
    
    def _build_schedule_tab(self):
        """예약 자동 포스팅 탭"""
        tab = ttk.Frame(self.notebook, style="Main.TFrame")
        self.notebook.add(tab, text="  ⏰ 예약 발행  ")

        # 스크롤 캔버스
        canvas = tk.Canvas(tab, bg=self.colors["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.colors["bg"])

        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")

        # ── 발행 시간 설정 ──
        time_frame = tk.LabelFrame(scroll_frame, text=" ⏰ 발행 시간 설정 ", bg=self.colors["surface"],
                                   fg=self.colors["accent2"], font=("맑은 고딕", 11, "bold"),
                                   labelanchor="nw", padx=15, pady=10)
        time_frame.pack(fill="x", padx=5, pady=(5, 10))

        tk.Label(time_frame, text="발행 시각:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=0, column=0, sticky="w", pady=8)

        time_input_frame = tk.Frame(time_frame, bg=self.colors["surface"])
        time_input_frame.grid(row=0, column=1, sticky="w", padx=10, pady=8)

        self.schedule_hour_var = tk.IntVar(value=self.config.get("schedule_hour", 9))
        tk.Spinbox(time_input_frame, from_=0, to=23, textvariable=self.schedule_hour_var, width=4,
                   bg=self.colors["input_bg"], fg="white", insertbackground="white",
                   buttonbackground=self.colors["surface2"],
                   font=("맑은 고딕", 12)).pack(side="left")
        tk.Label(time_input_frame, text=" 시  ", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 11)).pack(side="left")

        self.schedule_minute_var = tk.IntVar(value=self.config.get("schedule_minute", 0))
        tk.Spinbox(time_input_frame, from_=0, to=59, textvariable=self.schedule_minute_var, width=4,
                   bg=self.colors["input_bg"], fg="white", insertbackground="white",
                   buttonbackground=self.colors["surface2"],
                   font=("맑은 고딕", 12)).pack(side="left")
        tk.Label(time_input_frame, text=" 분", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 11)).pack(side="left")

        tk.Label(time_frame, text="발행 간격:", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 10)).grid(row=1, column=0, sticky="w", pady=8)

        interval_frame = tk.Frame(time_frame, bg=self.colors["surface"])
        interval_frame.grid(row=1, column=1, sticky="w", padx=10, pady=8)

        self.schedule_interval_var = tk.IntVar(value=self.config.get("schedule_interval_days", 1))
        tk.Spinbox(interval_frame, from_=1, to=30, textvariable=self.schedule_interval_var, width=4,
                   bg=self.colors["input_bg"], fg="white", insertbackground="white",
                   buttonbackground=self.colors["surface2"],
                   font=("맑은 고딕", 12)).pack(side="left")
        tk.Label(interval_frame, text=" 일마다 1회 포스팅", bg=self.colors["surface"],
                fg=self.colors["text"], font=("맑은 고딕", 11)).pack(side="left")

        tk.Label(time_frame,
                text="예) 간격 1 → 매일 / 간격 2 → 이틀마다 / 간격 7 → 매주",
                bg=self.colors["surface"], fg=self.colors["text2"],
                font=("맑은 고딕", 9)).grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 5))

        # ── 키워드 목록 ──
        keyword_frame = tk.LabelFrame(scroll_frame, text=" 🔍 키워드 목록 (줄바꿈으로 구분) ",
                                      bg=self.colors["surface"],
                                      fg=self.colors["accent2"], font=("맑은 고딕", 11, "bold"),
                                      labelanchor="nw", padx=15, pady=10)
        keyword_frame.pack(fill="x", padx=5, pady=(0, 10))

        tk.Label(keyword_frame,
                text="한 줄에 키워드 하나씩 입력하세요. 위에서부터 순서대로 포스팅됩니다.",
                bg=self.colors["surface"], fg=self.colors["text2"],
                font=("맑은 고딕", 9)).pack(anchor="w", pady=(0, 5))

        self.schedule_keywords_text = scrolledtext.ScrolledText(
            keyword_frame, font=("맑은 고딕", 10),
            bg=self.colors["input_bg"], fg="white",
            insertbackground="white", relief="flat",
            wrap="word", height=8
        )
        self.schedule_keywords_text.pack(fill="x", pady=(0, 5))

        saved_keywords = self.config.get("schedule_keywords", [])
        if saved_keywords:
            self.schedule_keywords_text.insert("1.0", "\n".join(saved_keywords))

        # ── 예약 상태 표시 ──
        status_frame = tk.LabelFrame(scroll_frame, text=" 📅 예약 상태 ", bg=self.colors["surface"],
                                     fg=self.colors["accent2"], font=("맑은 고딕", 11, "bold"),
                                     labelanchor="nw", padx=15, pady=10)
        status_frame.pack(fill="x", padx=5, pady=(0, 10))

        self.schedule_status_var = tk.StringVar(value="⏸ 대기 중")
        tk.Label(status_frame, textvariable=self.schedule_status_var, bg=self.colors["surface"],
                fg=self.colors["warning"], font=("맑은 고딕", 10, "bold")).pack(anchor="w", pady=3)

        self.next_time_var = tk.StringVar(value="다음 발행: -")
        tk.Label(status_frame, textvariable=self.next_time_var, bg=self.colors["surface"],
                fg=self.colors["accent2"], font=("맑은 고딕", 10)).pack(anchor="w", pady=3)

        self.schedule_log_text = scrolledtext.ScrolledText(
            status_frame, font=("맑은 고딕", 9),
            bg=self.colors["input_bg"], fg=self.colors["text2"],
            insertbackground="white", relief="flat",
            wrap="word", height=5, state="disabled"
        )
        self.schedule_log_text.pack(fill="x", pady=(5, 0))

        # ── 시작/중지 버튼 ──
        btn_frame = tk.Frame(scroll_frame, bg=self.colors["bg"])
        btn_frame.pack(pady=15)

        self.schedule_start_btn = ttk.Button(btn_frame, text="🚀 예약 시작",
                                             style="Accent.TButton", command=self._start_schedule)
        self.schedule_start_btn.pack(side="left", padx=10)

        self.schedule_stop_btn = ttk.Button(btn_frame, text="⏹ 예약 중지",
                                            style="Secondary.TButton", command=self._stop_schedule,
                                            state="disabled")
        self.schedule_stop_btn.pack(side="left", padx=10)

        # ── Windows 작업 스케줄러 버튼 ──
        schtask_frame = tk.LabelFrame(scroll_frame, text=" 🖥 Windows 작업 스케줄러 (PC 꺼도 자동 실행) ",
                                      bg=self.colors["surface"],
                                      fg=self.colors["accent2"], font=("맑은 고딕", 11, "bold"),
                                      labelanchor="nw", padx=15, pady=10)
        schtask_frame.pack(fill="x", padx=5, pady=(0, 10))

        tk.Label(schtask_frame,
                text="등록하면 프로그램을 꺼도 지정 시각에 자동 실행됩니다. (PC는 켜져 있어야 함)",
                bg=self.colors["surface"], fg=self.colors["text2"],
                font=("맑은 고딕", 9)).pack(anchor="w", pady=(0, 8))

        schtask_btn_frame = tk.Frame(schtask_frame, bg=self.colors["surface"])
        schtask_btn_frame.pack(anchor="w")

        ttk.Button(schtask_btn_frame, text="📅 작업 스케줄러 등록",
                   style="Accent.TButton", command=self._register_task_scheduler).pack(side="left", padx=(0, 10))
        ttk.Button(schtask_btn_frame, text="🗑 등록 해제",
                   style="Secondary.TButton", command=self._unregister_task_scheduler).pack(side="left")

    def _start_schedule(self):
        """예약 발행 시작"""
        keywords_text = self.schedule_keywords_text.get("1.0", "end").strip()
        keywords = [k.strip() for k in keywords_text.splitlines() if k.strip()]

        if not keywords:
            messagebox.showwarning("키워드 없음", "키워드 목록을 입력해주세요.")
            return

        naver_id = self.naver_id_entry.get() if hasattr(self, 'naver_id_entry') else self.config["naver_id"]
        naver_pw = self.naver_pw_entry.get() if hasattr(self, 'naver_pw_entry') else self.config["naver_pw"]

        if not naver_id or not naver_pw:
            messagebox.showwarning("계정 필요", "설정 탭에서 네이버 계정 정보를 입력해주세요.")
            return

        self.config["schedule_hour"] = self.schedule_hour_var.get()
        self.config["schedule_minute"] = self.schedule_minute_var.get()
        self.config["schedule_interval_days"] = self.schedule_interval_var.get()
        self.config["schedule_keywords"] = keywords
        save_config(self.config)

        self.schedule_keyword_index = 0
        self.scheduler_running = True
        self.next_post_time = self._calc_next_post_time()
        self._update_next_time_label()

        self.schedule_start_btn.config(state="disabled")
        self.schedule_stop_btn.config(state="normal")
        self.schedule_status_var.set("✅ 예약 발행 실행 중")
        self._schedule_log(
            f"예약 시작 | 키워드 {len(keywords)}개 | "
            f"매 {self.config['schedule_interval_days']}일 "
            f"{self.config['schedule_hour']:02d}:{self.config['schedule_minute']:02d} 발행"
        )

        threading.Thread(target=self._scheduler_loop, daemon=True).start()

    def _stop_schedule(self):
        """예약 발행 중지"""
        self.scheduler_running = False
        self.next_post_time = None
        self.schedule_start_btn.config(state="normal")
        self.schedule_stop_btn.config(state="disabled")
        self.schedule_status_var.set("⏸ 대기 중")
        self.next_time_var.set("다음 발행: -")
        self._schedule_log("예약 발행 중지됨")

    def _register_task_scheduler(self):
        """Windows 작업 스케줄러에 예약 등록"""
        keywords_text = self.schedule_keywords_text.get("1.0", "end").strip()
        keywords = [k.strip() for k in keywords_text.splitlines() if k.strip()]
        if not keywords:
            messagebox.showwarning("키워드 없음", "키워드 목록을 입력해주세요.")
            return

        self.config["schedule_hour"] = self.schedule_hour_var.get()
        self.config["schedule_minute"] = self.schedule_minute_var.get()
        self.config["schedule_interval_days"] = self.schedule_interval_var.get()
        self.config["schedule_keywords"] = keywords
        save_config(self.config)

        hour = self.config["schedule_hour"]
        minute = self.config["schedule_minute"]
        interval = self.config["schedule_interval_days"]
        start_time = f"{hour:02d}:{minute:02d}"

        python_exe = sys.executable.replace("python.exe", "pythonw.exe")
        if not os.path.exists(python_exe):
            python_exe = sys.executable
        script_path = os.path.abspath(__file__)

        cmd = (
            f'schtasks /create /tn "{TASK_NAME}" '
            f'/tr "\\"{python_exe}\\" \\"{script_path}\\" --run-schedule" '
            f'/sc DAILY /mo {interval} /st {start_time} /f'
        )
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                self._schedule_log(f"✅ 작업 스케줄러 등록 완료 | 매 {interval}일 {start_time} 실행")
                messagebox.showinfo(
                    "등록 완료",
                    f"Windows 작업 스케줄러에 등록되었습니다!\n\n"
                    f"• 실행 시각: 매 {interval}일 {start_time}\n"
                    f"• 컴퓨터가 켜져 있으면 자동 실행됩니다\n"
                    f"• 작업 이름: {TASK_NAME}"
                )
            else:
                raise Exception(result.stderr or result.stdout)
        except Exception as e:
            messagebox.showerror("등록 실패", f"작업 스케줄러 등록 실패:\n{e}")

    def _unregister_task_scheduler(self):
        """Windows 작업 스케줄러에서 예약 해제"""
        if not messagebox.askyesno("해제 확인", f"작업 스케줄러 '{TASK_NAME}' 등록을 해제할까요?"):
            return
        cmd = f'schtasks /delete /tn "{TASK_NAME}" /f'
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                self._schedule_log("🗑 작업 스케줄러 등록 해제됨")
                messagebox.showinfo("해제 완료", "작업 스케줄러 등록이 해제되었습니다.")
            else:
                raise Exception(result.stderr or result.stdout)
        except Exception as e:
            messagebox.showerror("해제 실패", f"작업 스케줄러 해제 실패:\n{e}")

    def _calc_next_post_time(self):
        """다음 발행 시간 계산"""
        now = datetime.datetime.now()
        target = now.replace(
            hour=self.config["schedule_hour"],
            minute=self.config["schedule_minute"],
            second=0, microsecond=0
        )
        interval = self.config.get("schedule_interval_days", 1)
        if target <= now:
            target += datetime.timedelta(days=interval)
        return target

    def _update_next_time_label(self):
        """다음 발행 시간 레이블 업데이트"""
        if self.next_post_time:
            self.next_time_var.set(f"다음 발행: {self.next_post_time.strftime('%Y-%m-%d %H:%M')}")
        else:
            self.next_time_var.set("다음 발행: -")

    def _schedule_log(self, msg):
        """예약 발행 로그 추가"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_line = f"[{timestamp}] {msg}\n"
        self.schedule_log_text.config(state="normal")
        self.schedule_log_text.insert("end", log_line)
        self.schedule_log_text.see("end")
        self.schedule_log_text.config(state="disabled")

    def _scheduler_loop(self):
        """예약 발행 루프 (백그라운드 스레드)"""
        while self.scheduler_running:
            now = datetime.datetime.now()
            if self.next_post_time and now >= self.next_post_time:
                keywords = self.config.get("schedule_keywords", [])
                if not keywords:
                    self.root.after(0, lambda: self._schedule_log("⚠️ 키워드 목록이 비어있습니다."))
                    self.root.after(0, self._stop_schedule)
                    break

                keyword = keywords[self.schedule_keyword_index % len(keywords)]
                self.schedule_keyword_index += 1

                self.root.after(0, lambda k=keyword: self._schedule_log(f"▶ 자동 포스팅 시작: {k}"))
                self.root.after(0, lambda: self.status_var.set("⏰ 예약 자동 포스팅 중..."))

                self._auto_generate_and_post(keyword)

                interval = self.config.get("schedule_interval_days", 1)
                self.next_post_time = self.next_post_time + datetime.timedelta(days=interval)
                self.root.after(0, self._update_next_time_label)

            time.sleep(30)

    def _auto_generate_and_post(self, keyword):
        """자동 글 생성 및 포스팅"""
        # 중복 키워드 체크
        if is_keyword_used(keyword):
            self.root.after(0, lambda k=keyword: self._schedule_log(f"⚠ 중복 키워드 건너뜀: {k}"))
            return

        # 스타일 및 경쟁 분석
        style = STYLE_PRESETS.get(self.config.get("writing_style", "기본 (에세이형)"), "")
        competitor_data = ""
        if self.config.get("auto_competitor_analysis", False):
            competitor_data = analyze_competitor_posts(keyword)
        gen_kwargs = {"style": style, "competitor_data": competitor_data}

        provider = self.config["ai_provider"]
        result = None

        if provider == "openai":
            api_key = self.config.get("openai_api_key", "")
            if not api_key:
                self.root.after(0, lambda: self._schedule_log("❌ OpenAI API 키가 없습니다."))
                return
            try:
                result = generate_with_openai(api_key, self.config["openai_model"], keyword, self.config["category"], "", **gen_kwargs)
            except Exception as e:
                if self.config.get("claude_api_key"):
                    self.root.after(0, lambda err=e: self._schedule_log(f"⚠ OpenAI 실패 → Claude로 자동 전환: {err}"))
                    try:
                        result = generate_with_claude(self.config["claude_api_key"], self.config["claude_model"], keyword, self.config["category"], "", **gen_kwargs)
                    except Exception as e2:
                        self.root.after(0, lambda err=e2: self._schedule_log(f"❌ Claude도 실패: {err}"))
                        return
                else:
                    self.root.after(0, lambda err=e: self._schedule_log(f"❌ 글 생성 실패: {err}"))
                    return
        else:
            api_key = self.config.get("claude_api_key", "")
            if not api_key:
                self.root.after(0, lambda: self._schedule_log("❌ Claude API 키가 없습니다."))
                return
            try:
                result = generate_with_claude(api_key, self.config["claude_model"], keyword, self.config["category"], "", **gen_kwargs)
            except Exception as e:
                if self.config.get("openai_api_key"):
                    self.root.after(0, lambda err=e: self._schedule_log(f"⚠ Claude 실패 → OpenAI로 자동 전환: {err}"))
                    try:
                        result = generate_with_openai(self.config["openai_api_key"], self.config["openai_model"], keyword, self.config["category"], "", **gen_kwargs)
                    except Exception as e2:
                        self.root.after(0, lambda err=e2: self._schedule_log(f"❌ OpenAI도 실패: {err}"))
                        return
                else:
                    self.root.after(0, lambda err=e: self._schedule_log(f"❌ 글 생성 실패: {err}"))
                    return

        result["keyword"] = keyword

        naver_id = self.config["naver_id"]
        naver_pw = self.config["naver_pw"]

        try:
            post_to_naver_blog(
                naver_id, naver_pw,
                result["title"],
                result["content"],
                result.get("tags", []),
                unsplash_api_key=self.config.get("unsplash_api_key", ""),
                insert_images=self.config.get("insert_images", False),
                openai_api_key=self.config.get("openai_api_key", ""),
                use_thumbnail=self.config.get("use_thumbnail", False),
                thumbnail_bg_path=self.config.get("thumbnail_bg_path", ""),
                thumbnail_font_size=self.config.get("thumbnail_font_size", 32),
                thumbnail_text_color=self.config.get("thumbnail_text_color", "#FFFFFF"),
                company_estimate_url=self.config.get("company_estimate_url", ""),
                gemini_api_key=self.config.get("gemini_api_key", ""),
                image_provider=self.config.get("image_provider", "gemini"),
                use_utm=self.config.get("use_utm", True),
                utm_keyword=keyword,
            )

            record_keyword(keyword)
            record = {
                "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                "keyword": keyword,
                "title": result["title"],
                "status": "✅ 성공 (예약)"
            }
            self.history.append(record)
            save_history(self.history)

            self.root.after(0, lambda t=result["title"]: self._schedule_log(f"✅ 포스팅 완료: {t}"))
            self.root.after(0, lambda: self.status_var.set("✅ 예약 포스팅 완료!"))
            self.root.after(0, self._refresh_history)

        except Exception as e:
            record = {
                "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                "keyword": keyword,
                "title": result.get("title", ""),
                "status": "❌ 실패 (예약)"
            }
            self.history.append(record)
            save_history(self.history)

            self.root.after(0, lambda err=e: self._schedule_log(f"❌ 포스팅 실패: {err}"))
            self.root.after(0, lambda: self.status_var.set("❌ 예약 포스팅 실패"))
            self.root.after(0, self._refresh_history)

    def _build_history_tab(self):
        """히스토리 탭"""
        tab = ttk.Frame(self.notebook, style="Main.TFrame")
        self.notebook.add(tab, text="  📋 히스토리  ")
        
        tk.Label(tab, text="📋 포스팅 히스토리", bg=self.colors["bg"],
                fg=self.colors["accent2"], font=("맑은 고딕", 12, "bold")).pack(anchor="w", padx=15, pady=(15, 10))
        
        # 트리뷰
        tree_frame = tk.Frame(tab, bg=self.colors["surface"])
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        columns = ("날짜", "키워드", "제목", "상태")
        self.history_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        self.history_tree.heading("날짜", text="날짜")
        self.history_tree.heading("키워드", text="키워드")
        self.history_tree.heading("제목", text="제목")
        self.history_tree.heading("상태", text="상태")
        
        self.history_tree.column("날짜", width=130)
        self.history_tree.column("키워드", width=150)
        self.history_tree.column("제목", width=350)
        self.history_tree.column("상태", width=80)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        
        self.history_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 사용된 키워드 관리 버튼
        kw_btn_frame = tk.Frame(tab, bg=self.colors["bg"])
        kw_btn_frame.pack(fill="x", padx=10, pady=(5, 10))

        ttk.Button(kw_btn_frame, text="📋 사용된 키워드 보기", style="Secondary.TButton",
                  command=self._show_used_keywords).pack(side="left", padx=(0, 10))
        ttk.Button(kw_btn_frame, text="🗑 키워드 기록 초기화", style="Secondary.TButton",
                  command=self._reset_used_keywords).pack(side="left")

        self._refresh_history()
    
    def _build_help_tab(self):
        """도움말 탭"""
        tab = ttk.Frame(self.notebook, style="Main.TFrame")
        self.notebook.add(tab, text="  ❓ 도움말  ")
        
        help_text = scrolledtext.ScrolledText(tab, font=("맑은 고딕", 10),
                                              bg=self.colors["surface"], fg=self.colors["text"],
                                              relief="flat", wrap="word")
        help_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        help_content = """
📝 네이버 블로그 자동 포스팅 - 사용 가이드
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔧 사전 준비사항
━━━━━━━━━━━━━━━━━━
1. Python 패키지 설치 (터미널에서 실행):
   pip install openai anthropic selenium pyperclip

2. Chrome 브라우저 설치

3. ChromeDriver 설치:
   - Chrome 버전 확인: chrome://version
   - https://chromedriver.chromium.org/downloads 에서 동일 버전 다운로드
   - 또는 pip install chromedriver-autoinstaller 설치 후 사용

4. API 키 준비:
   - OpenAI: https://platform.openai.com/api-keys
   - Claude: https://console.anthropic.com/


📖 사용 방법
━━━━━━━━━━━━━━━━━━
[STEP 1] 설정 탭에서 API 키와 네이버 계정 정보 입력 후 저장

[STEP 2] 글 생성 탭에서:
   ① 키워드/주제 입력 (예: "2025 맥북 프로 M4 리뷰")
   ② 추가 요청사항 입력 (선택)
   ③ "AI 글 생성" 버튼 클릭
   ④ 미리보기에서 내용 확인/수정
   ⑤ "네이버에 포스팅" 버튼으로 자동 업로드


🔍 SEO 최적화 팁
━━━━━━━━━━━━━━━━━━
• 키워드는 구체적일수록 좋습니다
  ❌ "노트북" → ⭕ "2025 대학생 가성비 노트북 추천"
  
• 롱테일 키워드를 활용하세요
  예: "맥북 프로 vs 갤럭시북 프로 비교"

• 하루 1-2개 포스팅이 최적입니다
  너무 많으면 네이버에서 스팸으로 인식할 수 있습니다

• C-Rank 점수를 높이려면 하나의 주제에 집중하세요


⚠️ 주의사항
━━━━━━━━━━━━━━━━━━
• 네이버 2단계 인증은 반드시 비활성화해주세요
• 자동 포스팅 간격은 최소 3분 이상 유지하세요
• 생성된 글은 반드시 미리보기에서 검토 후 포스팅하세요
• API 사용에는 비용이 발생할 수 있습니다
• 네이버 정책 변경 시 포스팅 기능이 작동하지 않을 수 있습니다
"""
        help_text.insert("1.0", help_content)
        help_text.config(state="disabled")
    
    def _show_keyword_suggestions(self):
        """앱개발사 네이버 SEO 추천 키워드 팝업"""
        KEYWORD_CATEGORIES = {
            "💰 비용 / 견적": [
                "앱개발 비용",
                "앱개발 견적",
                "앱 제작 비용",
                "앱개발 가격 비교",
                "MVP 앱 개발 비용",
                "앱 외주 개발 비용",
            ],
            "🏢 업체 선택": [
                "앱개발 업체 추천",
                "앱개발사 선택 기준",
                "앱개발 회사 비교",
                "좋은 앱개발사 고르는 법",
                "앱 외주 개발 주의사항",
                "앱개발 포트폴리오 보는 법",
            ],
            "📱 플랫폼 / 기술": [
                "iOS 앱 개발",
                "안드로이드 앱 개발",
                "크로스플랫폼 앱 개발",
                "플러터 앱 개발",
                "리액트 네이티브 앱 개발",
                "하이브리드 앱 개발",
            ],
            "🏪 분야별 앱": [
                "쇼핑몰 앱 개발",
                "배달 앱 개발",
                "헬스케어 앱 개발",
                "교육 앱 개발",
                "부동산 앱 개발",
                "예약 앱 개발",
                "커뮤니티 앱 개발",
                "O2O 앱 개발",
            ],
            "📈 정보성 콘텐츠": [
                "앱개발 기간",
                "앱개발 프로세스",
                "앱 출시 방법",
                "앱 유지보수 비용",
                "앱 기획 방법",
                "앱 UI UX 디자인",
            ],
            "🔥 트렌드": [
                f"{CURRENT_YEAR} 앱개발 트렌드",
                "AI 앱 개발",
                "챗봇 앱 개발",
                "구독 서비스 앱 개발",
                "스타트업 앱 개발",
                "소상공인 앱 제작",
            ],
        }

        win = tk.Toplevel(self.root)
        win.title("💡 앱개발사 추천 키워드")
        win.geometry("460x540")
        win.configure(bg=self.colors["bg"])
        win.resizable(False, False)
        win.grab_set()

        tk.Label(win, text="💡 앱개발사 네이버 상위노출 추천 키워드",
                bg=self.colors["bg"], fg=self.colors["accent2"],
                font=("맑은 고딕", 12, "bold")).pack(pady=(15, 3))
        tk.Label(win, text="키워드를 클릭하면 입력란에 자동으로 채워집니다",
                bg=self.colors["bg"], fg=self.colors["text2"],
                font=("맑은 고딕", 9)).pack(pady=(0, 8))

        canvas = tk.Canvas(win, bg=self.colors["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.colors["bg"])

        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=(0, 10))
        scrollbar.pack(side="right", fill="y", pady=(0, 10))

        def select_keyword(kw):
            self.keyword_entry.delete(0, "end")
            self.keyword_entry.insert(0, kw)
            win.destroy()

        for category, keywords in KEYWORD_CATEGORIES.items():
            cat_frame = tk.LabelFrame(scroll_frame, text=f" {category} ",
                                      bg=self.colors["surface"],
                                      fg=self.colors["accent2"],
                                      font=("맑은 고딕", 10, "bold"),
                                      labelanchor="nw", padx=10, pady=6)
            cat_frame.pack(fill="x", padx=5, pady=(5, 0))

            for kw in keywords:
                btn = tk.Button(
                    cat_frame, text=kw,
                    bg=self.colors["input_bg"], fg="white",
                    font=("맑은 고딕", 10), relief="flat", cursor="hand2",
                    activebackground=self.colors["surface2"],
                    activeforeground=self.colors["accent2"],
                    anchor="w",
                    command=lambda k=kw: select_keyword(k)
                )
                btn.pack(fill="x", pady=2, ipady=4)

    # ─── 이벤트 핸들러 ───

    def _clear_placeholder(self, event, placeholder):
        """입력필드 플레이스홀더 제거"""
        widget = event.widget
        if widget.get() == placeholder:
            widget.delete(0, "end")
    
    def _save_settings(self):
        """설정 저장"""
        self.config["ai_provider"] = self.ai_var.get()
        self.config["openai_api_key"] = self.openai_key_entry.get()
        self.config["claude_api_key"] = self.claude_key_entry.get()
        self.config["openai_model"] = self.openai_model_var.get()
        self.config["claude_model"] = self.claude_model_var.get()
        self.config["naver_id"] = self.naver_id_entry.get()
        self.config["naver_pw"] = self.naver_pw_entry.get()
        self.config["category"] = self.category_var.get()
        self.config["seo_level"] = self.seo_var.get()
        self.config["auto_tags"] = self.auto_tags_var.get()
        self.config["insert_images"] = self.insert_images_var.get()
        self.config["unsplash_api_key"] = self.unsplash_key_entry.get()
        if hasattr(self, 'gemini_key_entry'):
            self.config["gemini_api_key"] = self.gemini_key_entry.get()
        if hasattr(self, 'image_provider_var'):
            self.config["image_provider"] = self.image_provider_var.get()
        self.config["use_thumbnail"] = self.use_thumbnail_var.get()
        self.config["thumbnail_bg_path"] = self.thumb_bg_var.get()
        self.config["thumbnail_font_size"] = self.thumb_font_size_var.get()
        self.config["thumbnail_text_color"] = self.thumb_color_var.get()
        self.config["writing_style"] = self.default_style_var.get()
        self.config["auto_competitor_analysis"] = self.default_competitor_var.get()
        self.config["use_utm"] = self.use_utm_var.get()

        if hasattr(self, 'schedule_hour_var'):
            self.config["schedule_hour"] = self.schedule_hour_var.get()
            self.config["schedule_minute"] = self.schedule_minute_var.get()
            self.config["schedule_interval_days"] = self.schedule_interval_var.get()
            keywords_text = self.schedule_keywords_text.get("1.0", "end").strip()
            self.config["schedule_keywords"] = [k.strip() for k in keywords_text.splitlines() if k.strip()]

        save_config(self.config)
        messagebox.showinfo("저장 완료", "설정이 저장되었습니다! ✅")
    
    def _on_generate(self):
        """AI 글 생성"""
        keyword = self.keyword_entry.get().strip()
        if not keyword or keyword.startswith("예:"):
            messagebox.showwarning("입력 필요", "키워드/주제를 입력해주세요.")
            return

        # 중복 키워드 체크
        if is_keyword_used(keyword):
            if not messagebox.askyesno("중복 키워드",
                f"'{keyword}'는 이전에 사용된 키워드입니다.\n그래도 계속 생성하시겠습니까?"):
                return

        # 설정 확인
        self.config["ai_provider"] = self.ai_var.get() if hasattr(self, 'ai_var') else self.config["ai_provider"]
        provider = self.config["ai_provider"]

        if provider == "openai":
            api_key = self.openai_key_entry.get() if hasattr(self, 'openai_key_entry') else self.config["openai_api_key"]
            if not api_key:
                messagebox.showwarning("API 키 필요", "설정 탭에서 OpenAI API 키를 입력해주세요.")
                return
        else:
            api_key = self.claude_key_entry.get() if hasattr(self, 'claude_key_entry') else self.config["claude_api_key"]
            if not api_key:
                messagebox.showwarning("API 키 필요", "설정 탭에서 Claude API 키를 입력해주세요.")
                return

        additional = self.additional_entry.get().strip()
        if additional.startswith("예:"):
            additional = ""

        category = self.config["category"]
        style = STYLE_PRESETS.get(self.style_var.get(), "")
        do_competitor = self.competitor_var.get()

        # UI 업데이트
        self.generate_btn.config(state="disabled")
        self.series_btn.config(state="disabled")
        self.post_btn.config(state="disabled")
        self.save_btn.config(state="disabled")
        self.progress.start(10)
        self.status_var.set("🔄 AI가 글을 생성하고 있습니다...")

        def _generate_thread():
            try:
                # 경쟁 분석
                competitor_data = ""
                if do_competitor:
                    self.root.after(0, lambda: self.status_var.set("🔍 경쟁 글 분석 중..."))
                    competitor_data = analyze_competitor_posts(keyword)

                self.root.after(0, lambda: self.status_var.set("🔄 AI가 글을 생성하고 있습니다..."))

                if provider == "openai":
                    model = self.config["openai_model"]
                    result = generate_with_openai(api_key, model, keyword, category, additional,
                                                  style=style, competitor_data=competitor_data)
                else:
                    model = self.config["claude_model"]
                    result = generate_with_claude(api_key, model, keyword, category, additional,
                                                  style=style, competitor_data=competitor_data)

                self.generated_post = result
                self.generated_post["keyword"] = keyword

                # 키워드 기록
                record_keyword(keyword)

                # UI 업데이트 (메인 스레드)
                self.root.after(0, lambda: self._show_preview(result))
                self.root.after(0, lambda: self.status_var.set("✅ 글 생성 완료!"))

            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("오류", str(e)))
                self.root.after(0, lambda: self.status_var.set("❌ 생성 실패"))
            finally:
                self.root.after(0, lambda: self.generate_btn.config(state="normal"))
                self.root.after(0, lambda: self.series_btn.config(state="normal"))
                self.root.after(0, lambda: self.progress.stop())

        threading.Thread(target=_generate_thread, daemon=True).start()
    
    def _on_generate_series(self):
        """시리즈 글 자동 생성"""
        keyword = self.keyword_entry.get().strip()
        if not keyword or keyword.startswith("예:"):
            messagebox.showwarning("입력 필요", "키워드/주제를 입력해주세요.")
            return

        # 편수 선택
        count = messagebox.askquestion("시리즈 생성",
            f"'{keyword}' 주제로 시리즈 글을 생성합니다.\n\n5편을 생성하시겠습니까?\n(아니오 선택 시 3편)")
        series_count = 5 if count == "yes" else 3

        self.config["ai_provider"] = self.ai_var.get() if hasattr(self, 'ai_var') else self.config["ai_provider"]
        provider = self.config["ai_provider"]

        if provider == "openai":
            api_key = self.openai_key_entry.get() if hasattr(self, 'openai_key_entry') else self.config["openai_api_key"]
        else:
            api_key = self.claude_key_entry.get() if hasattr(self, 'claude_key_entry') else self.config["claude_api_key"]

        if not api_key:
            messagebox.showwarning("API 키 필요", "설정 탭에서 API 키를 입력해주세요.")
            return

        category = self.config["category"]
        model = self.config["openai_model"] if provider == "openai" else self.config["claude_model"]
        style = STYLE_PRESETS.get(self.style_var.get(), "")
        do_competitor = self.competitor_var.get()

        self.generate_btn.config(state="disabled")
        self.series_btn.config(state="disabled")
        self.progress.start(10)
        self.status_var.set("📚 시리즈 기획 중...")

        def _series_thread():
            try:
                # 1) 시리즈 기획
                plan = generate_series_plan(api_key, provider, model, keyword, category, series_count)
                self.series_posts = []

                for i, item in enumerate(plan):
                    sub_kw = item["sub_keyword"]
                    angle = item.get("angle", "")
                    additional = f"시리즈 {i+1}/{len(plan)}편. 관점: {angle}" if angle else f"시리즈 {i+1}/{len(plan)}편"

                    self.root.after(0, lambda idx=i+1, total=len(plan), kw=sub_kw:
                        self.status_var.set(f"📚 시리즈 {idx}/{total}편 생성 중: {kw}"))

                    # 경쟁 분석
                    competitor_data = ""
                    if do_competitor:
                        competitor_data = analyze_competitor_posts(sub_kw)

                    # 글 생성
                    if provider == "openai":
                        result = generate_with_openai(api_key, model, sub_kw, category, additional,
                                                      style=style, competitor_data=competitor_data)
                    else:
                        result = generate_with_claude(api_key, model, sub_kw, category, additional,
                                                      style=style, competitor_data=competitor_data)

                    result["keyword"] = sub_kw
                    result["series_index"] = i + 1
                    self.series_posts.append(result)
                    record_keyword(sub_kw)

                # 첫 번째 글을 미리보기에 표시
                self.generated_post = self.series_posts[0]
                self.root.after(0, lambda: self._show_preview(self.series_posts[0]))
                self.root.after(0, lambda: self.status_var.set(
                    f"✅ 시리즈 {len(self.series_posts)}편 생성 완료! (미리보기: 1편)"))

                # 시리즈 글 목록 팝업
                self.root.after(0, lambda: self._show_series_popup())

            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("시리즈 오류", str(e)))
                self.root.after(0, lambda: self.status_var.set("❌ 시리즈 생성 실패"))
            finally:
                self.root.after(0, lambda: self.generate_btn.config(state="normal"))
                self.root.after(0, lambda: self.series_btn.config(state="normal"))
                self.root.after(0, lambda: self.progress.stop())

        threading.Thread(target=_series_thread, daemon=True).start()

    def _show_series_popup(self):
        """시리즈 글 목록 팝업"""
        popup = tk.Toplevel(self.root)
        popup.title("📚 시리즈 글 목록")
        popup.geometry("600x400")
        popup.configure(bg=self.colors["bg"])

        tk.Label(popup, text=f"📚 시리즈 {len(self.series_posts)}편 생성 완료",
                bg=self.colors["bg"], fg=self.colors["accent2"],
                font=("맑은 고딕", 13, "bold")).pack(pady=(15, 10))

        list_frame = tk.Frame(popup, bg=self.colors["surface"])
        list_frame.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        for i, post in enumerate(self.series_posts):
            row = tk.Frame(list_frame, bg=self.colors["surface"])
            row.pack(fill="x", padx=10, pady=3)

            tk.Label(row, text=f"{i+1}편: {post['title']}",
                    bg=self.colors["surface"], fg="white",
                    font=("맑은 고딕", 10), anchor="w").pack(side="left", fill="x", expand=True)

            ttk.Button(row, text="미리보기", style="Secondary.TButton",
                      command=lambda p=post: [self._show_preview(p),
                                               setattr(self, 'generated_post', p)]
                      ).pack(side="right", padx=2)

        # 전체 순차 포스팅 버튼
        btn_frame = tk.Frame(popup, bg=self.colors["bg"])
        btn_frame.pack(fill="x", padx=15, pady=(0, 15))

        ttk.Button(btn_frame, text="🚀 전체 순차 포스팅", style="Accent.TButton",
                  command=lambda: self._post_series(popup)).pack(side="left", padx=(0, 10))

        ttk.Button(btn_frame, text="💾 전체 저장", style="Secondary.TButton",
                  command=lambda: self._save_series()).pack(side="left")

    def _post_series(self, popup=None):
        """시리즈 전체 순차 포스팅"""
        if not self.series_posts:
            return

        naver_id = self.naver_id_entry.get() if hasattr(self, 'naver_id_entry') else self.config["naver_id"]
        naver_pw = self.naver_pw_entry.get() if hasattr(self, 'naver_pw_entry') else self.config["naver_pw"]

        if not naver_id or not naver_pw:
            messagebox.showwarning("계정 필요", "설정 탭에서 네이버 계정 정보를 입력해주세요.")
            return

        if not messagebox.askyesno("시리즈 포스팅",
            f"시리즈 {len(self.series_posts)}편을 순차적으로 포스팅합니다.\n"
            f"각 글 사이에 3~8분 간격을 두고 발행합니다.\n\n계속하시겠습니까?"):
            return

        if popup:
            popup.destroy()

        self.progress.start(10)

        def _series_post_thread():
            for i, post in enumerate(self.series_posts):
                self.root.after(0, lambda idx=i+1, total=len(self.series_posts):
                    self.status_var.set(f"🚀 시리즈 {idx}/{total}편 포스팅 중..."))

                try:
                    post_to_naver_blog(
                        naver_id, naver_pw,
                        post["title"], post["content"],
                        post.get("tags", []),
                        unsplash_api_key=self.config.get("unsplash_api_key", ""),
                        insert_images=self.config.get("insert_images", False),
                        openai_api_key=self.config.get("openai_api_key", ""),
                        use_thumbnail=self.config.get("use_thumbnail", False),
                        thumbnail_bg_path=self.config.get("thumbnail_bg_path", ""),
                        thumbnail_font_size=self.config.get("thumbnail_font_size", 32),
                        thumbnail_text_color=self.config.get("thumbnail_text_color", "#FFFFFF"),
                        company_estimate_url=self.config.get("company_estimate_url", ""),
                        gemini_api_key=self.config.get("gemini_api_key", ""),
                        image_provider=self.config.get("image_provider", "gemini"),
                        use_utm=self.config.get("use_utm", True),
                        utm_keyword=post.get("keyword", ""),
                    )

                    record = {
                        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "keyword": post.get("keyword", ""),
                        "title": post["title"],
                        "status": f"✅ 성공 (시리즈 {i+1}/{len(self.series_posts)})"
                    }
                    self.history.append(record)
                    save_history(self.history)

                except Exception as e:
                    record = {
                        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "keyword": post.get("keyword", ""),
                        "title": post.get("title", ""),
                        "status": f"❌ 실패 (시리즈 {i+1})"
                    }
                    self.history.append(record)
                    save_history(self.history)
                    self.root.after(0, lambda err=e, idx=i+1:
                        messagebox.showwarning("시리즈 오류", f"{idx}편 포스팅 실패: {err}"))

                # 다음 글 전에 대기 (마지막 글 제외)
                if i < len(self.series_posts) - 1:
                    delay = random.randint(
                        self.config.get("post_delay_min", 3) * 60,
                        self.config.get("post_delay_max", 8) * 60
                    )
                    self.root.after(0, lambda d=delay//60:
                        self.status_var.set(f"⏳ 다음 글까지 약 {d}분 대기 중..."))
                    time.sleep(delay)

            self.root.after(0, lambda: self._refresh_history())
            self.root.after(0, lambda: self.status_var.set(
                f"✅ 시리즈 {len(self.series_posts)}편 포스팅 완료!"))
            self.root.after(0, lambda: messagebox.showinfo("완료",
                f"시리즈 {len(self.series_posts)}편 포스팅이 완료되었습니다! 🎉"))
            self.root.after(0, lambda: self.progress.stop())

        threading.Thread(target=_series_post_thread, daemon=True).start()

    def _save_series(self):
        """시리즈 글 전체 저장"""
        if not self.series_posts:
            return

        folder = filedialog.askdirectory(title="시리즈 저장 폴더 선택")
        if not folder:
            return

        for i, post in enumerate(self.series_posts):
            filepath = os.path.join(folder, f"series_{i+1}_{post.get('keyword', 'post')}.txt")
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"제목: {post['title']}\n\n")
                f.write(f"태그: {', '.join(post.get('tags', []))}\n\n")
                f.write(f"{'='*60}\n\n")
                content = re.sub(r'<[^>]+>', '', post.get("content", ""))
                f.write(content)

        messagebox.showinfo("저장 완료", f"시리즈 {len(self.series_posts)}편이 저장되었습니다.\n{folder}")

    def _show_preview(self, result):
        """생성된 글 미리보기"""
        self.preview_text.config(state="normal")
        self.preview_text.delete("1.0", "end")
        
        preview = f"📌 제목: {result.get('title', '(제목 없음)')}\n"
        preview += f"{'─' * 60}\n\n"
        
        content = result.get("content", "")
        # HTML을 읽기 좋은 텍스트로 변환
        content = re.sub(r'<h3[^>]*>', '\n▶ ', content)
        content = re.sub(r'</h3>', '\n', content)
        content = re.sub(r'<b[^>]*>', '**', content)
        content = re.sub(r'</b>', '**', content)
        content = re.sub(r'<p[^>]*>', '', content)
        content = re.sub(r'</p>', '\n', content)
        content = re.sub(r'<br\s*/?>', '\n', content)
        content = re.sub(r'<[^>]+>', '', content)
        
        preview += content.strip() + "\n\n"
        preview += f"{'─' * 60}\n"
        preview += f"🏷️ 태그: {', '.join(result.get('tags', []))}\n"
        preview += f"📝 메타설명: {result.get('meta_description', '')}\n"
        
        self.preview_text.insert("1.0", preview)
        self.preview_text.config(state="disabled")
        
        self.post_btn.config(state="normal")
        self.save_btn.config(state="normal")
    
    def _on_post(self):
        """네이버 블로그에 포스팅"""
        if not self.generated_post:
            messagebox.showwarning("글 없음", "먼저 AI 글 생성을 해주세요.")
            return
        
        naver_id = self.naver_id_entry.get() if hasattr(self, 'naver_id_entry') else self.config["naver_id"]
        naver_pw = self.naver_pw_entry.get() if hasattr(self, 'naver_pw_entry') else self.config["naver_pw"]
        
        if not naver_id or not naver_pw:
            messagebox.showwarning("계정 필요", "설정 탭에서 네이버 계정 정보를 입력해주세요.")
            return
        
        if not messagebox.askyesno("포스팅 확인", 
                                   f"다음 글을 네이버 블로그에 포스팅하시겠습니까?\n\n"
                                   f"제목: {self.generated_post['title']}\n\n"
                                   f"⚠️ Chrome 브라우저가 자동으로 열립니다."):
            return
        
        self.post_btn.config(state="disabled")
        self.progress.start(10)
        self.status_var.set("🚀 네이버 블로그에 포스팅 중...")
        
        def _post_thread():
            try:
                post_to_naver_blog(
                    naver_id, naver_pw,
                    self.generated_post["title"],
                    self.generated_post["content"],
                    self.generated_post.get("tags", []),
                    unsplash_api_key=self.unsplash_key_entry.get() if hasattr(self, 'unsplash_key_entry') else self.config.get("unsplash_api_key", ""),
                    insert_images=self.insert_images_var.get() if hasattr(self, 'insert_images_var') else self.config.get("insert_images", False),
                    openai_api_key=self.openai_key_entry.get() if hasattr(self, 'openai_key_entry') else self.config.get("openai_api_key", ""),
                    use_thumbnail=self.use_thumbnail_var.get() if hasattr(self, 'use_thumbnail_var') else self.config.get("use_thumbnail", False),
                    thumbnail_bg_path=self.thumb_bg_var.get() if hasattr(self, 'thumb_bg_var') else self.config.get("thumbnail_bg_path", ""),
                    thumbnail_font_size=self.thumb_font_size_var.get() if hasattr(self, 'thumb_font_size_var') else self.config.get("thumbnail_font_size", 32),
                    thumbnail_text_color=self.thumb_color_var.get() if hasattr(self, 'thumb_color_var') else self.config.get("thumbnail_text_color", "#FFFFFF"),
                    company_estimate_url=self.config.get("company_estimate_url", ""),
                    gemini_api_key=self.config.get("gemini_api_key", ""),
                    image_provider=self.config.get("image_provider", "gemini"),
                    use_utm=self.config.get("use_utm", True),
                    utm_keyword=self.generated_post.get("keyword", ""),
                )

                # 히스토리 저장
                record = {
                    "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "keyword": self.generated_post.get("keyword", ""),
                    "title": self.generated_post["title"],
                    "status": "✅ 성공"
                }
                self.history.append(record)
                save_history(self.history)
                
                self.root.after(0, lambda: self._refresh_history())
                self.root.after(0, lambda: messagebox.showinfo("완료", "포스팅이 완료되었습니다! 🎉"))
                self.root.after(0, lambda: self.status_var.set("✅ 포스팅 완료!"))
                
            except Exception as e:
                # 실패 히스토리
                record = {
                    "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "keyword": self.generated_post.get("keyword", ""),
                    "title": self.generated_post.get("title", ""),
                    "status": "❌ 실패"
                }
                self.history.append(record)
                save_history(self.history)
                
                self.root.after(0, lambda: self._refresh_history())
                self.root.after(0, lambda: messagebox.showerror("포스팅 오류", str(e)))
                self.root.after(0, lambda: self.status_var.set("❌ 포스팅 실패"))
            finally:
                self.root.after(0, lambda: self.post_btn.config(state="normal"))
                self.root.after(0, lambda: self.progress.stop())
        
        threading.Thread(target=_post_thread, daemon=True).start()
    
    def _on_save(self):
        """글을 파일로 저장"""
        if not self.generated_post:
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("텍스트 파일", "*.txt"), ("HTML 파일", "*.html"), ("모든 파일", "*.*")],
            initialfile=f"blog_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.txt"
        )
        
        if filepath:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"제목: {self.generated_post['title']}\n\n")
                f.write(f"태그: {', '.join(self.generated_post.get('tags', []))}\n\n")
                f.write(f"{'='*60}\n\n")
                
                content = self.generated_post["content"]
                content = re.sub(r'<[^>]+>', '', content)
                f.write(content)
            
            messagebox.showinfo("저장 완료", f"파일이 저장되었습니다.\n{filepath}")
    
    def _show_used_keywords(self):
        """사용된 키워드 목록 팝업"""
        used = load_used_keywords()
        popup = tk.Toplevel(self.root)
        popup.title("📋 사용된 키워드 목록")
        popup.geometry("500x400")
        popup.configure(bg=self.colors["bg"])

        tk.Label(popup, text=f"📋 사용된 키워드 ({len(used)}개)",
                bg=self.colors["bg"], fg=self.colors["accent2"],
                font=("맑은 고딕", 13, "bold")).pack(pady=(15, 10))

        text = scrolledtext.ScrolledText(popup, font=("맑은 고딕", 10),
                                         bg=self.colors["surface"], fg="white",
                                         relief="flat", wrap="word")
        text.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        for i, item in enumerate(used):
            kw = item.get("keyword", item) if isinstance(item, dict) else item
            date = item.get("date", "") if isinstance(item, dict) else ""
            text.insert("end", f"{i+1}. {kw}  ({date})\n")

        text.config(state="disabled")

    def _reset_used_keywords(self):
        """키워드 기록 초기화"""
        if messagebox.askyesno("초기화 확인",
            "사용된 키워드 기록을 모두 삭제합니다.\n\n계속하시겠습니까?"):
            save_used_keywords([])
            messagebox.showinfo("완료", "키워드 기록이 초기화되었습니다.")

    def _refresh_history(self):
        """히스토리 새로고침"""
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        for record in reversed(self.history):
            self.history_tree.insert("", "end", values=(
                record.get("date", ""),
                record.get("keyword", ""),
                record.get("title", ""),
                record.get("status", "")
            ))


# ─── 메인 실행 ───
if __name__ == "__main__":
    if "--run-schedule" in sys.argv:
        # Windows 작업 스케줄러에서 호출 — GUI 없이 1회 포스팅 후 종료
        run_headless_schedule()
    else:
        root = tk.Tk()
        app = NaverBlogAutoApp(root)
        root.mainloop()
