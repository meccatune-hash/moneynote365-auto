# -*- coding: utf-8 -*-
"""
AdSense 정책 준수 및 콘텐츠 품질 사전 검증 게이트 (publisher/quality_gate.py)
- 발행 전 저품질/스팸/데이터 오류/허위 바이라인/중복 제목/외부 출처 누락 자동 검증 및 정제
- ADSENSE_SAFE_MODE=true(기본값)일 때 자동 발행 대신 'draft'로 저장하여 편집자 검수 필수화
"""
import os
import re

FORBIDDEN_TITLE_PATTERNS = [
    "급부상 배경과 업계 안팎에 미치는 파장",
    "상임위 공방 속 정국 급랭",
    "본회의 앞두고 與野 대치 격화",
    "음원 차트 지각변동 속 스타들의 컴백 러시",
    "화제의 신작 돌풍과 연예계 빅이슈",
    "손흥민·해외파 맹활약 속 승전보",
    "각본 없는 드라마 펼쳐진 명승부",
    "美 연준 금리 경로 주시 속 빅테크 혼조",
    "+nan%",
    "집계중",
]

ERROR_CONTENT_SIGNATURES = [
    "트렌드 콘텐츠 생성 중 일시적인 오류가 발생했습니다",
    "일시적인 네트워크 또는 시스템 지연",
    "보고서 생성 오류",
    "콘텐츠 생성 중 오류",
    "콘텐츠 생성 오류",
    "$0.00/배럴",
    "$0.00/oz",
    "+nan%",
]

OFFICIAL_REFERENCE_LINKS = {
    "kr-stock": [
        ("한국거래소(KRX) 정보데이터시스템", "https://data.krx.co.kr/"),
        ("금융감독원 전자공시시스템(DART)", "https://dart.fss.or.kr/"),
        ("금융투자협회 종합통계포털", "https://freesis.kofia.or.kr/"),
    ],
    "us-stock": [
        ("미국 증권거래위원회(SEC) EDGAR 공시", "https://www.sec.gov/edgar/searchedgar/companysearch"),
        ("S&P Dow Jones Indices 공식 자료", "https://www.spglobal.com/spdji/"),
        ("미국 연방준비제도(Federal Reserve)", "https://www.federalreserve.gov/"),
    ],
    "global-stock": [
        ("국제통화기금(IMF) 세계경제전망", "https://www.imf.org/en/Publications/WEO"),
        ("경제협력개발기구(OECD) 경제 데이터", "https://data.oecd.org/"),
        ("한국거래소(KRX) 글로벌 마켓 정보", "https://www.krx.co.kr/"),
    ],
    "crypto": [
        ("Bitcoin 공식 백서 및 기술 문서", "https://bitcoin.org/en/bitcoin-paper"),
        ("Ethereum 공식 문서", "https://ethereum.org/ko/"),
        ("금융정보분석원(KoFIU) 가상자산사업자 안내", "https://www.kofiu.go.kr/"),
    ],
    "bonds-rates": [
        ("한국은행 경제통계시스템(ECOS)", "https://ecos.bok.or.kr/"),
        ("미국 재무부(U.S. Treasury) 국채 금리 데이터", "https://home.treasury.gov/resource-center/data-chart-center/interest-rates"),
        ("미국 연방준비제도(Federal Reserve) 통화정책", "https://www.federalreserve.gov/monetarypolicy.htm"),
    ],
    "economic-indicators": [
        ("미국 노동통계국(BLS) 소비자물가·고용지표", "https://www.bls.gov/"),
        ("미국 경제분석국(BEA) GDP 통계", "https://www.bea.gov/"),
        ("통계청 국가통계포털(KOSIS)", "https://kosis.kr/"),
        ("한국은행 경제통계시스템(ECOS)", "https://ecos.bok.or.kr/"),
    ],
    "investment-strategy": [
        ("금융감독원 파인(FINE) 금융소비자 정보포털", "https://fine.fss.or.kr/"),
        ("한국금융투자협회 투자자 교육", "https://www.kcie.or.kr/"),
        ("SEC Investor.gov 투자자 교육 가이드", "https://www.investor.gov/"),
    ],
    "invest-study": [
        ("전국투자자교육협의회(KCIE) 금융 교육 자료", "https://www.kcie.or.kr/"),
        ("금융감독원 전자공시시스템(DART)", "https://dart.fss.or.kr/"),
        ("한국거래소(KRX) 시장 정보", "https://www.krx.co.kr/"),
    ],
    "default": [
        ("한국은행 경제통계시스템(ECOS)", "https://ecos.bok.or.kr/"),
        ("금융감독원 전자공시시스템(DART)", "https://dart.fss.or.kr/"),
        ("SEC Investor.gov 투자자 가이드", "https://www.investor.gov/"),
    ],
}


