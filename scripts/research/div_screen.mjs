// 배당 한눈에 비교용 자료 (2026-11-29 대표 요청: 밸류노트에 배당주 비교 페이지 + 일본·중국 배당주 조사)
// 밸류노트 기업 목록(c/scores.json) 전체의 배당 기록을 야후에서 받아, 해마다 준 1주당 배당과 연속 기록을 계산한다.
// 결과: c/div-screen.json  (사용: node scripts/research/div_screen.mjs)
// 주의: 연도는 배당락일 기준 달력 연도. 중간배당을 새로 시작한 회사는 한 해에 두 번 잡혀 증가율이 부풀 수 있다 — 소개 전 회사 공시로 다시 확인한다.
import fs from 'node:fs';
import path from 'node:path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..');
const S = JSON.parse(fs.readFileSync(path.join(ROOT, 'c', 'scores.json'), 'utf8'));
const NOW = new Date(); const Y = NOW.getUTCFullYear(); const LAST = Y - 1; // 마지막으로 다 지난 해
const sym = (k, m) => { if (m === 'US') return k.toUpperCase(); const i = k.lastIndexOf('-'); return k.slice(0, i).toUpperCase() + '.' + k.slice(i + 1).toUpperCase(); };
async function yahoo(s) {
  const p1 = Math.floor(Date.UTC(Y - 12, 0, 1) / 1000), p2 = Math.floor(Date.now() / 1000) + 86400;
  const url = `https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(s)}?period1=${p1}&period2=${p2}&interval=1mo&events=div`;
  for (let a = 0; a < 3; a++) {
    try {
      const r = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0 (valuenote)' } });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const res = (await r.json())?.chart?.result?.[0]; if (!res) throw new Error('no result');
      const off = (res.meta?.gmtoffset ?? 0) * 1000; const day = (t) => new Date(t * 1000 + off).toISOString().slice(0, 10);
      const q = res.indicators?.quote?.[0]?.close || []; const px = [];
      (res.timestamp || []).forEach((t, i) => { if (typeof q[i] === 'number' && isFinite(q[i]) && q[i] > 0) px.push([day(t), q[i]]); });
      const dv = Object.values(res.events?.dividends || {}).map((e) => [day(e.date), e.amount]).filter((e) => e[1] > 0).sort((x, y) => (x[0] < y[0] ? -1 : 1));
      return { px, dv, cur: res.meta?.currency, last: res.meta?.regularMarketPrice };
    } catch (e) { if (a === 2) return { err: e.message }; await new Promise((r) => setTimeout(r, 1200 * (a + 1))); }
  }
}
const r2 = (x) => (x == null || !isFinite(x) ? null : Math.round(x * 100) / 100);
function calc(d) {
  const by = {}; for (const [dt, a] of d.dv) { const y = +dt.slice(0, 4); by[y] = (by[y] || 0) + a; }
  const yrs = []; for (let y = LAST - 10; y <= LAST; y++) yrs.push([y, r2(by[y] || 0)]);
  const g = (y) => by[y] || 0;
  let keep = 0; for (let y = LAST; y > LAST - 10; y--) { if (g(y) > 0 && g(y - 1) > 0 && g(y) >= g(y - 1) * 0.97) keep++; else break; }   // 깎지 않고 이어 온 햇수
  let up = 0; for (let y = LAST; y > LAST - 10; y--) { if (g(y - 1) > 0 && g(y) > g(y - 1) * 1.005) up++; else break; }                     // 해마다 늘린 햇수
  let cuts = 0; for (let y = LAST; y > LAST - 10; y--) if (g(y - 1) > 0 && g(y) < g(y - 1) * 0.97) cuts++;
  const cagr = (n) => (g(LAST) > 0 && g(LAST - n) > 0 ? (Math.pow(g(LAST) / g(LAST - n), 1 / n) - 1) * 100 : null);
  const cut12 = new Date(Date.now() - 365 * 86400e3).toISOString().slice(0, 10);
  const ttm = d.dv.filter((e) => e[0] > cut12).reduce((s, e) => s + e[1], 0);
  const px = d.last || d.px.at(-1)?.[1]; const p5d = `${Y - 5}${NOW.toISOString().slice(4, 10)}`;
  let p5 = null; for (const [dt, v] of d.px) { if (dt <= p5d) p5 = v; else break; }
  return { px: r2(px), cur: d.cur, ttm: r2(ttm), yld: r2(px ? (ttm / px) * 100 : null), keep, up, cuts, g5: r2(cagr(5)), g10: r2(cagr(10)), px5: r2(p5 ? (px / p5 - 1) * 100 : null), yrs };
}
const keys = Object.keys(S.c); const out = {}; let i = 0, fail = 0;
async function worker() { while (i < keys.length) { const k = keys[i++]; const v = S.c[k]; const s = sym(k, v[4]); const d = await yahoo(s); if (!d || d.err || !d.px?.length) { fail++; out[k] = { n: v[0], m: v[4], t: s, err: d?.err || 'no data' }; continue; } out[k] = { n: v[0], m: v[4], t: s, sc: v[1], q: v[2], ind: v[6], ...calc(d) }; await new Promise((r) => setTimeout(r, 120)); } }
await Promise.all(Array.from({ length: 5 }, worker));
// 이익 증가(1주당 순이익 5년 연평균)와 자기자본이익률을 밸류노트 스크리너 자료에서 붙인다. 실패해도 배당 자료는 남긴다.
try {
  const cfg = fs.readFileSync(path.join(ROOT, 'config.js'), 'utf8');
  const U = cfg.match(/SUPABASE_URL:\s*'([^']+)'/)[1], K = cfg.match(/SUPABASE_ANON_KEY:\s*'([^']+)'/)[1];
  const docs = await (await fetch(`${U}/rest/v1/docs?collection=eq.screen&select=id,data`, { headers: { apikey: K, Authorization: 'Bearer ' + K } })).json();
  const fin = {}; for (const d of docs) if (String(d.id).startsWith('chunk-')) for (const r of d.data?.rows || []) fin[String(r.t).toUpperCase()] = r.fin || {};
  let hit = 0; for (const k of Object.keys(out)) { const f = fin[String(out[k].t).toUpperCase()]; if (!f) continue; hit++; out[k].eps = r2(f.epsCagr); out[k].roe = r2(f.roeAvg); }
  console.log('이익 자료 붙임', hit);
} catch (e) { console.log('이익 자료 실패', e.message); }
// 스크리너 자료에 이익 증가율이 비어 있는 회사는 회사 공시로 확인한 값을 넣는다 (근거를 함께 적는다)
const EPS_FIX = { '8306-t': [28.6, '미쓰비시UFJ 결산: 1주당 순이익 60.49엔(2021.3) → 213.16엔(2026.3)'] };
for (const [k, [e, src]] of Object.entries(EPS_FIX)) if (out[k] && out[k].eps == null) { out[k].eps = e; out[k].epsSrc = src; }
for (const v of Object.values(out)) { if (v.err) continue; v.ok = [v.keep >= 10 ? 1 : 0, v.g5 != null && v.g5 >= 10 ? 1 : 0, v.yld != null && v.yld >= 3 ? 1 : 0, v.eps != null && v.eps > 0 ? 1 : 0, v.px5 != null && v.px5 >= 100 ? 1 : 0]; v.pass = v.ok.reduce((x, y) => x + y, 0); v.gr = v.pass === 5 ? 'S' : v.pass === 4 ? 'A' : v.pass === 3 ? 'B' : ''; }   // 2026-11-29 대표: 기준 5개(주가 5년 2배 이상 추가 — 17:18 대표: 37% 오른 회사는 S등급이 아니다) · 5개 통과 S등급
fs.writeFileSync(path.join(ROOT, 'c', 'div-screen.json'), JSON.stringify({ built: NOW.toISOString().slice(0, 10), last: LAST, note: '배당락일 기준 달력 연도 합계 · 야후 파이낸스 · 분할 반영', c: out }));
console.log('종목', keys.length, '실패', fail);
