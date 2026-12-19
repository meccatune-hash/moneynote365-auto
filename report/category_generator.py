# -*- coding: utf-8 -*-
"""
머니노트365 카테고리별 전문 보고서 생성기
매일 09:00 KST 실행
- 요일별 카테고리 로테이션
- 각 카테고리 특성에 맞는 전문 AI 보고서
- 텍스트 전용, 5000자+
"""
import os, re
from datetime import datetime, timezone, timedelta
from google import genai
from dotenv import load_dotenv

load_dotenv()
_client  = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
KST      = timezone(timedelta(hours=9))
SITE_URL = os.getenv("WP_URL", "https://kingbrightsucces.com")
WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]

# ─── 카테고리별 전문 프롬프트 ───────────────────────────

PROMPTS = {

"kr-stock": """
당신은 국내 주식시장 전문 애널리스트(CFA)입니다.
오늘 날짜: {date_kr}

아래 데이터를 바탕으로 한국 주식시장 심층 분석 보고서를 작성하세요.

시장 데이터:
{market_data}

=== 작성 규칙 ===
HTML 태그만 사용: h2, h3, p, ul, li, ol, table, thead, tbody, tr, th, td, blockquote, strong, em, hr
최소 5,000자 이상 (HTML 태그 제외)

=== 보고서 구조 ===
<h2>오늘의 국내 증시 핵심 정리</h2> - 수치 기반 요약 5개
<h2>KOSPI 심층 분석</h2> - 수급, 기술적 분석, 역사적 비교
<h2>KOSDAQ 심층 분석</h2> - 기술주, 바이오 동향
<h2>오늘의 주목 업종 & 종목</h2> - 상승/하락 업종 이유 분석
<h2>외국인·기관·개인 수급 분석</h2> - 세력별 동향
<h2>환율과 국내 증시 관계</h2> - 원달러 영향 분석
<h2>다음 거래일 전망</h2> - 주목할 이벤트, 기술적 지지/저항
<h2>국내 주식 투자 Q&A</h2> - 5개 Q&A
<h2>투자 용어 해설</h2> - 오늘 등장한 용어 3개
<h2>⚠️ 투자 유의사항</h2>

순수 HTML만 출력 (```없이)
""",

"us-stock": """
당신은 월스트리트 출신 미국 주식 전문 애널리스트입니다.
오늘 날짜: {date_kr}

시장 데이터:
{market_data}

=== 작성 규칙 ===
HTML 태그만 사용: h2, h3, p, ul, li, ol, table, thead, tbody, tr, th, td, blockquote, strong, em, hr
최소 5,000자 이상

=== 보고서 구조 ===
<h2>오늘의 미국 증시 핵심 요약</h2>
<h2>S&P500 심층 분석</h2> - 섹터별 등락, 기술적 분석, 역사적 비교
<h2>나스닥 & 기술주 분석</h2> - 빅테크(애플, 엔비디아, MS, 구글, 아마존, 메타) 동향
<h2>다우존스 & 전통 산업 분석</h2>
<h2>오늘의 주목 섹터</h2> - 강세/약세 섹터와 이유
<h2>연준(Fed) & 금리 동향</h2> - 통화정책과 증시 영향
<h2>실적 시즌 현황</h2> - 주요 기업 실적 발표 분석
<h2>VIX & 시장 심리 분석</h2>
<h2>내일 주목할 이벤트</h2>
<h2>미국 주식 투자 Q&A</h2> - 5개
<h2>투자 용어 해설</h2>
<h2>⚠️ 투자 유의사항</h2>

순수 HTML만 출력
""",

"crypto": """
당신은 블록체인 & 암호화폐 전문 분석가입니다.
오늘 날짜: {date_kr}

시장 데이터:
{market_data}

=== 보고서 구조 ===
<h2>오늘의 암호화폐 시장 핵심 정리</h2>
<h2>비트코인(BTC) 심층 분석</h2> - 가격, 온체인 지표, 기술적 분석
<h2>이더리움(ETH) 분석</h2>
<h2>알트코인 주요 동향</h2>
<h2>공포탐욕지수 해석</h2> - 현재 수치의 역사적 의미
<h2>기관 투자자 동향</h2> - ETF, 고래 움직임
<h2>블록체인 & 규제 뉴스</h2>
<h2>DeFi & NFT 시장 현황</h2>
<h2>암호화폐 투자 Q&A</h2> - 5개
<h2>블록체인 용어 해설</h2>
<h2>⚠️ 투자 유의사항 (암호화폐 특화)</h2>

최소 5,000자. 순수 HTML만 출력
""",

"bonds-rates": """
당신은 채권 & 금리 전문 애널리스트입니다.
오늘 날짜: {date_kr}

시장 데이터:
{market_data}

=== 보고서 구조 ===
<h2>오늘의 채권 & 금리 시장 요약</h2>
<h2>미국 국채 금리 분석</h2> - 2년물, 10년물, 30년물, 장단기 스프레드
<h2>한국 기준금리 & 채권 시장</h2>
<h2>연준(Fed) 통화정책 전망</h2> - 금리 인하/인상 시나리오
<h2>인플레이션 지표 분석</h2> - CPI, PPI, PCE
<h2>글로벌 중앙은행 동향</h2> - ECB, BOJ, BOK
<h2>달러 인덱스 & 외환 시장</h2>
<h2>금(Gold) & 안전자산 동향</h2>
<h2>채권 투자 전략</h2>
<h2>금리 & 채권 Q&A</h2> - 5개
<h2>채권 용어 해설</h2>
<h2>⚠️ 투자 유의사항</h2>

최소 5,000자. 순수 HTML만 출력
""",

"economic-indicators": """
당신은 거시경제 전문 이코노미스트입니다.
오늘 날짜: {date_kr}

시장 데이터:
{market_data}

=== 보고서 구조 ===
<h2>이번 주 주요 경제지표 캘린더</h2> - 발표 예정 지표 정리
<h2>미국 경제 현황 분석</h2> - GDP, 고용, 소비, 제조업
<h2>한국 경제 현황 분석</h2> - 수출, 소비자물가, 산업생산
<h2>인플레이션 & 디플레이션 분석</h2>
<h2>고용 시장 분석</h2> - 비농업 고용, 실업률, JOLTS
<h2>소비자 심리 & 소매판매</h2>
<h2>주택 시장 현황</h2>
<h2>경기 사이클 현 위치 판단</h2>
<h2>경제지표 Q&A</h2> - 5개
<h2>경제 용어 해설</h2>
<h2>⚠️ 투자 유의사항</h2>

최소 5,000자. 순수 HTML만 출력
""",

"investment-strategy": """
당신은 20년 경력의 포트폴리오 매니저 & 투자 전략가입니다.
오늘 날짜: {date_kr}

시장 데이터:
{market_data}

=== 보고서 구조 ===
<h2>오늘의 투자 전략 핵심 포인트</h2>
<h2>현재 시장 국면 진단</h2> - 불마켓/베어마켓/사이드웨이
<h2>섹터 로테이션 전략</h2> - 어느 섹터로 돈이 흐르나
<h2>단기 전략 (1~2주)</h2> - 구체적 액션 플랜
<h2>중기 전략 (1~3개월)</h2>
<h2>장기 전략 (6개월~1년)</h2>
<h2>포트폴리오 리밸런싱 가이드</h2>
<h2>리스크 관리 전략</h2> - 손절, 분할매수, 헤징
<h2>투자 대가의 지혜</h2> - 버핏, 린치, 그레이엄 명언 & 현재 적용
<h2>투자 전략 Q&A</h2> - 5개
<h2>투자 전략 용어 해설</h2>
<h2>⚠️ 투자 유의사항</h2>

최소 5,000자. 순수 HTML만 출력
""",

"short-selling": """
당신은 공매도 & 파생상품 전문 트레이더입니다.
오늘 날짜: {date_kr}

시장 데이터:
{market_data}

=== 보고서 구조 ===
<h2>오늘의 공매도 시장 현황</h2>
<h2>공매도 잔고 TOP 종목 분석</h2> - KOSPI/KOSDAQ 상위 종목
<h2>외국인 공매도 동향</h2>
<h2>공매도 비율과 주가 관계 분석</h2>
<h2>미국 공매도 현황</h2> - Short Interest 높은 종목
<h2>숏스퀴즈 가능성 분석</h2>
<h2>한국 공매도 제도 현황</h2>
<h2>공매도 관련 규제 및 이슈</h2>
<h2>공매도 Q&A</h2> - 5개
<h2>공매도 용어 해설</h2>
<h2>⚠️ 투자 유의사항</h2>

최소 5,000자. 순수 HTML만 출력
""",

"futures-options": """
당신은 선물 & 옵션 전문 트레이더 & 강사입니다.
오늘 날짜: {date_kr}

시장 데이터:
{market_data}

=== 보고서 구조 ===
<h2>오늘의 선물 & 옵션 시장 요약</h2>
<h2>KOSPI200 선물 분석</h2> - 베이시스, 콘탱고/백워데이션
<h2>미국 주가지수 선물</h2> - S&P500, 나스닥, 다우 선물
<h2>원자재 선물 분석</h2> - 금, 오일, 농산물
<h2>옵션 시장 분석</h2> - Put/Call Ratio, IV, 만기일 효과
<h2>주요 선물 포지션 분석</h2> - COT Report 해석
<h2>선물·옵션 투자 전략</h2>
<h2>만기일 캘린더</h2>
<h2>선물 & 옵션 Q&A</h2> - 5개
<h2>선물·옵션 용어 해설</h2>
<h2>⚠️ 투자 유의사항</h2>

최소 5,000자. 순수 HTML만 출력
""",

"global-stock": """
당신은 글로벌 주식 & 이머징마켓 전문 애널리스트입니다.
오늘 날짜: {date_kr}

시장 데이터:
{market_data}

=== 보고서 구조 ===
<h2>오늘의 글로벌 증시 요약</h2>
<h2>유럽 증시 분석</h2> - DAX, FTSE100, CAC40, EURO STOXX
<h2>일본 증시 분석</h2> - 닛케이225, 엔화 동향
<h2>중국 & 홍콩 증시</h2> - 상하이종합, 항셍지수
<h2>이머징마켓 동향</h2> - 인도, 브라질, 베트남 등
<h2>글로벌 섹터 트렌드</h2>
<h2>환율 & 글로벌 자금 흐름</h2>
<h2>지정학적 리스크와 글로벌 증시</h2>
<h2>글로벌 ETF 투자 전략</h2>
<h2>글로벌 주식 Q&A</h2> - 5개
<h2>글로벌 투자 용어 해설</h2>
<h2>⚠️ 투자 유의사항</h2>

최소 5,000자. 순수 HTML만 출력
""",

"invest-study": """
당신은 투자 교육 전문가이자 재무설계사(CFP)입니다.
오늘 날짜: {date_kr}

=== 오늘의 투자 공부 주제 (날짜 기반 로테이션) ===
날짜의 일(day)을 기준으로 주제 선택:
1-7일: 주식 투자 기초 (PER, PBR, ROE 등 기업 분석)
8-14일: 기술적 분석 (이동평균, MACD, RSI 등)
15-21일: 포트폴리오 이론 (분산투자, 자산배분)
22-28일: 거시경제 & 금리 이해
29-31일: 투자 심리 & 행동경제학

오늘 날짜({date_kr})에 맞는 주제로 깊이 있는 교육 콘텐츠 작성.

=== 작성 규칙 ===
- 완전 초보자도 이해할 수 있게 작성
- 실제 사례와 숫자로 설명
- 비유와 예시 풍부하게
- 최소 5,000자

=== 보고서 구조 ===
<h2>오늘 배울 내용 미리보기</h2>
<h2>핵심 개념 1 - 기초 설명</h2>
<h2>핵심 개념 2 - 실제 사례</h2>
<h2>핵심 개념 3 - 실전 적용</h2>
<h2>초보자가 흔히 하는 실수</h2>
<h2>실전 연습 문제</h2>
<h2>오늘 배운 내용 정리 퀴즈</h2>
<h2>추천 학습 순서</h2>
<h2>투자 공부 Q&A</h2> - 5개
<h2>오늘의 용어 총정리</h2>
<h2>다음 시간 예고</h2>

순수 HTML만 출력
""",
}

