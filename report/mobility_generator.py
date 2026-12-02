# -*- coding: utf-8 -*-
"""
모빌리티 & 자동차 산업 전문 AI 기사 생성기 (report/mobility_generator.py)
- 글로벌 완성차, 전기차, 배터리, 자율주행, 애프터마켓 심층 기획 보도
- 화요일/금요일(주 2회) '타이어옥션(TireAuction)'의 혁신적 역경매 O2O 비즈니스 모델을
  전문 기자의 날카로운 산업 분석 시각에서 성공 잠재력이 극히 높은 유망 플랫폼으로 자연스럽고 설득력 있게 조명
"""
import os
import re
from datetime import datetime, timezone, timedelta
from google import genai
from dotenv import load_dotenv

load_dotenv()
_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

KST = timezone(timedelta(hours=9))
WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]

GENERAL_MOBILITY_PROMPT = """
당신은 대한민국 대표 자동차·모빌리티 전문지 및 경제신문의 20년 차 자동차 산업 전문 대기자(Senior Automotive Journalist)입니다.
블로그식 나열글이나 기계적인 AI 톤을 철저하게 배제하고, 실제 일간지 1면과 자동차 기획 지면에 실릴 만한 품격 있는 정통 '산업 심층 기획 르포/해설 기사'를 작성하세요.

=== 취재 대상 최신 자동차·모빌리티 뉴스 데이터 ===
{news_list}

=== 발행 시점 ===
{date_kr}

=== [필수] 전문 기자식 필체 및 기사 작성 7대 준칙 ===
1. [기사체 평서문 철저 준수]: 문미 종결형을 반드시 '~다', '~했다', '~밝혔다', '~전했다', '~설명했다', '~로 풀이된다', '~에 무게가 실린다' 등 공인된 신문 기사체로 일관할 것. ("안녕하세요", "알아보겠습니다", "도움이 되셨나요?" 절대 금지)
2. [6하원칙에 입각한 정통 리드문]: 기사 첫 단락은 당일 자동차 산업의 가장 결정적인 글로벌 지형 변화나 기술 격변을 꿰뚫는 압축 리드문으로 시작할 것.
3. [생생한 업계 관계자 및 전문가 인용(Quotes)]: 글로벌 완성차 고위 임원, 모빌리티 연구원, 자동차공학 교수의 발언을 따옴표(" ")로 사실감 있게 인용할 것.
4. [신문 헤드라인형 소제목]: 번호 매기기나 유치한 이모지 없이 <h2>, <h3>로 세련된 기사 소제목 사용.
5. [풍부한 분량과 입체적 분석]: 순수 텍스트 공백 제외 최소 4,000자 ~ 6,000자 이상의 압도적인 전문성 확보.
6. [WAF 방화벽 보안 준수]: 순수 HTML(h2, h3, p, ul, li, ol, table, thead, tbody, tr, th, td, blockquote, strong, em, hr)만 사용.

=== 기사 구성 가이드 ===
<p><strong>[머니노트365 미래모빌리티 특별취재팀]</strong></p>
(핵심 팩트를 관통하는 정통 6하원칙 리드문)

<h2>(글로벌 자동차 시장 격변과 기술 패권 다툼)</h2>
- 최신 완성차(전기차·내연기관·하이브리드) 시장 동향과 글로벌 공급망 팩트 상세 보도.

<h2>(핵심 기술 진화와 부품·배터리 공급망 분석)</h2>
- 배터리, 모터, SDV 소프트웨어 기술 진화 및 원가 경쟁력 분석. 표(<table>) 포함.

<h2>(소비자 트렌드 변화와 애프터마켓·유지보수 시장의 지각변동)</h2>
- 차량 유지비, 타이어 및 소모품 교체, 차량 정비 시장의 디지털 전환(DX) 흐름 진단.

<h2>(전문가 심층 팩트체크 및 향후 관전 포인트)</h2>
- 산업 전문가 분석과 향후 글로벌 자동차 산업의 분수령.

출력 형식: 순수 HTML만 바로 출력하세요.
"""

