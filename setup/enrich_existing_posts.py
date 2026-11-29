# -*- coding: utf-8 -*-
"""
기존 전체 발행 글에 고화질 관련 이미지 및 유튜브 해설 영상 일괄 추가 스크립트
구글 애드센스 승인 최적화 (풍부한 멀티미디어 + 정통 언론사 체계 완성)
"""
import os
import sys
import time
import requests
import base64
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from publisher.youtube_manager import search_youtube_video, make_youtube_block
from publisher.image_manager import enrich_post_with_images

api = os.getenv("WP_API_URL")
user = os.getenv("WP_USERNAME")
pw = os.getenv("WP_PASSWORD")
tok = base64.b64encode(f"{user}:{pw}".encode()).decode()
hdrs = {"Authorization": f"Basic {tok}", "Content-Type": "application/json"}

def update_all_posts_multimedia(batch_size=100, max_posts=None):
    print("=" * 65)
    print("  🚀 머니노트365 전체 발행 글 멀티미디어(유튜브+이미지) 일괄 보강")
    print("=" * 65)

    page = 1
    total_processed = 0
    updated_count = 0

    while True:
        r = requests.get(f"{api}/posts?per_page={batch_size}&page={page}&status=publish", headers=hdrs, timeout=20)
        if r.status_code != 200:
            break
        posts = r.json()
        if not posts:
            break

        print(f"\n[페이지 {page}] 총 {len(posts)}개 포스트 처리 시작...")

        for p in posts:
            pid = p.get("id")
            title = p.get("title", {}).get("rendered", "")
            content = p.get("content", {}).get("raw", "") or p.get("content", {}).get("rendered", "")
            categories = p.get("categories", [])
            cat_slug = "default"

            total_processed += 1
            has_video = ("wp-block-embed-youtube" in content or "youtube.com" in content or "youtu.be" in content)
            img_count = content.count("<img ")

            needs_update = False
            new_content = content

            # 1. 유튜브 관련 영상이 없으면 검색 후 삽입
            if not has_video:
                vid_info = search_youtube_video(title)
                if vid_info:
                    yt_block = make_youtube_block(vid_info)
                    if yt_block:
                        if "<hr>" in new_content:
                            idx = new_content.rfind("<hr>")
                            new_content = new_content[:idx] + yt_block + "\n" + new_content[idx:]
                        else:
                            new_content = new_content + "\n" + yt_block
                        needs_update = True
                        print(f"  🎬 [{pid}] 유튜브 영상 추가 완료: {vid_info['search_term']}")

            if needs_update:
                up_res = requests.post(f"{api}/posts/{pid}", headers=hdrs, json={"content": new_content}, timeout=20)
                if up_res.status_code == 200:
                    updated_count += 1
                    print(f"    ✅ [성공] 포스트 {pid} 업데이트 완료 ({title[:35]}...)")
                else:
                    print(f"    ❌ [실패] 포스트 {pid} 업데이트 오류: {up_res.status_code}")
                time.sleep(1)

            if max_posts and total_processed >= max_posts:
                break

        if max_posts and total_processed >= max_posts:
            break

        page += 1

    print("\n" + "=" * 65)
    print(f"  ✨ 완료! 총 {total_processed}개 글 점검 중 {updated_count}개 글에 유튜브 영상 및 멀티미디어 보강 완료")
    print("=" * 65)

if __name__ == "__main__":
    update_all_posts_multimedia()
