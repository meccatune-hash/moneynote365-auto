# -*- coding: utf-8 -*-
"""
모빌리티 & 자동차 산업 최신 뉴스 RSS 수집기 (data/collectors/mobility_collector.py)
- 전기차, 자율주행, 하이브리드, 배터리, 타이어 및 애프터마켓, 글로벌 완성차 동향
- 구글 뉴스 모빌리티·자동차, 한국경제·연합뉴스 등 전문 섹션 수집
"""
import re
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
import requests

KST = timezone(timedelta(hours=9))

MOBILITY_FEEDS = {
    "구글 모빌리티 산업": "https://news.google.com/rss/search?q=%EC%9E%90%EB%8F%99%EC%B0%A8+%EC%A0%84%EA%B8%B0%EC%B0%A8+%EC%9E%90%EC%9C%A8%EC%A3%BC%ED%96%89+%EB%AA%A8%EB%B9%8C%EB%A6%AC%ED%8B%B0&hl=ko&gl=KR&ceid=KR:ko",
    "구글 완성차 업계 동향": "https://news.google.com/rss/search?q=%ED%98%84%EB%8C%80%EC%B0%A8+%EA%B8%B0%EC%95%84+%ED%85%8C%EC%8A%AC%EB%9D%BC+%EB%B0%B0%ED%84%B0%EB%A6%AC&hl=ko&gl=KR&ceid=KR:ko",
    "구글 타이어 및 애프터마켓": "https://news.google.com/rss/search?q=%ED%83%80%EC%9D%B4%EC%96%B4+%EC%9E%90%EB%8F%99%EC%B0%A8%EC%A0%95%EB%B9%84+%EC%9E%90%EB%8F%99%EC%B0%A8%EC%9C%A0%EC%A7%80%EB%B3%B4%EC%88%98&hl=ko&gl=KR&ceid=KR:ko",
    "구글 미래차 기술": "https://news.google.com/rss/search?q=SDV+%EC%BB%A4%EB%84%A5%ED%8B%B0%EB%93%9C%EC%B9%B4+%EC%9E%90%EB%8F%99%EC%B0%A8%EC%8B%9C%EC%9E%A5&hl=ko&gl=KR&ceid=KR:ko",
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
    )
}


def _clean_text(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'&quot;', '"', text)
    text = re.sub(r'&amp;', '&', text)
    text = re.sub(r'&lt;', '<', text)
    text = re.sub(r'&gt;', '>', text)
    text = re.sub(r'&#39;', "'", text)
    return text.strip()


def _parse_pub_date(pub_str: str):
    if not pub_str:
        return None
    try:
        return parsedate_to_datetime(pub_str)
    except Exception:
        return None


def _fetch_rss(url: str, timeout: int = 10) -> list:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        if resp.status_code != 200:
            return []
        root = ET.fromstring(resp.content)
        items = []
        for it in root.findall(".//item"):
            t = it.find("title")
            l = it.find("link")
            d = it.find("description")
            p = it.find("pubDate")
            s = it.find("source")

            title = _clean_text(t.text if t is not None else "")
            link = l.text.strip() if l is not None and l.text else ""
            desc = _clean_text(d.text if d is not None else "")
            pub = _parse_pub_date(p.text if p is not None and p.text else "")
            source = s.text.strip() if s is not None and s.text else "모빌리티 전문지"

            if title and len(title) > 5:
                items.append({
                    "title": title,
                    "link": link,
                    "desc": desc,
                    "pub_date": pub,
                    "source": source,
                })
        return items
    except Exception as e:
        print(f"  [WARN] RSS 수집 오류 ({url[:45]}): {e}")
        return []


def collect_mobility_news() -> list:
    """모빌리티 및 미래 자동차 산업 최신 뉴스 종합 수집"""
    print("🚗 모빌리티 및 자동차 산업 최신 뉴스 수집 중...")
    all_news = []
    seen_titles = set()

    for name, url in MOBILITY_FEEDS.items():
        items = _fetch_rss(url)
        count = 0
        for it in items:
            clean = re.sub(r'\s+', '', it["title"][:25])
            if clean not in seen_titles:
                seen_titles.add(clean)
                it["feed_name"] = name
                all_news.append(it)
                count += 1
        print(f"  ✅ {name}: {count}개 수집")

    # 최신순 정렬
    now = datetime.now(KST)
    all_news.sort(
        key=lambda x: x["pub_date"] if x["pub_date"] else now - timedelta(days=365),
        reverse=True
    )
    print(f"  📊 총 {len(all_news)}개 고유 모빌리티 뉴스 수집 완료")
    return all_news


if __name__ == "__main__":
    news = collect_mobility_news()
    for n in news[:5]:
        print(f"  - [{n['source']}] {n['title']}")