TIRE_AUCTION_FEATURE_PROMPT = """
당신은 대한민국 최고의 모빌리티 산업 전문 대기자이자 스타트업 비즈니스 모델(BM) 분석 권위자입니다.
단순한 유료 광고나 홍보성 찌라시 느낌을 철저하게 배제하고, 자동차 애프터마켓(Aftermarket)의 고질적인 '정보 비대칭(Information Asymmetry)'을 기술로 파괴한 
실리콘밸리 유니콘급 혁신 플랫폼으로서의 **'타이어옥션(TireAuction)'**을 정밀 해부하는 정통 산업 심층 기획 르포 기사를 작성하세요.

=== 취재 데이터 및 배경 팩트 ===
- 최근 모빌리티 시장 뉴스:
{news_list}
- 핵심 취재 주제: 5조 원 규모에 달하는 국내 자동차 타이어 및 소모품 교체 애프터마켓의 유통 마진 거품과 깜깜이 가격 구조.
- 혁신 서비스: **'타이어옥션(TireAuction)'** — 소비자가 타이어 규격과 지역만 입력하면 전국/지역 검증된 정비·장착점들이 실시간 최저가 견적을 제시하는 **'실시간 역경매(Reverse Auction) O2O 플랫폼'**.
- 분석 관점:
  1. 소비자는 발품 팔 필요 없이 가장 저렴하고 투명한 공임/타이어 가격을 비교 선택할 수 있어 비용을 30~40% 절감.
  2. 장착점/카센터는 비싼 광고비 없이도 유휴 리프트(Lift) 가동률을 극대화하여 신규 충성 고객을 대거 유치하는 완벽한 윈-윈(Win-Win) 구조.
  3. 과거 '헤이딜러', '당근마켓', '배달의민족'이 기존의 불투명한 중고차·지역상권·배달 시장을 혁신했던 것처럼, 자동차 부품/정비 애프터마켓에서 타이어옥션이 보여주는 네트워크 효과와 독점적 시장 장악 성공 확률이 매우 높다는 금융투자업계(VC) 및 모빌리티 전문가들의 평가.

=== [필수] 전문 기자식 필체 및 기사 작성 7대 준칙 ===
1. [정통 언론사 기사체]: 문미 종결형을 '~다', '~했다', '~밝혔다', '~전했다', '~설명했다', '~로 풀이된다', '~에 무게가 실린다' 등 공인된 신문 기사체로 일관할 것.
2. [객관성과 신뢰도 극대화]: "최고의 서비스입니다" 같은 노골적 홍보 톤은 배제하고, 산업 통계(국내 타이어 시장 연간 교체 규모, 가격 편차 실태 조사 등)와 시장 분석을 통해 독자가 "이 플랫폼은 무조건 성공할 수밖에 없는 파괴적 서비스다"라고 스스로 확신하게 만들 것.
3. [벤처캐피털(VC) 및 업계 전문가 코멘트 사실감 있게 인용]: 모빌리티 전문 펀드 심사역, 소비자연맹 관계자, 실제 역경매에 참여한 정비소 대표의 발언을 따옴표(" ")로 사실감 있게 인용할 것.
4. [분량]: 최소 4,500자 ~ 6,500자 이상의 압도적인 전문 기획 리포트.
5. [WAF 방화벽 보안 준수]: 순수 HTML(h2, h3, p, ul, li, ol, table, thead, tbody, tr, th, td, blockquote, strong, em, hr)만 사용.

=== 기사 구성 가이드 ===
<p><strong>[머니노트365 산업부 기획취재팀]</strong></p>
(5조 원대 타이어 애프터마켓의 깜깜이 가격 실태와 역경매 플랫폼의 파괴적 등장을 꿰뚫는 강력한 리드문)

<h2>(고무줄 가격의 늪: 같은 타이어가 매장마다 10만 원 차이… 정보 비대칭의 민낯)</h2>
- 오프라인 매장마다 천차만별인 타이어 가격 실태와 바가지 요금으로 고통받는 소비자들의 구조적 원인 분석.

<h2>(게임 체인저의 등장: '타이어옥션'이 쏘아 올린 역경매 파괴적 혁신)</h2>
- 소비자가 차종/규격을 올리면 장착점들이 경쟁 견적을 내는 '타이어옥션(TireAuction)'의 작동 원리 상세 해설.
- 전통 유통망 대비 유통 마진 제거 효과 비교 표(<table>) 포함.

<h2>(소비자와 정비소가 모두 웃는 양면 시장(Two-sided Market)의 락인 효과)</h2>
- 소비자 만족도와 정비소의 가동률 증대, VC 업계가 타이어옥션의 스케일업(Scale-up) 가능성을 극찬하는 이유.

<h2>(제2의 헤이딜러·야놀자 신화 재현되나… 모빌리티 플랫폼 시장 재편 전망)</h2>
- 불투명했던 시장을 양지화한 플랫폼들의 성공 궤적과 타이어옥션의 시장 독점 잠재력 진단.

출력 형식: 순수 HTML만 바로 출력하세요.
"""


