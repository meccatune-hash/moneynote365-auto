# -*- coding: utf-8 -*-
"""
WordPress REST API 연결 및 발행 모듈
WAF 정제 기능 내장 (NinjaFirewall 자동 우회)
"""
import os, re, sys, base64, requests
from dotenv import load_dotenv

load_dotenv()
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

WP_URL     = os.getenv("WP_URL")
WP_USERNAME = os.getenv("WP_USERNAME")
WP_PASSWORD = os.getenv("WP_PASSWORD")
WP_API_URL  = os.getenv("WP_API_URL")


def sanitize_for_waf(html):
    """NinjaFirewall WAF 트리거 패턴 자동 제거"""
    html = re.sub(r'\s+on\w+\s*=\s*["\'][^"\']*["\']', '', html)
    html = re.sub(r'javascript\s*:', 'nojs:', html, flags=re.IGNORECASE)
    html = re.sub(r'eval\s*\(', 'evaluate(', html, flags=re.IGNORECASE)
    html = re.sub(r'linear-gradient\([^)]{100,}\)', '#1a3a5c', html)
    html = re.sub(r'data:[^;]+;base64,[A-Za-z0-9+/=]+', '', html)
    return html


def get_auth_header():
    token = base64.b64encode(f"{WP_USERNAME}:{WP_PASSWORD}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


def test_connection():
    """WordPress API 연결 테스트"""
    try:
        resp = requests.get(f"{WP_API_URL}/posts", headers=get_auth_header(), timeout=10)
        if resp.status_code == 200:
            print(f"[OK] WordPress 연결 성공! ({WP_URL})")
            return True
        else:
            print(f"[FAIL] 연결 실패: {resp.status_code} - {resp.text[:200]}")
            return False
    except Exception as e:
        print(f"[ERROR] 연결 오류: {e}")
        return False


def get_or_create_category(name, slug, description="", parent=0):
    """카테고리 생성 또는 기존 ID 반환"""
    headers = get_auth_header()
    headers["Content-Type"] = "application/json"

    # 기존 카테고리 확인
    resp = requests.get(f"{WP_API_URL}/categories?per_page=100", headers=headers, timeout=10)
    if resp.status_code == 200:
        for cat in resp.json():
            if cat["slug"] == slug:
                print(f"  📂 카테고리 이미 존재: {name} (ID: {cat['id']})")
                return cat["id"]

    # 새 카테고리 생성
    data = {"name": name, "slug": slug, "description": description, "parent": parent}
    resp = requests.post(f"{WP_API_URL}/categories", json=data, headers=headers, timeout=10)
    if resp.status_code == 201:
        cat_id = resp.json()["id"]
        print(f"  ✅ 카테고리 생성: {name} (ID: {cat_id})")
        return cat_id
    else:
        print(f"  ❌ 카테고리 생성 실패: {name} - {resp.text[:100]}")
        return None


def get_or_create_tag(name, slug):
    """태그 생성 또는 기존 ID 반환"""
    headers = get_auth_header()
    headers["Content-Type"] = "application/json"

    resp = requests.get(f"{WP_API_URL}/tags?per_page=100", headers=headers, timeout=10)
    if resp.status_code == 200:
        for tag in resp.json():
            if tag["slug"] == slug:
                return tag["id"]

    data = {"name": name, "slug": slug}
    resp = requests.post(f"{WP_API_URL}/tags", json=data, headers=headers, timeout=10)
    if resp.status_code == 201:
        return resp.json()["id"]
    return None


def create_page(title, content, slug, status="publish"):
    """WordPress 페이지 생성"""
    headers = get_auth_header()
    headers["Content-Type"] = "application/json"

    # 중복 확인
    resp = requests.get(f"{WP_API_URL}/pages?slug={slug}", headers=headers, timeout=10)
    if resp.status_code == 200 and resp.json():
        print(f"  📄 페이지 이미 존재: {title}")
        return resp.json()[0]["id"]

    data = {"title": title, "content": content, "slug": slug, "status": status}
    resp = requests.post(f"{WP_API_URL}/pages", json=data, headers=headers, timeout=10)
    if resp.status_code == 201:
        print(f"  ✅ 페이지 생성: {title}")
        return resp.json()["id"]
    else:
        print(f"  ❌ 페이지 생성 실패: {title} - {resp.text[:100]}")
        return None


def upload_image(image_path, title=""):
    """미디어 라이브러리에 이미지 업로드"""
    headers = get_auth_header()
    raw_name = os.path.basename(image_path)
    # HTTP 헤더 Latin-1 호환을 위해 파일명을 순수 ASCII로 변환
    ascii_name = re.sub(r'[^a-zA-Z0-9_\.-]', '_', raw_name)
    if not ascii_name.endswith(('.jpg', '.jpeg', '.png', '.webp')):
        ascii_name += '.jpg'
    with open(image_path, "rb") as f:
        headers["Content-Disposition"] = f'attachment; filename="{ascii_name}"'
        headers["Content-Type"] = "image/jpeg"
        params = {}
        if title:
            params["title"] = title
            params["alt_text"] = title
        resp = requests.post(f"{WP_API_URL}/media", headers=headers, data=f, params=params, timeout=30)
    if resp.status_code == 201:
        return resp.json()["id"], resp.json()["source_url"]
    return None, None


def publish_post(title, content, category_ids=None, tag_ids=None,
                 featured_media_id=None, excerpt="", status="publish",
                 seo_meta=None, cat_slug="default"):
    """포스트 발행 (AdSense 품질 게이트 + 중복 제목 검사 + WAF 정제 + Yoast SEO)"""
    from publisher.quality_gate import validate_before_publish

    ok, reason, content, final_status = validate_before_publish(
        title=title,
        content=content,
        cat_slug=cat_slug,
        requested_status=status,
        min_chars=1500,
    )
    if not ok:
        print(f"  ❌ [품질 게이트 차단] {reason} | 제목: {title}")
        return None, None
    if final_status != status:
        print(f"  🛡️ [ADSENSE_SAFE_MODE] 자동 즉시 발행 대신 '{final_status}'(편집자 검수 대기)로 저장합니다.")

    headers = get_auth_header()
    headers["Content-Type"] = "application/json"

    # 최근 30건 동일 제목 중복 발행 방지
    try:
        r_dup = requests.get(f"{WP_API_URL}/posts?per_page=30&status=any&_fields=title", headers=headers, timeout=10)
        if r_dup.status_code == 200:
            norm_title = re.sub(r'\s+', ' ', title).strip().lower()
            for item in r_dup.json():
                existing = re.sub(r'\s+', ' ', item.get("title", {}).get("rendered", "")).strip().lower()
                if existing == norm_title:
                    print(f"  ❌ [중복 차단] 동일한 제목의 포스트가 이미 존재합니다: {title}")
                    return None, None
    except Exception:
        pass

    # WAF 정제 자동 적용
    content = sanitize_for_waf(content)
    print(f"  [WAF] 콘텐츠 정제 완료 ({len(content):,}자)")

    # Step 1: 빈 임시 포스트 생성
    draft_data = {
        "title":      title,
        "content":    "<p>로딩 중...</p>",
        "status":     "draft",
        "categories": category_ids or [],
        "tags":       tag_ids or [],
    }
    r1 = requests.post(f"{WP_API_URL}/posts", json=draft_data,
                       headers=headers, timeout=30)
    if r1.status_code != 201:
        print(f"  [FAIL] 포스트 생성 실패: {r1.status_code} - {r1.text[:200]}")
        return None, None

    post_id = r1.json()["id"]
    print(f"  [OK] 임시 포스트 생성 (ID: {post_id})")

    # Step 2: 전체 내용 + SEO 메타 업데이트
    update_data = {
        "content": content,
        "excerpt": excerpt,
        "status":  final_status,
        "meta": {
            # Yoast SEO 메타 (교육·리서치 아티클 표준 스키마)
            "_yoast_wpseo_metadesc":            excerpt[:155],
            "_yoast_wpseo_schema_article_type": "Article",
            # Open Graph
            "_og_type": "article",
        }
    }
    if featured_media_id:
        update_data["featured_media"] = featured_media_id
    if seo_meta:
        update_data["meta"].update(seo_meta.get("yoast_meta", {}))
        update_data["meta"].update(seo_meta.get("og_meta", {}))

    r2 = requests.post(f"{WP_API_URL}/posts/{post_id}",
                       json=update_data, headers=headers, timeout=60)
    if r2.status_code == 200:
        post = r2.json()
        print(f"  [OK] 포스트 발행 성공: {title}")
        print(f"       URL: {post['link']}")
        return post["id"], post["link"]
    else:
        print(f"  [WARN] 내용 업데이트 실패 ({r2.status_code})")
        print(f"         {r2.text[:150]}")
        return post_id, r1.json().get("link", "")


def inject_custom_css(css_code):
    """WordPress 커스텀 CSS 주입 (Customizer API)"""
    headers = get_auth_header()
    headers["Content-Type"] = "application/json"
    # WordPress customizer settings
    data = {"status": "publish", "title": "머니노트365 커스텀 스타일", "content": css_code}
    resp = requests.post(f"{WP_API_URL}/posts", json=data, headers=headers, timeout=10)
    return resp.status_code == 201