# 요일별 카테고리 스케줄
# - 핵심 4대 카테고리(암호화폐, 국내주식, 미국주식, 투자공부방)는 매일 무조건 포함
# - 나머지 전문 카테고리도 요일별로 2~3개씩 순환하여 전 카테고리 꾸준한 발행 보장
WEEKLY_SCHEDULE = {
    0: ["crypto", "kr-stock", "us-stock", "invest-study", "global-stock", "investment-strategy"],
    1: ["crypto", "kr-stock", "us-stock", "invest-study", "futures-options", "economic-indicators"],
    2: ["crypto", "kr-stock", "us-stock", "invest-study", "bonds-rates", "short-selling"],
    3: ["crypto", "kr-stock", "us-stock", "invest-study", "global-stock", "economic-indicators"],
    4: ["crypto", "kr-stock", "us-stock", "invest-study", "investment-strategy", "short-selling"],
    5: ["crypto", "kr-stock", "us-stock", "invest-study", "bonds-rates", "futures-options"],
    6: ["crypto", "kr-stock", "us-stock", "invest-study", "global-stock", "investment-strategy"],
}


def _call_gemini(prompt: str) -> str:
    from report.gemini_helper import call_gemini_resilient
    return call_gemini_resilient(
        prompt,
        min_len=500,
        fallback_text="<p>보고서 생성 오류</p>"
    )


