# -*- coding: utf-8 -*-
"""
머니노트365 미국 주요 언론사(NYT / WSJ / Bloomberg) 스타일 헤더 & CSS 적용
"""
import os, requests, base64
from dotenv import load_dotenv
load_dotenv()

api = os.getenv("WP_API_URL")
user = os.getenv("WP_USERNAME")
pw = os.getenv("WP_PASSWORD")
tok = base64.b64encode(f"{user}:{pw}".encode()).decode()
hdrs = {"Authorization": f"Basic {tok}", "Content-Type": "application/json"}

HEADER_HTML = """<!-- wp:html -->
<style>
/* ── Global Editorial Reset & Typography ── */
:root {
  --mn-ink: #111827;
  --mn-muted: #52525b;
  --mn-border: #d4d4d8;
  --mn-border-dark: #111827;
  --mn-bg-paper: #ffffff;
  --mn-bg-tint: #f8fafc;
  --mn-accent: #b91c1c;
  --mn-navy: #0f172a;
  --mn-gold: #d97706;
  --mn-serif: 'Playfair Display', 'Noto Serif KR', Georgia, serif;
  --mn-sans: 'Noto Sans KR', -apple-system, BlinkMacSystemFont, sans-serif;
}

body {
  font-family: var(--mn-sans);
  color: var(--mn-ink);
  background-color: var(--mn-bg-paper);
}

/* ── Masthead ── */
.mn-topbar {
  background: #0f172a;
  color: #cbd5e1;
  font-size: 0.75rem;
  letter-spacing: 0.04em;
  padding: 6px 20px;
  border-bottom: 1px solid #1e293b;
}
.mn-topbar-inner {
  max-width: 1280px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}
.mn-topbar a {
  color: #e2e8f0;
  text-decoration: none;
  margin-left: 14px;
  font-weight: 500;
}
.mn-topbar a:hover {
  color: #ffffff;
  text-decoration: underline;
}

.mn-masthead {
  max-width: 1280px;
  margin: 0 auto;
  padding: 22px 20px 16px;
  text-align: center;
  border-bottom: 1px solid var(--mn-border);
}
.mn-masthead-edition {
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--mn-muted);
  margin-bottom: 6px;
}
.mn-masthead-title {
  font-family: var(--mn-serif);
  font-size: clamp(2.1rem, 4.5vw, 3.4rem);
  font-weight: 900;
  letter-spacing: -0.02em;
  line-height: 1.05;
  margin: 0;
  color: #09090b;
}
.mn-masthead-title a {
  color: inherit;
  text-decoration: none;
}
.mn-masthead-sub {
  font-size: 0.85rem;
  color: var(--mn-muted);
  margin-top: 6px;
  font-weight: 500;
  letter-spacing: 0.02em;
}

/* ── Newspaper Section Nav ── */
.mn-secnav-wrap {
  border-bottom: 3px double #111827;
  background: #ffffff;
  position: sticky;
  top: 0;
  z-index: 90;
}
.mn-secnav {
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 2px;
}
.mn-secnav a {
  display: inline-block;
  padding: 11px 13px;
  font-size: 0.86rem;
  font-weight: 700;
  color: #18181b;
  text-decoration: none;
  letter-spacing: -0.01em;
  border-bottom: 2px solid transparent;
  transition: all 0.15s ease;
}
.mn-secnav a:hover {
  color: var(--mn-accent);
  border-bottom-color: var(--mn-accent);
}
.mn-secnav a.mn-nav-live {
  color: var(--mn-accent);
}

/* ── Front Page Editorial Layout ── */
.mn-front-container {
  max-width: 1280px !important;
  margin: 0 auto !important;
  padding: 0 20px !important;
}

/* Breaking Wire Bar */
.mn-wire-bar {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 10px 0;
  border-bottom: 1px solid var(--mn-border);
  margin-bottom: 22px;
}
.mn-wire-badge {
  background: var(--mn-accent);
  color: #ffffff;
  font-size: 0.72rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  padding: 4px 10px;
  text-transform: uppercase;
  flex-shrink: 0;
}
.mn-wire-bar .wp-block-post-title {
  font-size: 0.95rem !important;
  font-weight: 700 !important;
  margin: 0 !important;
  line-height: 1.3 !important;
}
.mn-wire-bar .wp-block-post-title a {
  color: #111827;
  text-decoration: none;
}
.mn-wire-bar .wp-block-post-title a:hover {
  text-decoration: underline;
  color: var(--mn-accent);
}

/* Section Headers (WSJ / NYT style) */
.mn-sec-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  border-top: 2px solid #111827;
  border-bottom: 1px solid var(--mn-border);
  padding: 8px 0;
  margin-top: 36px;
  margin-bottom: 20px;
}
.mn-sec-head h2 {
  font-family: var(--mn-serif);
  font-size: 1.2rem;
  font-weight: 900;
  letter-spacing: 0.02em;
  margin: 0;
  color: #09090b;
}
.mn-sec-head a {
  font-size: 0.8rem;
  font-weight: 700;
  color: #3f3f46;
  text-decoration: none;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.mn-sec-head a:hover {
  color: var(--mn-accent);
  text-decoration: underline;
}

/* Hero 3-column divider rules */
.mn-hero-cols {
  gap: 0 !important;
  border-bottom: 1px solid var(--mn-border);
  padding-bottom: 28px;
}
@media (min-width: 782px) {
  .mn-hero-col-left {
    padding-right: 22px;
    border-right: 1px solid var(--mn-border);
  }
  .mn-hero-col-center {
    padding-left: 24px;
    padding-right: 24px;
    border-right: 1px solid var(--mn-border);
  }
  .mn-hero-col-right {
    padding-left: 22px;
  }
}

.mn-col-label {
  font-size: 0.74rem;
  font-weight: 800;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--mn-accent);
  border-top: 2px solid #111827;
  padding-top: 6px;
  margin-bottom: 12px;
}

/* Post Typography in Grids */
.mn-lead-story .wp-block-post-title {
  font-family: var(--mn-serif) !important;
  font-size: clamp(1.55rem, 2.5vw, 2.05rem) !important;
  font-weight: 900 !important;
  line-height: 1.25 !important;
  margin: 12px 0 10px !important;
}
.mn-lead-story .wp-block-post-title a,
.mn-editorial-item .wp-block-post-title a {
  color: #09090b;
  text-decoration: none;
}
.mn-lead-story .wp-block-post-title a:hover,
.mn-editorial-item .wp-block-post-title a:hover {
  color: var(--mn-accent);
  text-decoration: underline;
}
.mn-lead-story .wp-block-post-excerpt__excerpt {
  font-size: 0.96rem !important;
  line-height: 1.6 !important;
  color: #3f3f46 !important;
}

.mn-wire-item {
  padding-bottom: 12px;
  margin-bottom: 12px;
  border-bottom: 1px solid #e4e4e7;
}
.mn-wire-item:last-child {
  border-bottom: none;
  margin-bottom: 0;
}
.mn-wire-item .wp-block-post-title {
  font-family: var(--mn-serif) !important;
  font-size: 0.98rem !important;
  font-weight: 700 !important;
  line-height: 1.4 !important;
  margin: 4px 0 !important;
}
.mn-wire-item .wp-block-post-terms a {
  font-size: 0.72rem;
  font-weight: 800;
  color: var(--mn-accent);
  text-decoration: none;
  text-transform: uppercase;
}
.mn-wire-item .wp-block-post-date {
  font-size: 0.74rem;
  color: #71717a;
}

/* Image aspect uniformity */
.mn-front-container .wp-block-post-featured-image {
  margin-bottom: 10px;
  overflow: hidden;
  background: #f1f5f9;
}
.mn-front-container .wp-block-post-featured-image img {
  width: 100%;
  object-fit: cover;
  transition: transform 0.25s ease;
}
.mn-front-container .wp-block-post-featured-image:hover img {
  transform: scale(1.02);
}

/* Dark Markets Band (Bloomberg / CNBC style) */
.mn-dark-markets {
  background: #0f172a;
  color: #f8fafc;
  padding: 34px 24px 40px;
  margin-top: 36px;
}
.mn-dark-markets-inner {
  max-width: 1280px;
  margin: 0 auto;
}
.mn-dark-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  border-top: 2px solid #f59e0b;
  border-bottom: 1px solid #334155;
  padding: 8px 0;
  margin-bottom: 22px;
}
.mn-dark-head h2 {
  font-family: var(--mn-serif);
  font-size: 1.25rem;
  font-weight: 900;
  color: #ffffff;
  margin: 0;
}
.mn-dark-head a {
  font-size: 0.8rem;
  font-weight: 700;
  color: #fbbf24;
  text-decoration: none;
}
.mn-dark-card {
  background: #1e293b;
  border: 1px solid #334155;
  padding: 14px;
  height: 100%;
}
.mn-dark-card .wp-block-post-terms a {
  color: #fbbf24;
  font-size: 0.72rem;
  font-weight: 800;
  text-decoration: none;
}
.mn-dark-card .wp-block-post-title {
  font-family: var(--mn-serif) !important;
  font-size: 1rem !important;
  font-weight: 700 !important;
  line-height: 1.4 !important;
  margin: 6px 0 8px !important;
}
.mn-dark-card .wp-block-post-title a {
  color: #f8fafc !important;
  text-decoration: none;
}
.mn-dark-card .wp-block-post-title a:hover {
  color: #fbbf24 !important;
}
.mn-dark-card .wp-block-post-date {
  color: #94a3b8;
  font-size: 0.74rem;
}

/* 3-Column Desk Sections (Politics / Entertainment / Sports) */
.mn-desk-cols {
  gap: 28px !important;
  margin-top: 16px;
}
.mn-desk-title {
  font-family: var(--mn-serif);
  font-size: 1.08rem;
  font-weight: 900;
  border-top: 3px solid #111827;
  border-bottom: 1px solid var(--mn-border);
  padding: 7px 0;
  margin: 0 0 14px 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.mn-desk-title a {
  font-family: var(--mn-sans);
  font-size: 0.75rem;
  font-weight: 700;
  color: #52525b;
  text-decoration: none;
}
.mn-desk-lead .wp-block-post-title {
  font-family: var(--mn-serif) !important;
  font-size: 1.05rem !important;
  font-weight: 800 !important;
  line-height: 1.38 !important;
  margin: 8px 0 6px !important;
}
.mn-desk-lead .wp-block-post-title a {
  color: #09090b;
  text-decoration: none;
}
.mn-desk-lead .wp-block-post-title a:hover {
  color: var(--mn-accent);
  text-decoration: underline;
}
</style>

<header class="mn-header-wrap">
  <div class="mn-topbar">
    <div class="mn-topbar-inner">
      <div>SEOUL &middot; NEW YORK &middot; GLOBAL EDITION &nbsp;|&nbsp; DAILY DIGITAL NEWSPAPER</div>
      <div>
        <a href="https://kingbrightsucces.com/about/">매체 소개</a>
        <a href="https://kingbrightsucces.com/ai-disclosure/">편집·AI 원칙</a>
        <a href="https://kingbrightsucces.com/contact/">제보·문의</a>
      </div>
    </div>
  </div>
  <div class="mn-masthead">
    <div class="mn-masthead-edition">GLOBAL FINANCE &middot; MOBILITY &middot; REAL-TIME BREAKING NEWS</div>
    <h1 class="mn-masthead-title"><a href="https://kingbrightsucces.com/">THE MONEYNOTE 365</a></h1>
    <div class="mn-masthead-sub">대한민국과 월스트리트를 잇는 프리미엄 경제·모빌리티·종합 일간 미디어</div>
  </div>
  <nav class="mn-secnav-wrap" aria-label="주요 섹션">
    <div class="mn-secnav">
      <a href="https://kingbrightsucces.com/">1면 홈</a>
      <a href="https://kingbrightsucces.com/category/trend-issues/" class="mn-nav-live">🔥 실시간 트렌드</a>
      <a href="https://kingbrightsucces.com/category/mobility/">🚗 모빌리티</a>
      <a href="https://kingbrightsucces.com/category/us-stock/">미국 증시</a>
      <a href="https://kingbrightsucces.com/category/kr-stock/">국내 증시</a>
      <a href="https://kingbrightsucces.com/category/crypto/">암호화폐</a>
      <a href="https://kingbrightsucces.com/category/daily-report/">투자 보고서</a>
      <a href="https://kingbrightsucces.com/category/politics/">정치</a>
      <a href="https://kingbrightsucces.com/category/entertainment/">연예</a>
      <a href="https://kingbrightsucces.com/category/sports/">스포츠</a>
      <a href="https://kingbrightsucces.com/category/invest-study/">투자 공부방</a>
    </div>
  </nav>
</header>
<!-- /wp:html -->"""

r = requests.post(
    f"{api}/template-parts/twentytwentyfive//header",
    headers=hdrs,
    json={"content": HEADER_HTML},
    timeout=20
)
print("Header update status:", r.status_code)
if r.status_code != 200:
    print(r.text[:400])
else:
    print("Header successfully updated to US Newspaper Masthead!")
