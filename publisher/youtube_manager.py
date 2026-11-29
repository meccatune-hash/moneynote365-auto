# -*- coding: utf-8 -*-
import urllib.request
import urllib.parse
import re

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
    'Accept-Language': 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7'
}

def search_youtube_video(query: str) -> dict:
    """
    유튜브 검색 결과에서 가장 관련성 높은 영상 ID 및 제목 추출
    반환: {'video_id': '...', 'title': '...', 'url': '...'} or None
    """
    clean_q = re.sub(r'\[.*?\]', '', query)
    clean_q = re.sub(r'[\(\)\·\…\—\|]', ' ', clean_q).strip()
    words = clean_q.split()[:4]
    search_term = " ".join(words)
    if not search_term:
        search_term = "경제 뉴스 이슈"

    encoded = urllib.parse.quote(search_term)
    url = f"https://www.youtube.com/results?search_query={encoded}"
    req = urllib.request.Request(url, headers=HEADERS)

    try:
        resp = urllib.request.urlopen(req, timeout=10)
        html = resp.read().decode('utf-8', errors='ignore')
        
        # videoId 추출
        vids = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
        if not vids:
            return None
        
        # 쇼츠(shorts) 제외하고 첫 번째 일반 영상 선택
        chosen_id = None
        for vid in vids:
            if f"/shorts/{vid}" not in html:
                chosen_id = vid
                break
        if not chosen_id:
            chosen_id = vids[0]

        return {
            "video_id": chosen_id,
            "url": f"https://www.youtube.com/watch?v={chosen_id}",
            "search_term": search_term
        }
    except Exception as e:
        return None

def make_youtube_block(video_info: dict) -> str:
    """WAF 및 워드프레스 코어와 100% 호환되는 반응형 유튜브 임베드 블록 HTML 생성"""
    if not video_info or not video_info.get("video_id"):
        return ""
    
    vid = video_info["video_id"]
    term = video_info.get("search_term", "관련 영상")
    
    return f'''
<!-- wp:embed {{"url":"https://www.youtube.com/watch?v={vid}","type":"video","providerNameSlug":"youtube","responsive":true,"className":"wp-embed-aspect-16-9 wp-has-aspect-ratio"}} -->
<figure class="wp-block-embed is-type-video is-provider-youtube wp-block-embed-youtube wp-embed-aspect-16-9 wp-has-aspect-ratio">
<div class="wp-block-embed__wrapper">
<iframe title="{term} 관련 영상" width="640" height="360" src="https://www.youtube.com/embed/{vid}?feature=oembed" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
</div>
<figcaption>▲ 본문 관련 주요 해설 및 참고 영상 ({term})</figcaption>
</figure>
<!-- /wp:embed -->
'''

if __name__ == "__main__":
    res = search_youtube_video("코스피 전망 주식 시장")
    print("Found:", res)
    if res:
        print("Block:\n", make_youtube_block(res))