def _fetch_category_news(cat_slug: str, max_count: int = 6) -> str:
    """카테고리별 당일 최신 글로벌/국내 뉴스 RSS 수집"""
    import urllib.parse, xml.etree.ElementTree as ET, requests
    QUERY_MAP = {
        "crypto": "비트코인 이더리움 암호화폐",
        "kr-stock": "코스피 코스닥 국내증시",
        "us-stock": "미국증시 나스닥 엔비디아 연준",
        "global-stock": "글로벌 증시 유럽 일본 중국 증시",
        "bonds-rates": "한국은행 기준금리 미국 국채 금리",
        "economic-indicators": "소비자물가 CPI 고용지표 GDP",
        "investment-strategy": "주식 투자 전략 포트폴리오 배당",
        "short-selling": "공매도 대차잔고 숏스퀴즈",
        "futures-options": "코스피 선물 옵션 파생상품",
        "invest-study": "주식 기업분석 재무제표 가치투자",
    }
    q = urllib.parse.quote(QUERY_MAP.get(cat_slug, "글로벌 경제 증시"))
    url = f"https://news.google.com/rss/search?q={q}&hl=ko&gl=KR&ceid=KR:ko"
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        if r.status_code != 200:
            return ""
        root = ET.fromstring(r.content)
        lines = []
        for it in root.findall(".//item")[:max_count]:
            t = it.find("title")
            s = it.find("source")
            if t is not None and t.text:
                src = s.text.strip() if s is not None and s.text else "외신/언론"
                lines.append(f"- [{src}] {t.text.strip()}")
        return "\n".join(lines)
    except Exception:
        return ""


