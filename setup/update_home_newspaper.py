# -*- coding: utf-8 -*-
"""
머니노트365 첫 화면(twentytwentyfive//home) 미국 주요 언론사(NYT / WSJ / Bloomberg) 스타일 구축
"""
import os, requests, base64
from dotenv import load_dotenv
load_dotenv()

api = os.getenv("WP_API_URL")
user = os.getenv("WP_USERNAME")
pw = os.getenv("WP_PASSWORD")
tok = base64.b64encode(f"{user}:{pw}".encode()).decode()
hdrs = {"Authorization": f"Basic {tok}", "Content-Type": "application/json"}

HOME_HTML = """<!-- wp:template-part {"slug":"header","theme":"twentytwentyfive"} /-->

<!-- wp:group {"tagName":"main","className":"mn-front-main","style":{"spacing":{"margin":{"top":"0","bottom":"0"},"padding":{"top":"0","bottom":"48px"}}},"layout":{"type":"default"}} -->
<main class="wp-block-group mn-front-main" style="margin-top:0;margin-bottom:0;padding-top:0;padding-bottom:48px">

	<!-- 본문 메인 컨테이너 -->
	<!-- wp:group {"className":"mn-front-container","layout":{"type":"default"}} -->
	<div class="wp-block-group mn-front-container">

		<!-- 1. BREAKING NEWS WIRE BAR -->
		<!-- wp:group {"className":"mn-wire-bar","layout":{"type":"flex","flexWrap":"nowrap","alignItems":"center"}} -->
		<div class="wp-block-group mn-wire-bar">
			<!-- wp:html -->
			<span class="mn-wire-badge">BREAKING</span>
			<!-- /wp:html -->
			<!-- wp:query {"queryId":101,"query":{"perPage":1,"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","inherit":false}} -->
			<div class="wp-block-query">
				<!-- wp:post-template -->
					<!-- wp:post-title {"isLink":true} /-->
				<!-- /wp:post-template -->
			</div>
			<!-- /wp:query -->
		</div>
		<!-- /wp:group -->

		<!-- 2. HERO 3-COLUMN EDITORIAL GRID (24% | 52% | 24%) -->
		<!-- wp:columns {"className":"mn-hero-cols"} -->
		<div class="wp-block-columns mn-hero-cols">

			<!-- 좌측 칼럼: 최신 단신 (LATEST DISPATCHES) -->
			<!-- wp:column {"width":"24%","className":"mn-hero-col-left"} -->
			<div class="wp-block-column mn-hero-col-left" style="flex-basis:24%">
				<!-- wp:html -->
				<div class="mn-col-label">LATEST DISPATCHES</div>
				<!-- /wp:html -->
				<!-- wp:query {"queryId":102,"query":{"perPage":4,"pages":0,"offset":1,"postType":"post","order":"desc","orderBy":"date","inherit":false}} -->
				<div class="wp-block-query">
					<!-- wp:post-template -->
						<!-- wp:group {"className":"mn-wire-item","layout":{"type":"default"}} -->
						<div class="wp-block-group mn-wire-item">
							<!-- wp:post-terms {"term":"category"} /-->
							<!-- wp:post-title {"isLink":true} /-->
							<!-- wp:post-date /-->
						</div>
						<!-- /wp:group -->
					<!-- /wp:post-template -->
				</div>
				<!-- /wp:query -->
			</div>
			<!-- /wp:column -->

			<!-- 중앙 칼럼: 1면 톱기사 (TOP STORY) + EDITOR'S PICKS -->
			<!-- wp:column {"width":"52%","className":"mn-hero-col-center"} -->
			<div class="wp-block-column mn-hero-col-center" style="flex-basis:52%">
				<!-- wp:query {"queryId":103,"query":{"perPage":1,"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","inherit":false},"className":"mn-lead-story"} -->
				<div class="wp-block-query mn-lead-story">
					<!-- wp:post-template -->
						<!-- wp:post-featured-image {"isLink":true,"aspectRatio":"16/9","scale":"cover"} /-->
						<!-- wp:post-terms {"term":"category","style":{"typography":{"fontSize":"0.75rem","fontWeight":"800"}}} /-->
						<!-- wp:post-title {"isLink":true,"level":2} /-->
						<!-- wp:post-excerpt {"showMoreOnNewLine":false,"excerptLength":42} /-->
						<!-- wp:post-date {"style":{"typography":{"fontSize":"0.78rem"}},"textColor":"contrast-3"} /-->
					<!-- /wp:post-template -->
				</div>
				<!-- /wp:query -->

				<!-- wp:html -->
				<div style="border-top:1px solid #d4d4d8; margin:22px 0 14px; padding-top:10px; font-size:0.74rem; font-weight:800; letter-spacing:0.1em; color:#52525b;">EDITOR'S PICKS</div>
				<!-- /wp:html -->

				<!-- wp:query {"queryId":104,"query":{"perPage":2,"pages":0,"offset":5,"postType":"post","order":"desc","orderBy":"date","inherit":false},"className":"mn-editorial-item"} -->
				<div class="wp-block-query mn-editorial-item">
					<!-- wp:post-template {"layout":{"type":"grid","columnCount":2}} -->
						<!-- wp:post-featured-image {"isLink":true,"aspectRatio":"16/9","scale":"cover"} /-->
						<!-- wp:post-title {"isLink":true,"style":{"typography":{"fontSize":"0.98rem","fontWeight":"700","lineHeight":"1.38"}}} /-->
						<!-- wp:post-date {"style":{"typography":{"fontSize":"0.74rem"}},"textColor":"contrast-3"} /-->
					<!-- /wp:post-template -->
				</div>
				<!-- /wp:query -->
			</div>
			<!-- /wp:column -->

			<!-- 우측 칼럼: 트렌드 & 모빌리티 포커스 -->
			<!-- wp:column {"width":"24%","className":"mn-hero-col-right"} -->
			<div class="wp-block-column mn-hero-col-right" style="flex-basis:24%">
				<!-- wp:html -->
				<div class="mn-col-label">TREND &amp; MOBILITY</div>
				<!-- /wp:html -->
				<!-- wp:query {"queryId":105,"query":{"perPage":1,"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","inherit":false,"taxQuery":{"category":[496,196]}},"className":"mn-editorial-item"} -->
				<div class="wp-block-query mn-editorial-item">
					<!-- wp:post-template -->
						<!-- wp:group {"className":"mn-wire-item","layout":{"type":"default"}} -->
						<div class="wp-block-group mn-wire-item">
							<!-- wp:post-featured-image {"isLink":true,"aspectRatio":"16/9","scale":"cover"} /-->
							<!-- wp:post-terms {"term":"category"} /-->
							<!-- wp:post-title {"isLink":true} /-->
							<!-- wp:post-date /-->
						</div>
						<!-- /wp:group -->
					<!-- /wp:post-template -->
				</div>
				<!-- /wp:query -->

				<!-- wp:query {"queryId":106,"query":{"perPage":3,"pages":0,"offset":1,"postType":"post","order":"desc","orderBy":"date","inherit":false,"taxQuery":{"category":[496,196]}}} -->
				<div class="wp-block-query">
					<!-- wp:post-template -->
						<!-- wp:group {"className":"mn-wire-item","layout":{"type":"default"}} -->
						<div class="wp-block-group mn-wire-item">
							<!-- wp:post-terms {"term":"category"} /-->
							<!-- wp:post-title {"isLink":true} /-->
							<!-- wp:post-date /-->
						</div>
						<!-- /wp:group -->
					<!-- /wp:post-template -->
				</div>
				<!-- /wp:query -->
			</div>
			<!-- /wp:column -->

		</div>
		<!-- /wp:columns -->

	</div>
	<!-- /wp:group -->

	<!-- 3. BLOOMBERG / CNBC STYLE DARK MARKETS BAND -->
	<!-- wp:group {"className":"mn-dark-markets","layout":{"type":"default"}} -->
	<div class="wp-block-group mn-dark-markets">
		<!-- wp:group {"className":"mn-dark-markets-inner","layout":{"type":"default"}} -->
		<div class="wp-block-group mn-dark-markets-inner">
			<!-- wp:html -->
			<div class="mn-dark-head">
				<h2>MARKETS &amp; GLOBAL BRIEFING</h2>
				<a href="https://kingbrightsucces.com/category/daily-report/">ALL MARKET REPORTS &rarr;</a>
			</div>
			<!-- /wp:html -->
			<!-- wp:query {"queryId":107,"query":{"perPage":4,"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","inherit":false,"taxQuery":{"category":[22,24,23,26]}}} -->
			<div class="wp-block-query">
				<!-- wp:post-template {"layout":{"type":"grid","columnCount":4}} -->
					<!-- wp:group {"className":"mn-dark-card","layout":{"type":"default"}} -->
					<div class="wp-block-group mn-dark-card">
						<!-- wp:post-featured-image {"isLink":true,"aspectRatio":"16/9","scale":"cover"} /-->
						<!-- wp:post-terms {"term":"category"} /-->
						<!-- wp:post-title {"isLink":true} /-->
						<!-- wp:post-date /-->
					</div>
					<!-- /wp:group -->
				<!-- /wp:post-template -->
			</div>
			<!-- /wp:query -->
		</div>
		<!-- /wp:group -->
	</div>
	<!-- /wp:group -->

	<!-- 하단 섹션 컨테이너 -->
	<!-- wp:group {"className":"mn-front-container","layout":{"type":"default"}} -->
	<div class="wp-block-group mn-front-container">

		<!-- 4. MOBILITY & FUTURE AUTO SECTION -->
		<!-- wp:html -->
		<div class="mn-sec-head">
			<h2>MOBILITY &amp; FUTURE AUTO</h2>
			<a href="https://kingbrightsucces.com/category/mobility/">MORE MOBILITY &rarr;</a>
		</div>
		<!-- /wp:html -->
		<!-- wp:query {"queryId":108,"query":{"perPage":3,"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","inherit":false,"taxQuery":{"category":[496]}},"className":"mn-editorial-item"} -->
		<div class="wp-block-query mn-editorial-item">
			<!-- wp:post-template {"layout":{"type":"grid","columnCount":3}} -->
				<!-- wp:post-featured-image {"isLink":true,"aspectRatio":"16/9","scale":"cover"} /-->
				<!-- wp:post-title {"isLink":true,"style":{"typography":{"fontSize":"1.08rem","fontWeight":"800","lineHeight":"1.38"}}} /-->
				<!-- wp:post-excerpt {"showMoreOnNewLine":false,"excerptLength":24,"style":{"typography":{"fontSize":"0.88rem"}},"textColor":"contrast-3"} /-->
				<!-- wp:post-date {"style":{"typography":{"fontSize":"0.75rem"}},"textColor":"contrast-3"} /-->
			<!-- /wp:post-template -->
		</div>
		<!-- /wp:query -->

		<!-- 5. REAL-TIME TRENDING ISSUES -->
		<!-- wp:html -->
		<div class="mn-sec-head">
			<h2>REAL-TIME TRENDS &amp; ISSUES</h2>
			<a href="https://kingbrightsucces.com/category/trend-issues/">MORE TRENDS &rarr;</a>
		</div>
		<!-- /wp:html -->
		<!-- wp:query {"queryId":109,"query":{"perPage":4,"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","inherit":false,"taxQuery":{"category":[196]}},"className":"mn-editorial-item"} -->
		<div class="wp-block-query mn-editorial-item">
			<!-- wp:post-template {"layout":{"type":"grid","columnCount":4}} -->
				<!-- wp:post-featured-image {"isLink":true,"aspectRatio":"16/9","scale":"cover"} /-->
				<!-- wp:post-title {"isLink":true,"style":{"typography":{"fontSize":"0.98rem","fontWeight":"700","lineHeight":"1.4"}}} /-->
				<!-- wp:post-date {"style":{"typography":{"fontSize":"0.74rem"}},"textColor":"contrast-3"} /-->
			<!-- /wp:post-template -->
		</div>
		<!-- /wp:query -->

		<!-- 6. 3-COLUMN DESK SECTIONS (POLITICS / ENTERTAINMENT / SPORTS) -->
		<!-- wp:columns {"className":"mn-desk-cols"} -->
		<div class="wp-block-columns mn-desk-cols">

			<!-- POLITICS -->
			<!-- wp:column -->
			<div class="wp-block-column">
				<!-- wp:html -->
				<div class="mn-desk-title"><span>POLITICS · 정치</span><a href="https://kingbrightsucces.com/category/politics/">MORE &rarr;</a></div>
				<!-- /wp:html -->
				<!-- wp:query {"queryId":110,"query":{"perPage":1,"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","inherit":false,"taxQuery":{"category":[184]}},"className":"mn-desk-lead"} -->
				<div class="wp-block-query mn-desk-lead">
					<!-- wp:post-template -->
						<!-- wp:post-featured-image {"isLink":true,"aspectRatio":"16/9","scale":"cover"} /-->
						<!-- wp:post-title {"isLink":true} /-->
						<!-- wp:post-date {"style":{"typography":{"fontSize":"0.74rem"}},"textColor":"contrast-3"} /-->
					<!-- /wp:post-template -->
				</div>
				<!-- /wp:query -->
				<!-- wp:query {"queryId":111,"query":{"perPage":3,"pages":0,"offset":1,"postType":"post","order":"desc","orderBy":"date","inherit":false,"taxQuery":{"category":[184]}}} -->
				<div class="wp-block-query">
					<!-- wp:post-template -->
						<!-- wp:group {"className":"mn-wire-item","layout":{"type":"default"}} -->
						<div class="wp-block-group mn-wire-item">
							<!-- wp:post-title {"isLink":true} /-->
							<!-- wp:post-date /-->
						</div>
						<!-- /wp:group -->
					<!-- /wp:post-template -->
				</div>
				<!-- /wp:query -->
			</div>
			<!-- /wp:column -->

			<!-- ENTERTAINMENT -->
			<!-- wp:column -->
			<div class="wp-block-column">
				<!-- wp:html -->
				<div class="mn-desk-title"><span>ENTERTAINMENT · 연예</span><a href="https://kingbrightsucces.com/category/entertainment/">MORE &rarr;</a></div>
				<!-- /wp:html -->
				<!-- wp:query {"queryId":112,"query":{"perPage":1,"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","inherit":false,"taxQuery":{"category":[163]}},"className":"mn-desk-lead"} -->
				<div class="wp-block-query mn-desk-lead">
					<!-- wp:post-template -->
						<!-- wp:post-featured-image {"isLink":true,"aspectRatio":"16/9","scale":"cover"} /-->
						<!-- wp:post-title {"isLink":true} /-->
						<!-- wp:post-date {"style":{"typography":{"fontSize":"0.74rem"}},"textColor":"contrast-3"} /-->
					<!-- /wp:post-template -->
				</div>
				<!-- /wp:query -->
				<!-- wp:query {"queryId":113,"query":{"perPage":3,"pages":0,"offset":1,"postType":"post","order":"desc","orderBy":"date","inherit":false,"taxQuery":{"category":[163]}}} -->
				<div class="wp-block-query">
					<!-- wp:post-template -->
						<!-- wp:group {"className":"mn-wire-item","layout":{"type":"default"}} -->
						<div class="wp-block-group mn-wire-item">
							<!-- wp:post-title {"isLink":true} /-->
							<!-- wp:post-date /-->
						</div>
						<!-- /wp:group -->
					<!-- /wp:post-template -->
				</div>
				<!-- /wp:query -->
			</div>
			<!-- /wp:column -->

			<!-- SPORTS -->
			<!-- wp:column -->
			<div class="wp-block-column">
				<!-- wp:html -->
				<div class="mn-desk-title"><span>SPORTS · 스포츠</span><a href="https://kingbrightsucces.com/category/sports/">MORE &rarr;</a></div>
				<!-- /wp:html -->
				<!-- wp:query {"queryId":114,"query":{"perPage":1,"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","inherit":false,"taxQuery":{"category":[164]}},"className":"mn-desk-lead"} -->
				<div class="wp-block-query mn-desk-lead">
					<!-- wp:post-template -->
						<!-- wp:post-featured-image {"isLink":true,"aspectRatio":"16/9","scale":"cover"} /-->
						<!-- wp:post-title {"isLink":true} /-->
						<!-- wp:post-date {"style":{"typography":{"fontSize":"0.74rem"}},"textColor":"contrast-3"} /-->
					<!-- /wp:post-template -->
				</div>
				<!-- /wp:query -->
				<!-- wp:query {"queryId":115,"query":{"perPage":3,"pages":0,"offset":1,"postType":"post","order":"desc","orderBy":"date","inherit":false,"taxQuery":{"category":[164]}}} -->
				<div class="wp-block-query">
					<!-- wp:post-template -->
						<!-- wp:group {"className":"mn-wire-item","layout":{"type":"default"}} -->
						<div class="wp-block-group mn-wire-item">
							<!-- wp:post-title {"isLink":true} /-->
							<!-- wp:post-date /-->
						</div>
						<!-- /wp:group -->
					<!-- /wp:post-template -->
				</div>
				<!-- /wp:query -->
			</div>
			<!-- /wp:column -->

		</div>
		<!-- /wp:columns -->

		<!-- 7. RESEARCH & INVESTMENT ACADEMY -->
		<!-- wp:html -->
		<div class="mn-sec-head">
			<h2>RESEARCH &amp; INVESTMENT ACADEMY</h2>
			<a href="https://kingbrightsucces.com/category/invest-study/">MORE RESEARCH &rarr;</a>
		</div>
		<!-- /wp:html -->
		<!-- wp:query {"queryId":116,"query":{"perPage":4,"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","inherit":false,"taxQuery":{"category":[31,32,30,27]}},"className":"mn-editorial-item"} -->
		<div class="wp-block-query mn-editorial-item">
			<!-- wp:post-template {"layout":{"type":"grid","columnCount":4}} -->
				<!-- wp:post-featured-image {"isLink":true,"aspectRatio":"16/9","scale":"cover"} /-->
				<!-- wp:post-terms {"term":"category","style":{"typography":{"fontSize":"0.72rem","fontWeight":"800"}}} /-->
				<!-- wp:post-title {"isLink":true,"style":{"typography":{"fontSize":"0.98rem","fontWeight":"700","lineHeight":"1.4"}}} /-->
				<!-- wp:post-date {"style":{"typography":{"fontSize":"0.74rem"}},"textColor":"contrast-3"} /-->
			<!-- /wp:post-template -->
		</div>
		<!-- /wp:query -->

	</div>
	<!-- /wp:group -->

</main>
<!-- /wp:group -->

<!-- wp:template-part {"slug":"footer","theme":"twentytwentyfive"} /-->
"""

r = requests.post(
    f"{api}/templates/twentytwentyfive//home",
    headers=hdrs,
    json={"content": HOME_HTML},
    timeout=25
)
print("Home template update status:", r.status_code)
if r.status_code != 200:
    print(r.text[:500])
else:
    print("Front page successfully updated to US Newspaper Layout!")
