# 📝 네이버 블로그 자동 포스팅 프로그램 (SEO 최적화)

AI(Claude/GPT)로 SEO 최적화된 블로그 글을 자동 생성하고, 네이버 블로그에 자동 업로드하는 GUI 프로그램입니다.

---

## 🚀 주요 기능

| 기능 | 설명 |
|------|------|
| **AI 글 생성** | Claude / GPT 선택하여 SEO 최적화 블로그 글 자동 생성 |
| **자동 포스팅** | Selenium으로 네이버 블로그에 자동 업로드 |
| **SEO 최적화** | 네이버 C-Rank, D.I.A. 로직에 맞춘 글 구조 |
| **태그 자동 생성** | 키워드 기반 관련 태그 자동 추천 |
| **미리보기** | 포스팅 전 내용 확인 및 수정 가능 |
| **히스토리** | 포스팅 기록 관리 |

---

## 📦 설치 방법

### 1단계: Python 설치
- [Python 3.9+](https://www.python.org/downloads/) 설치
- 설치 시 **"Add Python to PATH"** 체크 필수!

### 2단계: 패키지 설치
**Windows:** `install.bat` 더블클릭

**또는 수동 설치:**
```bash
pip install openai anthropic selenium pyperclip chromedriver-autoinstaller
```

### 3단계: Chrome 브라우저
- [Google Chrome](https://www.google.com/chrome/) 최신 버전 설치

### 4단계: API 키 발급
- **OpenAI**: https://platform.openai.com/api-keys
- **Claude**: https://console.anthropic.com/

---

## 🎮 사용 방법

### 프로그램 실행
```bash
python blog_auto.py
```

### 사용 순서
1. **⚙️ 설정 탭** → API 키, 네이버 계정 입력 → 저장
2. **✍️ 글 생성 탭** → 키워드 입력 → "AI 글 생성" 클릭
3. 미리보기 확인 → "네이버에 포스팅" 클릭
4. Chrome이 자동으로 열리며 포스팅 진행

---

## 🔍 SEO 최적화 팁

### 키워드 작성법
```
❌ 나쁜 예: "노트북"
⭕ 좋은 예: "2025 대학생 가성비 노트북 추천 TOP5"
```

### 네이버 SEO 핵심 요소
- **C-Rank**: 특정 주제에 대한 블로그의 전문성 → 하나의 주제에 집중
- **D.I.A.**: 개별 문서의 품질 → 체류시간이 핵심
- **적정 글자수**: 1500~2500자 (너무 짧거나 길면 불리)
- **포스팅 빈도**: 하루 1~2개가 최적

---

## ⚠️ 주의사항

- 네이버 **2단계 인증 비활성화** 필요
- 하루 포스팅 수를 3개 이하로 유지 (스팸 방지)
- 생성된 글은 **반드시 검토 후** 포스팅
- 네이버 UI 변경 시 Selenium 코드 수정 필요할 수 있음
- API 사용에 따른 비용 발생 (GPT-4o: ~$0.01/글, Claude Sonnet: ~$0.01/글)

---

## 📁 파일 구조

```
naver_blog_auto/
├── blog_auto.py      # 메인 프로그램
├── install.bat       # 설치 스크립트 (Windows)
├── README.md         # 사용 가이드
├── config.json       # 설정 파일 (자동 생성)
└── history.json      # 포스팅 기록 (자동 생성)
```