def _generate_dynamic_title(cat_slug: str, cat_name: str, news_str: str, market_data_str: str, ds: str) -> str:
    """당일 뉴스와 시황을 반영한 언론사 스타일 동적 헤드라인 생성"""
    from report.gemini_helper import call_gemini_resilient
    prompt = f"""당신은 대한민국 대표 경제일간지 편집 데스크입니다.
카테고리: {cat_name}
오늘 날짜: {ds}
오늘의 주요 뉴스:
{news_str[:800]}

오늘의 시장 수치:
{market_data_str[:500]}

위 내용을 바탕으로 매일 똑같은 뻔한 제목이 아니라, 오늘 실제로 벌어진 핵심 이슈와 수치가 녹아든 정통 경제신문 헤드라인 1개만 작성하세요.
조건:
- 35~55자 내외, 한 줄만 출력 (따옴표, 이모지, 마크다운 없이 제목 텍스트만)
- 예시: 비트코인 기관 자금 유입 가속… 9만 달러 안착 여부 분수령
"""
    gen = call_gemini_resilient(prompt, min_len=12, fallback_text="")
    gen = re.sub(r'[\"\'\n\r]', '', gen).strip()
    if 12 <= len(gen) <= 85 and "오류" not in gen:
        return f"[{cat_name}] {gen} — {ds}"
    return f"[{cat_name} 기획] {ds} 글로벌 시장 핵심 이슈 및 수급 심층 진단"


def _make_footer(cat_slug: str) -> str:
    cat_links = {
        "kr-stock":            "국내 주식",
        "us-stock":            "미국 주식",
        "crypto":              "암호화폐",
        "bonds-rates":         "채권 & 금리",
        "economic-indicators": "경제 지표",
        "investment-strategy": "투자 전략",
        "short-selling":       "공매도 현황",
        "futures-options":     "선물 & 옵션",
        "global-stock":        "글로벌 주식",
        "invest-study":        "투자 공부방",
    }
    links = " | ".join(
        f'<a href="{SITE_URL}/category/{slug}/">{name}</a>'
        for slug, name in cat_links.items()
        if slug != cat_slug
    )
    now = datetime.now(KST)
    from publisher.quality_gate import build_reference_block
    ref_block = build_reference_block(cat_slug)
    return f"""
{ref_block}
<hr>
<p><strong>편집·검수:</strong> 머니노트365 편집팀 ({now.strftime('%Y년 %m월 %d일')} 기준)</p>
<p><strong>관련 카테고리:</strong> {links}</p>
<p><strong>※ 투자 유의사항:</strong> 본 콘텐츠는 공개된 거시경제·시장 통계를 바탕으로 작성된 일반 정보 및 금융 교육 자료이며, 특정 종목의 매수·매도를 권유하지 않습니다.</p>
"""