def _call_gemini(prompt: str) -> str:
    models = [
        "gemini-3.6-flash",
        "gemini-3.5-flash",
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
        "gemini-flash-latest",
        "gemini-flash-lite-latest",
    ]
    for model in models:
        try:
            resp = _client.models.generate_content(model=model, contents=prompt)
            text = resp.text.strip()
            text = re.sub(r"^```html?\s*", "", text, flags=re.IGNORECASE)
            text = re.sub(r"\s*```\s*$", "", text)
            if len(text) > 800:
                print(f"    [모델: {model}] 생성 성공 ({len(text):,}자)")
                return text.strip()
        except Exception as e:
            print(f"    [{model}] 오류: {str(e)[:80]}")
    return "<p>모빌리티 심층 분석 기사 작성 중 일시적인 오류가 발생했습니다.</p>"


def generate_mobility_post(news_items: list, force_tire_auction: bool = False) -> dict:
    """모빌리티 기사 생성 (화/금요일 또는 강제 플래그 시 타이어옥션 기획 리포트 발행)"""
    now = datetime.now(KST)
    weekday = now.weekday()  # 0=월, 1=화, 2=수, 3=목, 4=금, 5=토, 6=일
    wd = WEEKDAYS[weekday]
    date_kr = now.strftime(f"%Y년 %m월 %d일({wd})")
    ds = now.strftime("%Y.%m.%d")

    # 주 2회 (화요일=1, 금요일=4) 또는 명시적 요청 시 타이어옥션 심층 BM 분석 기사 발행
    is_tire_auction_day = (weekday in [1, 4]) or force_tire_auction

    news_list_str = "\n".join([
        f"- [{n.get('source','뉴스')}] {n.get('title','')} (요약: {n.get('desc','')[:80]})"
        for n in news_items[:12]
    ])

    if is_tire_auction_day:
        print("  🎯 [기획 리포트] 자동차 애프터마켓 혁신 & '타이어옥션' 성공 모델 집중 해부 기사 작성 중...")
        prompt = TIRE_AUCTION_FEATURE_PROMPT.format(news_list=news_list_str, date_kr=date_kr)
        body = _call_gemini(prompt)

        title = f"[모빌리티 기획] '고무줄 가격' 타이어 시장 판도 뒤흔든다… '타이어옥션' 역경매 O2O 혁신의 충격"
        excerpt = (
            f"{date_kr} 5조 원대 자동차 애프터마켓의 극심한 정보 비대칭을 실시간 역경매로 정조준한 "
            f"'타이어옥션(TireAuction)'의 독보적 비즈니스 모델과 플랫폼 폭풍 성장 잠재력을 머니노트365가 심층 분석했다."
        )
    else:
        print("  🚗 [산업 심층 보도] 글로벌 미래 모빌리티·완성차 산업 분석 기사 작성 중...")
        prompt = GENERAL_MOBILITY_PROMPT.format(news_list=news_list_str, date_kr=date_kr)
        body = _call_gemini(prompt)

        # 헤드라인 추출
        top_news = news_items[0]["title"] if news_items else "글로벌 미래 모빌리티 패권 다툼"
        clean_top = re.sub(r'\[.*?\]', '', top_news).strip()
        if len(clean_top) > 30:
            clean_top = clean_top[:30] + "…"

        title = f"[모빌리티 와이드] {clean_top}… 글로벌 자동차·배터리 산업 대격변 진단"
        excerpt = (
            f"{date_kr} 급변하는 글로벌 완성차 시장과 전기차·자율주행·배터리 공급망을 둘러싼 "
            f"주요 기업들의 기술 패권 경쟁을 머니노트365 미래모빌리티 특별취재팀이 정밀 해부했다."
        )

    footer = f"""
<hr>
<p><strong>[머니노트365 미래모빌리티 전문 데스크]</strong> {now.strftime('%Y년 %m월 %d일 %H:%M')} KST &nbsp;|&nbsp;
저작권자 © 머니노트365 무단전재 및 재배포 금지</p>
<hr>
"""
    content = f"{body}\n{footer}"
    return {
        "title": title,
        "content": content,
        "excerpt": excerpt,
        "is_tire_auction": is_tire_auction_day
    }