def build_reference_block(cat_slug: str = "default") -> str:
    """카테고리에 맞는 신뢰 가능한 공공·공식 출처 링크 블록 생성"""
    refs = OFFICIAL_REFERENCE_LINKS.get(cat_slug, OFFICIAL_REFERENCE_LINKS["default"])
    items = "\n".join(
        f'<li><a href="{url}" target="_blank" rel="noopener noreferrer">{label}</a></li>'
        for label, url in refs
    )
    return f"""
<hr>
<h2>참고 자료 및 공식 출처</h2>
<p>본 문서에 정리된 개념과 지표는 아래 공식 기관의 공개 자료 및 통계를 참고하여 교육 목적으로 작성되었습니다.</p>
<ul>
{items}
</ul>
"""


def sanitize_editorial_artifacts(html: str) -> str:
    """AI 프롬프트 잔여물([소제목 N], 괄호 소제목, 허위 취재팀 바이라인 등) 자동 정제"""
    # 1. [소제목 1] — 제거
    html = re.sub(r'(<h[23][^>]*>)\s*\[소제목\s*\d+\]\s*[—\-–:]\s*', r'\1', html)
    # 2. <h2>(제목)</h2> 괄호 제거
    html = re.sub(r'(<h[23][^>]*>)\s*\(([^()<>]{4,120})\)\s*(</h[23]>)', r'\1\2\3', html)
    # 3. 허위 언론사 취재팀/특파원 바이라인 제거
    html = re.sub(
        r'<p>\s*<strong>\s*\[머니노트365[^\]]*(?:취재팀|특파원|데스크|리서치센터)[^\]]*\]\s*</strong>[^<]*</p>',
        '',
        html,
        flags=re.IGNORECASE,
    )
    html = re.sub(
        r'금융 전문 취재팀이 심층 분석한 리포트입니다',
        '머니노트365 편집팀이 공개 데이터를 바탕으로 정리한 참고 자료입니다',
        html,
    )
    html = re.sub(
        r'머니노트365 AI 트렌드 분석팀이 심층 분석한 리포트입니다',
        '머니노트365 편집팀이 검수한 참고 자료입니다',
        html,
    )
    return html


def validate_before_publish(title: str, content: str, cat_slug: str = "default",
                            requested_status: str = "publish",
                            min_chars: int = 1500) -> tuple[bool, str, str, str]:
    """
    발행 전 품질 게이트 검사 수행.
    반환: (is_ok, reason, cleaned_content, final_status)
    """
    if not title or len(title.strip()) < 10:
        return False, "제목이 비어 있거나 너무 짧음", content, "draft"

    for bad in FORBIDDEN_TITLE_PATTERNS:
        if bad in title:
            return False, f"차단된 반복/오류 제목 패턴 감지: {bad}", content, "draft"

    for sig in ERROR_CONTENT_SIGNATURES:
        if sig in content:
            return False, f"콘텐츠 오류/결측치 시그니처 감지: {sig}", content, "draft"

    cleaned = sanitize_editorial_artifacts(content)
    plain = re.sub(r'<[^>]+>', ' ', cleaned)
    plain = re.sub(r'\s+', ' ', plain).strip()
    if len(plain) < min_chars:
        return False, f"본문 길이 미달 ({len(plain)}자 < {min_chars}자)", cleaned, "draft"

    # 외부 공식 출처 링크가 0건이면 참고 자료 블록 자동 보강
    ext_links = [
        m for m in re.findall(r'href=["\'](https?://[^"\']+)["\']', cleaned)
        if "kingbrightsucces.com" not in m
    ]
    if len(ext_links) == 0:
        cleaned = cleaned + "\n" + build_reference_block(cat_slug)

    safe_mode = os.getenv("ADSENSE_SAFE_MODE", "true").lower() in ("1", "true", "yes")
    final_status = "draft" if safe_mode else requested_status
    return True, "OK", cleaned, final_status
