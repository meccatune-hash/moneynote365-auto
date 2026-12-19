# -*- coding: utf-8 -*-
"""
머니노트365 (kingbrightsucces.com) 구글 애드센스 승인 자가 진단 스크립트
실행: python setup/adsense_audit_check.py

점검 항목:
1. 발행 포스트 수량 및 카테고리 분포 (권장 25~50편, 빈/주제이탈 카테고리 여부)
2. 콘텐츠 품질 전수 검사 (글자 수 미달, 외부 공식 출처 링크 유무, 중복 제목/슬러그, AI 잔여물, $0.00/nan% 오류)
3. 저작권 리스크 검사 (외부 언론사/Bing 스크래핑 캡션 및 임시 보도사진 여부)
4. 필수 신뢰·정책 페이지 7종 HTTP 200 & 본문 충실도 점검
5. 기술적 SEO 및 애드센스 크롤링 점검 (robots.txt, sitemap_index.xml, ads.txt, HTTPS 일관성, H1 개수)
"""
import os
import re
import sys
import base64
from collections import Counter
from pathlib import Path
import requests
from dotenv import load_dotenv

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

WP_URL = os.getenv("WP_URL", "https://kingbrightsucces.com").rstrip("/")
API = os.getenv("WP_API_URL", f"{WP_URL}/wp-json/wp/v2").rstrip("/")
TOK = base64.b64encode(
    f"{os.getenv('WP_USERNAME', '')}:{os.getenv('WP_PASSWORD', '')}".encode()
).decode()
HDRS = {"Authorization": f"Basic {TOK}"}


def run_audit():
    print("=" * 70)
    print(f"  Google AdSense Readiness Audit — {WP_URL}")
    print("=" * 70)

    # 1. Fetch categories
    cats = requests.get(f"{API}/categories?per_page=100", headers=HDRS, timeout=20).json()
    cat_map = {c["id"]: c for c in cats}

    # 2. Fetch all published posts
    posts = []
    page = 1
    total_pages = 1
    while page <= total_pages:
        r = requests.get(
            f"{API}/posts?status=publish&per_page=100&page={page}&_fields=id,date,slug,title,categories,content,link",
            headers=HDRS,
            timeout=30,
        )
        if r.status_code != 200:
            break
        total_pages = int(r.headers.get("X-WP-TotalPages", 1))
        posts.extend(r.json())
        page += 1

    print(f"\n[1] 발행 콘텐츠 현황: 총 {len(posts)}편")
    cat_counter = Counter()
    title_counter = Counter()
    issues = Counter()

    for p in posts:
        title = p["title"]["rendered"]
        html = p["content"]["rendered"]
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()
        title_counter[title] += 1
        for cid in p["categories"]:
            if cid in cat_map:
                cat_counter[cat_map[cid]["name"]] += 1

        if len(text) < 1500:
            issues["thin_under_1500_chars"] += 1
        ext = [
            u for u in re.findall(r'href=["\'](https?://[^"\']+)["\']', html)
            if "kingbrightsucces.com" not in u
        ]
        if len(ext) == 0:
            issues["zero_external_citations"] += 1
        if re.search(r"\[소제목\s*\d+\]", html):
            issues["ai_placeholder_sojemok"] += 1
        if re.search(r"<h[23][^>]*>\s*\([^)]+\)\s*</h[23]>", html):
            issues["ai_placeholder_paren_heading"] += 1
        if re.search(r"기획취재팀|특별취재팀|금융 전문 취재팀|AI 트렌드 분석팀", html):
            issues["fake_newsroom_byline"] += 1
        if re.search(r"\$0\.00/배럴|\+nan%|집계중", html + " " + title):
            issues["broken_data_error"] += 1
        if re.search(r"temp_trend_", html) or re.search(r"사진 출처:\s*(?:이데일리|연합뉴스|SBS|MBC|Sanook|i\.ytimg|blogthumb)", html, re.I):
            issues["scraped_press_image"] += 1
        if re.search(r"-\d+$", p["slug"]):
            issues["duplicate_slug_suffix"] += 1

    for cname, cnt in cat_counter.most_common():
        print(f"    - {cname}: {cnt}편")

    dup_titles = sum(1 for _, c in title_counter.items() if c > 1)
    if dup_titles:
        issues["duplicate_titles"] = dup_titles

    print("\n[2] 콘텐츠 품질·정책 결함 검사")
    if not issues:
        print("    [PASS] 발견된 콘텐츠 정책 결함 0건!")
    else:
        for k, v in issues.most_common():
            print(f"    [WARN] {k}: {v}건")

    # 3. Essential pages check
    print("\n[3] 필수 신뢰·법적 페이지 7종 점검")
    req_pages = [
        ("소개", "/about/"),
        ("편집 원칙", "/ai-disclosure/"),
        ("문의하기", "/contact/"),
        ("개인정보처리방침", "/privacy-policy/"),
        ("이용약관", "/terms/"),
        ("투자 면책조항", "/disclaimer/"),
        ("저작권 정책", "/copyright/"),
        ("학습 로드맵", "/roadmap/"),
    ]
    for label, path in req_pages:
        r = requests.get(f"{WP_URL}{path}", timeout=15, allow_redirects=True)
        h1_cnt = len(re.findall(r"<h1\b", r.text, re.I))
        mark = "PASS" if r.status_code == 200 and h1_cnt == 1 else "WARN"
        print(f"    [{mark}] {label:10s} ({path:17s}) -> HTTP {r.status_code} | H1={h1_cnt} | final={r.url}")

    # 4. Technical SEO & AdSense endpoints
    print("\n[4] 기술적 SEO 및 AdSense 크롤링 점검")
    for ep in ["/robots.txt", "/sitemap_index.xml", "/ads.txt"]:
        r = requests.get(f"{WP_URL}{ep}", timeout=15, allow_redirects=True)
        has_http = "http://kingbrightsucces.com" in r.text
        extra = " (주의: http:// URL 포함 — WP 관리자 > 설정 > 일반에서 https:// 변경 필요)" if has_http else ""
        print(f"    - {ep:18s}: HTTP {r.status_code} | bytes={len(r.content)}{extra}")

    # Check homepage H1 & AdSense tag
    r_home = requests.get(f"{WP_URL}/", timeout=15)
    home_h1 = len(re.findall(r"<h1\b", r_home.text, re.I))
    has_adsense = "ca-pub-1837410020280817" in r_home.text
    has_search = 'name="s"' in r_home.text
    print(f"    - 홈페이지 점검      : HTTP {r_home.status_code} | H1={home_h1} | AdSense={has_adsense} | SearchBar={has_search}")

    if posts:
        sample_url = posts[0]["link"]
        r_post = requests.get(sample_url, timeout=15)
        post_h1 = len(re.findall(r"<h1\b", r_post.text, re.I))
        print(f"    - 샘플 글 H1 점검    : HTTP {r_post.status_code} | H1={post_h1} | {sample_url[:65]}")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    run_audit()
