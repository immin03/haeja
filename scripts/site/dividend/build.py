import re
import os
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))+'/'
semi=open(R+'semi.html',encoding='utf-8').read()
css=semi[semi.index('<style>')+7:semi.index('</style>')]
js=semi.split('\n')
trk='\n'.join(js[424:432]).replace("'/semi:'","'/dividend:'").replace("send('visit', '/semi')","send('visit', '/dividend')")
i0=next(i for i,l in enumerate(js) if l.startswith('var UA = navigator.userAgent'))
i1=next(i for i,l in enumerate(js) if l.startswith("addEventListener('scroll', function(){ var d = document.documentElement"))
out_js='\n'.join(js[i0:i1+1])
KAKAO='<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="#000" d="M12 3C6.48 3 2 6.58 2 11c0 2.83 1.84 5.31 4.6 6.73l-.98 3.62c-.09.33.29.59.57.39l4.3-2.86c.5.06 1 .1 1.51.1 5.52 0 10-3.58 10-8S17.52 3 12 3z"/></svg>'
EXTRA=open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/extra.css',encoding='utf-8').read()
BODY=open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/body.html',encoding='utf-8').read().replace('{{KAKAO}}',KAKAO)
APP=open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/app.js',encoding='utf-8').read()
head='''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>배당주 한눈에 비교 · 한국·일본·중국·미국 · 밸류노트</title>
<meta name="description" content="배당률만 보면 놓치는 것을 같이 봅니다. 10년 무삭감, 5년 배당 증가, 배당률, 이익 증가 4개 기준으로 한국·일본·중국·미국 배당주를 한 화면에서 비교하고, 해외 배당 세금까지 계산합니다.">
<meta property="og:type" content="website">
<meta property="og:site_name" content="밸류노트 ValueNote">
<meta property="og:title" content="배당주 한눈에 비교 — 기준 5개를 모두 통과한 S등급 회사는 몇 개일까">
<meta property="og:description" content="한국·일본·중국·미국 배당주의 10년 배당 기록과 이익을 같은 기준으로 비교합니다. 해외 배당 세금 계산 포함.">
<meta property="og:image" content="https://www.valuenote.co.kr/og.png">
<meta property="og:url" content="https://www.valuenote.co.kr/dividend">
<meta property="og:locale" content="ko_KR">
<link rel="canonical" href="https://www.valuenote.co.kr/dividend">
<link rel="icon" type="image/png" href="/favicon-64.png?v=6">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=6">
<meta name="theme-color" content="#161616">
<link rel="preload" href="/fonts/montserrat-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/sun-typeface/SUIT@2.0.5/fonts/variable/woff2/SUIT-Variable.css">
<style>'''+css+EXTRA+'''</style>
</head>
'''
html=head+BODY+'\n<script>\n(function(){\nvar $ = function(s){ return document.querySelector(s); };\nvar esc = function(s){ return String(s == null ? \'\' : s).replace(/[&<>"\']/g, function(c){ return {\'&\':\'&amp;\',\'<\':\'&lt;\',\'>\':\'&gt;\',\'"\':\'&quot;\',"\'":\'&#39;\'}[c]; }); };\n'+trk+'\n'+out_js+'\n'+APP+'\n})();\n</script>\n</body>\n</html>\n'
open(R+'dividend.html','w',encoding='utf-8').write(html); print(len(html))
