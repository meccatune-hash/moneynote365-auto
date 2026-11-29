# -*- coding: utf-8 -*-
"""
모빌리티 & 자동차 산업 전문 기사 자동 발행 메인 실행 파일 (main_mobility.py)
- 매일 1회 이상 최신 완성차·전기차·타이어 산업 뉴스 수집 및 심층 기획 기사 발행
- 화요일/금요일(주 2회) '타이어옥션(TireAuction)'의 혁신적 역경매 O2O 플랫폼 심층 조명 기사 자연스럽게 결합
- 고화질 현장 사진 3장 + 관련 유튜브 해설 영상 자동 매칭
- python main_mobility.py [--force-tire-auction]
"""
import sys
import os
import argparse
import requests
import base64
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
try:
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
except Exception:
    pass

from dotenv import load_dotenv
load_dotenv()

from data.collectors.mobility_collector import collect_mobility_news
from report.mobility_generator import generate_mobility_post
from publisher.wp_publisher import (
    publish_post,
    get_or_create_category,
    get_or_create_tag,
    sanitize_for_waf
)
from publisher.image_manager import enrich_post_with_images
from publisher.youtube_manager import search_youtube_video, make_youtube_block

KST = timezone(timedelta(hours=9))


def run_mobility_pipeline(force_tire_auction: bool = False):
    start = datetime.now(KST)
    print("=" * 65)
    print("  🚗 머니노트365 미래모빌리티 & 자동차 산업 전문 기사 파이프라인")
    print(f"  시작: {start.strftime('%Y-%m-%d %H:%M:%S KST')}")
    print("=" * 65)

    # 1. 카테고리 확인/생성
    cat_id = get_or_create_category(
        "모빌리티",
        "mobility",
        "전기차·자율주행·SDV 및 글로벌 미래 자동차 산업 심층 분석"
    )
    if not cat_id:
        cat_id = 496

    # 2. 뉴스 수집
    print("\n[Step 1] 모빌리티 및 자동차 산업 최신 뉴스 수집...")
    news_items = collect_mobility_news()
    if not news_items:
        print("  [ERROR] 모빌리티 뉴스를 수집하지 못했습니다.")
        return None, None

    # 3. AI 심층 기획 기사 생성
    print("\n[Step 2] 전문 기자식 심층 기사 생성 중...")
    post_data = generate_mobility_post(news_items, force_tire_auction=force_tire_auction)

    # 4. 고화질 관련 사진 2~3장 업로드 및 본문 배치
    print("\n[Step 3] 관련 고화질 이미지 연동...")
    featured_media_id, content_with_images = enrich_post_with_images(
        content=post_data["content"],
        category_type="mobility",
        title=post_data["title"],
        news_items=news_items,
        max_images=3
    )

    # 5. 관련 유튜브 해설 동영상 자동 검색 및 임베드
    print("\n[Step 4] 관련 유튜브 해설 영상 검색 및 연동...")
    yt_query = "타이어 교체 가격 비교" if post_data.get("is_tire_auction") else "전기차 자동차 산업 전망"
    try:
        vid_info = search_youtube_video(yt_query)
        if vid_info:
            yt_block = make_youtube_block(vid_info)
            if yt_block:
                if "<hr>" in content_with_images:
                    idx = content_with_images.rfind("<hr>")
                    content_with_images = content_with_images[:idx] + yt_block + "\n" + content_with_images[idx:]
                else:
                    content_with_images = content_with_images + "\n" + yt_block
                print(f"  🎬 유튜브 영상 연동 완료: {vid_info['search_term']}")
    except Exception as e:
        print(f"  [WARN] 유튜브 연동 건너뜀: {e}")

    # 6. 태그 설정
    tag_slugs = ["모빌리티", "전기차", "자동차산업", "타이어", "머니노트365"]
    if post_data.get("is_tire_auction"):
        tag_slugs.extend(["타이어옥션", "역경매플랫폼", "자동차정비", "애프터마켓"])
    
    tag_ids = []
    for tag_name in tag_slugs:
        tid = get_or_create_tag(tag_name, tag_name.lower().replace(" ", "-"))
        if tid:
            tag_ids.append(tid)

    # 7. 워드프레스 발행
    print("\n[Step 5] 워드프레스 최종 발행...")
    clean_content = sanitize_for_waf(content_with_images)
    post_id, post_url = publish_post(
        title=post_data["title"],
        content=clean_content,
        category_ids=[cat_id],
        tag_ids=tag_ids,
        featured_media_id=featured_media_id,
        excerpt=post_data["excerpt"],
        status="publish",
        seo_meta={
            "yoast_title": post_data["title"],
            "yoast_desc": post_data["excerpt"],
            "focus_kw": "타이어옥션" if post_data.get("is_tire_auction") else "모빌리티"
        }
    )

    elapsed = (datetime.now(KST) - start).total_seconds()
    if post_url:
        print("\n" + "=" * 65)
        print(f"  🎉 모빌리티 기사 발행 완료! ({elapsed:.1f}초)")
        print(f"  제목: {post_data['title']}")
        print(f"  링크: {post_url}")
        print("=" * 65)
        return post_id, post_url
    else:
        print("\n  ❌ 모빌리티 기사 발행 실패")
        return None, None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="모빌리티 전문 기사 발행")
    parser.add_argument("--force-tire-auction", action="store_true", help="타이어옥션 집중 조명 기사 강제 발행")
    args = parser.parse_args()

    run_mobility_pipeline(force_tire_auction=args.force_tire_auction)
