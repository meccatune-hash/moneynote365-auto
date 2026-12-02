# -*- coding: utf-8 -*-
import os, requests, base64
from dotenv import load_dotenv
load_dotenv()

api = os.getenv("WP_API_URL")
user = os.getenv("WP_USERNAME")
pw = os.getenv("WP_PASSWORD")
tok = base64.b64encode(f"{user}:{pw}".encode()).decode()
hdrs = {"Authorization": f"Basic {tok}"}

cats = [
    (26, "암호화폐"),
    (22, "일일 투자 보고서"),
    (32, "투자 공부방"),
    (23, "국내 주식"),
    (24, "미국 주식"),
    (25, "글로벌 주식"),
    (31, "투자 전략"),
    (30, "경제 지표"),
    (27, "채권 & 금리"),
    (28, "공매도 현황"),
    (29, "선물 & 옵션"),
    (496, "모빌리티"),
    (196, "트렌드 이슈"),
]
print("=== 카테고리별 최신 발행일 현황 ===")
for cid, name in cats:
    r = requests.get(f"{api}/posts?categories={cid}&per_page=1&status=publish", headers=hdrs, timeout=10).json()
    if r:
        print(f"  {name:16s} | 최신일: {r[0]['date']} | ID: {r[0]['id']:4d} | {r[0]['title']['rendered'][:38]}")
    else:
        print(f"  {name:16s} | 글 없음")
