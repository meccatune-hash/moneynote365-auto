# -*- coding: utf-8 -*-
"""
머니노트365 미국 주요 언론사 스타일 에디토리얼 푸터 적용
"""
import os, requests, base64
from dotenv import load_dotenv
load_dotenv()

api = os.getenv("WP_API_URL")
user = os.getenv("WP_USERNAME")
pw = os.getenv("WP_PASSWORD")
tok = base64.b64encode(f"{user}:{pw}".encode()).decode()
hdrs = {"Authorization": f"Basic {tok}", "Content-Type": "application/json"}

FOOTER_HTML = """<!-- wp:html -->
<footer style="background:#0a0f1a; color:#cbd5e1; border-top:4px solid #111827; padding:48px 20px 32px; margin-top:40px;">
  <div style="max-width:1280px; margin:0 auto;">
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:32px; padding-bottom:36px; border-bottom:1px solid #1e293b;">
      <div>
        <div style="font-family:Georgia, 'Times New Roman', serif; font-size:1.5rem; font-weight:900; color:#ffffff; letter-spacing:-0.01em; margin-bottom:10px;">THE MONEYNOTE 365</div>
        <p style="font-size:0.84rem; line-height:1.65; color:#94a3b8; margin:0;">대한민국과 글로벌 금융·모빌리티·산업 전반의 핵심 이슈를 신속하고 깊이 있게 분석하는 디지털 종합 경제 미디어입니다.</p>
      </div>
      <div>
        <div style="font-size:0.75rem; font-weight:800; letter-spacing:0.1em; color:#f59e0b; text-transform:uppercase; margin-bottom:12px;">SECTIONS · 뉴스 섹션</div>
        <ul style="list-style:none; padding:0; margin:0; font-size:0.86rem; line-height:2;">
          <li><a href="https://kingbrightsucces.com/category/trend-issues/" style="color:#e2e8f0; text-decoration:none;">실시간 트렌드 이슈</a></li>
          <li><a href="https://kingbrightsucces.com/category/mobility/" style="color:#e2e8f0; text-decoration:none;">모빌리티 &amp; 미래차</a></li>
          <li><a href="https://kingbrightsucces.com/category/politics/" style="color:#e2e8f0; text-decoration:none;">정치 이슈</a></li>
          <li><a href="https://kingbrightsucces.com/category/entertainment/" style="color:#e2e8f0; text-decoration:none;">연예·엔터테인먼트</a></li>
          <li><a href="https://kingbrightsucces.com/category/sports/" style="color:#e2e8f0; text-decoration:none;">스포츠 뉴스</a></li>
        </ul>
      </div>
      <div>
        <div style="font-size:0.75rem; font-weight:800; letter-spacing:0.1em; color:#f59e0b; text-transform:uppercase; margin-bottom:12px;">MARKETS · 금융 마켓</div>
        <ul style="list-style:none; padding:0; margin:0; font-size:0.86rem; line-height:2;">
          <li><a href="https://kingbrightsucces.com/category/daily-report/" style="color:#e2e8f0; text-decoration:none;">일일 투자 보고서</a></li>
          <li><a href="https://kingbrightsucces.com/category/us-stock/" style="color:#e2e8f0; text-decoration:none;">미국 주식 &amp; 월스트리트</a></li>
          <li><a href="https://kingbrightsucces.com/category/kr-stock/" style="color:#e2e8f0; text-decoration:none;">국내 주식 (KOSPI/KOSDAQ)</a></li>
          <li><a href="https://kingbrightsucces.com/category/crypto/" style="color:#e2e8f0; text-decoration:none;">암호화폐 &amp; 블록체인</a></li>
          <li><a href="https://kingbrightsucces.com/category/invest-study/" style="color:#e2e8f0; text-decoration:none;">투자 공부방 아카데미</a></li>
        </ul>
      </div>
      <div>
        <div style="font-size:0.75rem; font-weight:800; letter-spacing:0.1em; color:#f59e0b; text-transform:uppercase; margin-bottom:12px;">COMPANY &amp; POLICY</div>
        <ul style="list-style:none; padding:0; margin:0; font-size:0.86rem; line-height:2;">
          <li><a href="https://kingbrightsucces.com/about/" style="color:#e2e8f0; text-decoration:none;">머니노트365 매체 소개</a></li>
          <li><a href="https://kingbrightsucces.com/privacy-policy-2/" style="color:#e2e8f0; text-decoration:none;">개인정보처리방침</a></li>
          <li><a href="https://kingbrightsucces.com/disclaimer/" style="color:#e2e8f0; text-decoration:none;">투자 유의사항 및 면책조항</a></li>
          <li><a href="https://kingbrightsucces.com/ai-disclosure/" style="color:#e2e8f0; text-decoration:none;">AI 콘텐츠 편집 원칙</a></li>
          <li><a href="https://kingbrightsucces.com/contact/" style="color:#e2e8f0; text-decoration:none;">기사 제보 및 문의하기</a></li>
        </ul>
      </div>
    </div>
    <div style="padding-top:20px; display:flex; justify-content:space-between; flex-wrap:wrap; gap:10px; font-size:0.78rem; color:#64748b;">
      <div>&copy; 2026 THE MONEYNOTE 365. All Rights Reserved.</div>
      <div>SEOUL &middot; NEW YORK &middot; GLOBAL FINANCIAL &amp; MOBILITY PRESS</div>
    </div>
  </div>
</footer>
<!-- /wp:html -->"""

r = requests.post(
    f"{api}/template-parts/twentytwentyfive//footer",
    headers=hdrs,
    json={"content": FOOTER_HTML},
    timeout=20
)
print("Footer update status:", r.status_code)
if r.status_code != 200:
    print(r.text[:400])
else:
    print("Footer successfully updated!")
