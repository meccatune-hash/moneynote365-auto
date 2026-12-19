# -*- coding: utf-8 -*-
"""
머니노트365 애드센스 정책 준수 상록 금융 교육 가이드 자동 발행 엔진 (main_evergreen_auto.py)
- 매주 화·금 오전 10:00 KST (주 2회, 1회 1편) 고품질 금융 교육 가이드 1편 자동 생성·검증·발행
- 중복 방지(기존 WP 전수 대조), 8개 카테고리 균형 배정, 100% 로열티 프리 이미지, 공식 기관 출처 필수 포함
- quality_gate.py 통과 실패 시 발행 자동 차단, 발행 후 WP Super Cache 공식 API로 캐시 삭제 및 자가 진단 실행
"""
import os
import re
import sys
import json
import time
import base64
import argparse
from pathlib import Path
from collections import Counter
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
try:
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
except Exception:
    pass

load_dotenv(ROOT / ".env")

from report.gemini_helper import call_gemini_resilient
from publisher.image_manager import enrich_post_with_images
from publisher.quality_gate import build_reference_block, validate_before_publish
from publisher.wp_publisher import sanitize_for_waf, publish_post, get_or_create_tag

WP_URL = os.getenv("WP_URL", "https://kingbrightsucces.com").rstrip("/")
WP_API_URL = os.getenv("WP_API_URL", f"{WP_URL}/wp-json/wp/v2").rstrip("/")
WP_USERNAME = os.getenv("WP_USERNAME", "")
WP_PASSWORD = os.getenv("WP_PASSWORD", "")

CAT_IDS = {
    "kr-stock": 23,
    "us-stock": 24,
    "global-stock": 25,
    "crypto": 26,
    "bonds-rates": 27,
    "economic-indicators": 30,
    "investment-strategy": 31,
    "invest-study": 32,
}

EVERGREEN_AUTO_PROMPT = """당신은 금융 소비자 교육 전문 에디터입니다.
아래 주제로 개인 투자자와 금융 입문자가 오래 참고할 수 있는 정확하고 깊이 있는 금융 교육 가이드를 작성하세요.

제목: {title}
핵심 키워드: {keyword}
다룰 핵심 내용: {focus}

=== 엄격 준수 원칙 ===
1. 순수 HTML 태그만 사용: h2, h3, p, ul, li, ol, table, thead, tbody, tr, th, td, blockquote, strong, em, hr
2. style 속성, div, span, img, iframe, script, 마크다운(```) 절대 금지.
3. 소제목(<h2>, <h3>)에 '[소제목 1]' 같은 번호 태그나 '(괄호 감싸기)'를 절대 쓰지 말 것.
4. 존재하지 않는 전문가 인터뷰나 가상의 인물 사례를 절대 지어내지 말 것.
5. 실시간 미확인 주가나 단정적인 시장 예측을 피하고, 제도·공식·원리·비교 기준 중심으로 정확하게 설명할 것.
6. 특정 금융상품·종목의 매수·매도를 권유하지 말 것.
7. 공백 포함 5,500자 ~ 7,500자 분량으로 충실하게 작성하고, 비교 표(<table>)를 최소 1개 이상 포함할 것.

=== 권장 구성 ===
<h2>핵심 요약</h2>
<h2>기본 개념과 작동 원리</h2>
<h2>핵심 지표 및 유형 비교</h2> (<table> 비교표 포함)
<h2>실전 활용 기준 및 체크리스트</h2>
<h2>초보자가 주의해야 할 리스크와 오해</h2>
<h2>자주 묻는 질문 (FAQ)</h2> (4~5개 Q&A)
<h2>투자 유의사항</h2>

순수 HTML만 출력하세요.
"""


def _auth_headers():
    tok = base64.b64encode(f"{WP_USERNAME}:{WP_PASSWORD}".encode()).decode()
    return {"Authorization": f"Basic {tok}", "Content-Type": "application/json"}


def fetch_existing_posts_and_counts():
    """기존 발행·초안 포스트 제목 목록과 카테고리별 발행 편수 조회"""
    hdrs = _auth_headers()
    existing_titles = []
    cat_counts = Counter({cid: 0 for cid in CAT_IDS.values()})
    page = 1
    total_pages = 1
    while page <= total_pages:
        r = requests.get(
            f"{WP_API_URL}/posts?status=publish&per_page=100&page={page}&_fields=title,categories",
            headers=hdrs,
            timeout=20,
        )
        if r.status_code != 200:
            break
        total_pages = int(r.headers.get("X-WP-TotalPages", 1))
        for p in r.json():
            existing_titles.append(p.get("title", {}).get("rendered", "").lower())
            for cid in p.get("categories", []):
                if cid in cat_counts:
                    cat_counts[cid] += 1
        page += 1
    return existing_titles, cat_counts


