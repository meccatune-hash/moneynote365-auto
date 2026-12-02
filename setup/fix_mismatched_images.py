# -*- coding: utf-8 -*-
"""
기존 발행 포스트 중 관련 없는 고정 이미지(Unsplash 폴백 등)가 들어간 글들을
기사 제목/주제에 맞는 실제 관련 이미지로 일괄 교체하는 스크립트
- 첫 화면에 노출되는 모든 카테고리의 최신 글들을 우선 처리
"""
import os
import re
import sys
import time
import requests
import base64
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
try:
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
except Exception:
    pass

from dotenv import load_dotenv
load_dotenv()

from publisher.image_manager import (
    extract_image_query,
    search_keyword_images,
    download_and_upload_image,
    make_image_block,
)

api = os.getenv("WP_API_URL")
user = os.getenv("WP_USERNAME")
pw = os.getenv("WP_PASSWORD")
tok = base64.b64encode(f"{user}:{pw}".encode()).decode()
hdrs = {"Authorization": f"Basic {tok}", "Content-Type": "application/json"}

# 카테고리 ID -> 슬러그 매핑 로드
CAT_MAP = {}
r_cats = requests.get(f"{api}/categories?per_page=100", headers=hdrs, timeout=15)
if r_cats.status_code == 200:
    for c in r_cats.json():
        CAT_MAP[c["id"]] = c["slug"]


def strip_old_wp_images(html: str) -> str:
    """본문 내 기존 wp:image 블록 및 figure.wp-block-image 제거"""
    html = re.sub(
        r'<!--\s*wp:image[^>]*-->.*?<!--\s*/wp:image\s*-->',
        '',
        html,
        flags=re.DOTALL
    )
    html = re.sub(
        r'<figure class="wp-block-image[^>]*>.*?</figure>',
        '',
        html,
        flags=re.DOTALL
    )
    html = re.sub(r'\n{3,}', '\n\n', html)
    return html.strip()


def insert_images_into_content(content: str, uploaded: list) -> str:
    """업로드된 새 이미지들을 본문 상단/중간/하단에 자연스럽게 배치"""
    updated = content
    img1 = make_image_block(uploaded[0])
    if "</p>" in updated:
        idx = updated.find("</p>") + 4
        updated = updated[:idx] + "\n" + img1 + "\n" + updated[idx:]
    elif "<hr>" in updated:
        updated = updated.replace("<hr>", f"<hr>\n{img1}", 1)
    else:
        updated = img1 + "\n" + updated

    if len(uploaded) > 1:
        img2 = make_image_block(uploaded[1])
        h2_matches = [m.start() for m in re.finditer(r'<h2\b', updated)]
        if len(h2_matches) >= 3:
            pos = h2_matches[2]
            updated = updated[:pos] + img2 + "\n" + updated[pos:]
        elif len(h2_matches) >= 2:
            pos = h2_matches[1]
            updated = updated[:pos] + img2 + "\n" + updated[pos:]
        else:
            updated += "\n" + img2

    if len(uploaded) > 2:
        img3 = make_image_block(uploaded[2])
        h2_matches = [m.start() for m in re.finditer(r'<h2\b', updated)]
        if len(h2_matches) >= 4:
            pos = h2_matches[-1]
            updated = updated[:pos] + img3 + "\n" + updated[pos:]
        else:
            updated += "\n" + img3

    return updated