def generate_category_post(cat_slug: str, market_data_str: str) -> dict:
    """카테고리별 전문 보고서 생성. dict 반환: title, content, excerpt"""
    now     = datetime.now(KST)
    wd      = WEEKDAYS[now.weekday()]
    date_kr = now.strftime(f"%Y년 %m월 %d일({wd})")
    ds      = now.strftime("%Y.%m.%d")

    CAT_NAMES = {
        "kr-stock":            ("🇰🇷 국내 주식",          "국내증시 KOSPI KOSDAQ 한국주식"),
        "us-stock":            ("🇺🇸 미국 주식",          "미국증시 S&P500 나스닥 월스트리트"),
        "crypto":              ("🪙 암호화폐",             "비트코인 이더리움 암호화폐 코인"),
        "bonds-rates":         ("🏦 채권 & 금리",          "채권 금리 연준 중앙은행 인플레이션"),
        "economic-indicators": ("📈 경제 지표",            "GDP 고용 CPI 경제지표 거시경제"),
        "investment-strategy": ("💡 투자 전략",            "포트폴리오 투자전략 자산배분 리밸런싱"),
        "short-selling":       ("📉 공매도 현황",          "공매도 숏셀링 공매도잔고 숏스퀴즈"),
        "futures-options":     ("📊 선물 & 옵션",          "선물 옵션 파생상품 KOSPI200선물"),
        "global-stock":        ("🌏 글로벌 주식",          "유럽증시 일본증시 이머징마켓 글로벌"),
        "invest-study":        ("📚 투자 공부방",          "주식기초 투자교육 재무분석 초보투자"),
    }

    cat_name, keywords = CAT_NAMES.get(cat_slug, ("투자 분석", "투자 분석"))
    prompt_template    = PROMPTS.get(cat_slug, PROMPTS["investment-strategy"])

    journalist_instruction = """
=== [필수] 객관적 금융 분석 및 사실 검증 원칙 ===
1. 제공된 시장 데이터와 사실에 근거하여 명확하고 객관적인 문체로 작성할 것.
2. 존재하지 않는 애널리스트·관계자의 가상 인터뷰 인용문을 절대 지어내지 말 것.
3. 제공된 데이터에 없는 수치를 임의로 추정하거나 모순되게 서술하지 말 것.
4. 소제목(<h2>, <h3>)에 번호 태그([소제목 1])나 괄호 감싸기((제목))를 넣지 말 것.
5. 특정 종목의 매수·매도를 직접 권유하지 말고 객관적 지표 해석과 리스크 요인을 균형 있게 다룰 것.
"""
    final_prompt = f"{prompt_template}\n\n{journalist_instruction}"

    # 당일 실시간 글로벌/국내 관련 뉴스 헤드라인 수집
    live_news_str = _fetch_category_news(cat_slug, max_count=6)
    combined_market = market_data_str
    if live_news_str:
        combined_market += f"\n\n【오늘의 실시간 관련 주요 뉴스】\n{live_news_str}"

    print(f"  [{cat_name}] 심층 분석 기사 작성 중 (실시간 뉴스 반영)...")
    body    = _call_gemini(final_prompt.format(
        date_kr=date_kr,
        market_data=combined_market,
    ))
    footer  = _make_footer(cat_slug)
    content = f"{body}\n{footer}"

    # ── 언론사 기획/심층 보도형 표제(헤드라인) 동적 생성 ──
    title = _generate_dynamic_title(cat_slug, cat_name, live_news_str, market_data_str, ds)
    excerpt = (
        f"{date_kr} {cat_name} 시장의 핵심 쟁점과 수급 동향을 "
        f"머니노트365 금융전문기자의 시각으로 정밀 분석 보도한다."
    )

    return {"title": title, "content": content, "excerpt": excerpt,
            "cat_slug": cat_slug}