def select_next_topics(count: int = 1):
    """중복되지 않고 현재 포스트 수가 가장 적은 카테고리 우선으로 주제 선별"""
    queue_path = ROOT / "data" / "evergreen_topic_queue.json"
    topics = json.loads(queue_path.read_text(encoding="utf-8"))
    existing_titles, cat_counts = fetch_existing_posts_and_counts()

    available = []
    for t in topics:
        norm_title = t["title"].lower()
        kw_tokens = [w for w in t["keyword"].lower().split() if len(w) >= 2]
        already_title = any(norm_title[:20] in et for et in existing_titles)
        already_kw = len(kw_tokens) >= 2 and any(all(tok in et for tok in kw_tokens[:2]) for et in existing_titles)
        if not already_title and not already_kw:
            available.append(t)

    # 현재 포스트 수가 가장 적은 카테고리 순으로 정렬하여 8개 카테고리 균형 유지
    available.sort(key=lambda x: cat_counts.get(CAT_IDS.get(x["cat"], 0), 999))
    return available[:count]


def flush_wp_super_cache():
    """WP Super Cache 공식 REST API로 캐시 삭제"""
    try:
        r = requests.post(
            f"{WP_URL}/wp-json/wp-super-cache/v1/cache",
            headers=_auth_headers(),
            json={"clear": True},
            timeout=15,
        )
        print(f"  [CACHE] WP Super Cache 공식 API 삭제: HTTP {r.status_code} {r.text[:80]}")
    except Exception as e:
        print(f"  [WARN] 캐시 삭제 건너뜀: {e}")


def run(count: int = 1, dry_run: bool = False):
    print("=" * 65)
    print("  머니노트365 애드센스 안전 상록 교육 가이드 자동 파이프라인")
    print("=" * 65)

    chosen = select_next_topics(count=count)
    if not chosen:
        print("  [INFO] 대기 큐의 모든 주제가 이미 발행되었습니다. data/evergreen_topic_queue.json에 새 주제를 추가해 주세요.")
        return

    published = 0
    for idx, topic in enumerate(chosen, 1):
        cat_slug = topic["cat"]
        cat_id = CAT_IDS.get(cat_slug, 32)
        print(f"\n[{idx}/{len(chosen)}] [{cat_slug}] {topic['title']}")

        if dry_run:
            print("  [DRY-RUN] 실제 생성·발행 생략")
            continue

        body = call_gemini_resilient(
            EVERGREEN_AUTO_PROMPT.format(**topic),
            min_len=2500,
            fallback_text="",
        )
        if not body:
            print("  [FAIL] Gemini 원고 생성 실패로 건너뜁니다.")
            continue

        # 공식 기관 출처 블록 부착
        body_with_refs = body + "\n" + build_reference_block(cat_slug)

        # 사전 품질 게이트 검증
        ok, reason, cleaned_body, _ = validate_before_publish(
            title=topic["title"],
            content=body_with_refs,
            cat_slug=cat_slug,
            requested_status="publish",
            min_chars=2500,
        )
        if not ok:
            print(f"  [BLOCKED] 품질 게이트 미통과: {reason}")
            continue

        # 로열티 프리(Unsplash) 이미지 2장 배정
        feat_id, content_with_imgs = enrich_post_with_images(
            content=cleaned_body,
            category_type=cat_slug,
            title=topic["title"],
            max_images=2,
        )

        excerpt = f"{topic['title']} — 핵심 개념, 비교표, 실전 체크리스트와 주의사항을 공식 기관 자료에 근거해 정리한 금융 교육 가이드입니다."

        # 태그 매핑
        tag_ids = []
        for kw in [topic["keyword"].split()[0], "금융교육", "투자공부"]:
            tid = get_or_create_tag(kw, kw.lower().replace(" ", "-"))
            if tid:
                tag_ids.append(tid)

        pid, url = publish_post(
            title=topic["title"],
            content=sanitize_for_waf(content_with_imgs),
            category_ids=[cat_id],
            tag_ids=tag_ids,
            featured_media_id=feat_id,
            excerpt=excerpt,
            status="publish",
            cat_slug=cat_slug,
        )
        if pid:
            published += 1
            print(f"  [OK] 발행 완료 (ID={pid}): {url}")
        time.sleep(2)

    if published > 0:
        flush_wp_super_cache()
        print("\n[POST-CHECK] 애드센스 자가 진단 스크립트 자동 실행...")
        from setup.adsense_audit_check import run_audit
        run_audit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AdSense-safe Evergreen Financial Guide Auto Publisher")
    parser.add_argument("--count", type=int, default=1, help="1회 실행 시 발행 편수 (권장: 1)")
    parser.add_argument("--dry-run", action="store_true", help="다음 발행 예정 주제만 확인")
    args = parser.parse_args()
    run(count=max(1, min(args.count, 2)), dry_run=args.dry_run)