def fix_posts(target_post_ids: list):
    total = len(target_post_ids)
    print(f"총 {total}개 포스트의 이미지 관련성 일괄 정비 시작...\n")
    ok_cnt = 0

    for i, pid in enumerate(target_post_ids, 1):
        try:
            r = requests.get(f"{api}/posts/{pid}?context=edit", headers=hdrs, timeout=15)
            if r.status_code != 200:
                continue
            p = r.json()
            title = p.get("title", {}).get("raw", "") or p.get("title", {}).get("rendered", "")
            content = p.get("content", {}).get("raw", "") or p.get("content", {}).get("rendered", "")
            cats = p.get("categories", [])
            cat_slug = CAT_MAP.get(cats[0], "default") if cats else "default"

            # 이미 실제 키워드 검색으로 교체된 흔적('관련 보도 사진')이 있고 temp_wp_가 아닌 경우는 스킵 가능
            # 단, temp_wp_가 포함된 글 또는 폴백 문구('뉴욕증시 자료', '정치 현장 자료' 등)가 있는 글은 무조건 교체
            fallback_markers = [
                "정치 현장 자료", "정책 보도 자료", "국회 현장 자료",
                "연예가 보도자료", "방송가 소식", "문화예술 자료",
                "스포츠 현장 자료", "스포츠 경기 취재 자료", "스포츠 미디어",
                "글로벌 뉴스 데스크", "해외 비즈니스", "국제 통상 자료",
                "금융시장 분석", "뉴욕증시 자료", "투자시장 리포트",
                "한국 거래소 자료", "시장 리서치", "증시 데이터 분석",
                "국제 금융 시장", "글로벌 증권 브리핑", "글로벌 리포트",
                "가상자산 리서치", "암호화폐 시장 동향", "디지털 에셋 뉴스",
                "통화정책 자료", "채권시장 분석", "금융 통계",
                "경제 통계청 자료", "매크로 지표 리포트", "국제 경제 기구",
                "파생시장 브리핑", "시장 전략 자료", "선물옵션 분석",
                "투자 전략 연구", "자산운용 인사이트", "투자 리포트",
                "투자 공부방", "금융 아카데미", "투자 가이드",
                "공매도 종합 포털", "증시 리스크 분석", "시장 데이터",
                "자동차 산업 자료", "타이어 애프터마켓", "모빌리티 리서치",
                "머니노트365 자료", "산업 비즈니스 자료", "미디어 인사이트"
            ]
            has_fallback = any(m in content for m in fallback_markers)
            has_no_img = "<img " not in content or not p.get("featured_media")

            if not has_fallback and not has_no_img:
                print(f"[{i}/{total}] ID {pid} ({cat_slug}) - 이미 실제 보도 사진 보유 (유지)")
                continue

            query = extract_image_query(title, cat_slug)
            print(f"[{i}/{total}] ID {pid} ({cat_slug}) | 검색어: '{query}'")
            candidates = search_keyword_images(query, max_results=10)

            uploaded = []
            for idx, c in enumerate(candidates, 1):
                if len(uploaded) >= 3:
                    break
                res = download_and_upload_image(
                    image_url=c["url"],
                    caption=c["caption"],
                    source=c["source"],
                    title_for_alt=title,
                    idx=len(uploaded) + 1
                )
                if res:
                    uploaded.append(res)

            if not uploaded:
                print(f"  ⚠️ 이미지 검색/다운로드 실패로 건너뜀")
                continue

            clean_body = strip_old_wp_images(content)
            new_body = insert_images_into_content(clean_body, uploaded)
            new_fm = uploaded[0]["id"]

            up = requests.post(
                f"{api}/posts/{pid}",
                headers=hdrs,
                json={"content": new_body, "featured_media": new_fm},
                timeout=25
            )
            if up.status_code == 200:
                ok_cnt += 1
                print(f"  ✅ 교체 완료! (사진 {len(uploaded)}장, 대표 ID: {new_fm})")
            else:
                print(f"  ❌ 업데이트 실패: {up.status_code}")

            time.sleep(0.5)
        except Exception as e:
            print(f"  ❌ 오류 (ID {pid}): {e}")

    print(f"\n✨ 완료: 총 {ok_cnt}개 포스트의 이미지를 관련성 높은 실제 사진으로 교체했습니다.")


if __name__ == "__main__":
    # 첫 화면 모든 섹션에 노출되는 최신 글들 + 각 주요 카테고리 최신 6개씩 수집
    target_ids = []
    seen = set()

    # 1. 전체 최신 30개
    r_latest = requests.get(f"{api}/posts?per_page=30&status=publish&_fields=id", headers=hdrs, timeout=15)
    for p in r_latest.json():
        if p["id"] not in seen:
            seen.add(p["id"])
            target_ids.append(p["id"])

    # 2. 첫 화면에 노출되는 주요 카테고리별 최신 6개씩 추가
    homepage_cats = [496, 196, 22, 24, 23, 26, 184, 163, 164, 31, 32, 30, 27, 100]
    for cid in homepage_cats:
        r_c = requests.get(f"{api}/posts?categories={cid}&per_page=6&status=publish&_fields=id", headers=hdrs, timeout=15)
        if r_c.status_code == 200:
            for p in r_c.json():
                if p["id"] not in seen:
                    seen.add(p["id"])
                    target_ids.append(p["id"])

    fix_posts(target_ids)
