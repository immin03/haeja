// 썸네일 스튜디오 — 주제별 '잘된 썸네일' 수집 (2026-12-08, 대표 14:35 "어떠한 주제를 던지면 그 주제로 잘 됐던 것들을 전부 다 수집해서 그에 맞게 재생산").
// 유튜브 공개 검색(youtubei)만 쓴다. 로그인·API 키·LLM 없음. 저장은 하지 않는다(채널 구독자 수 7일 캐시 'bench_ch'만 bench-scan 과 같이 쓴다).
//  action "collect" : { topic, queries?, queries_en?, min_views?, limit? }
//     → 주제 + 유튜브 자동완성 검색어로, [전체 기간 조회수순 · 올해 조회수순 · 관련도순] 세 갈래로 롱폼을 찾아
//       조회수와 '구독자 대비 배수'를 붙여 돌려준다. 썸네일 주소 포함.
//  action "suggest" : { topic } → 유튜브 자동완성 검색어만
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2.45.4";

const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36";
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS" };
// 검색 필터: 동영상만 + [전체 기간 조회수순] [올해 조회수순] [관련도순]
const SP = [["all", "CAMSAhAB"], ["year", "CAMSBAgFEAE%3D"], ["rel", "EgIQAQ%3D%3D"]] as const;

async function pool<T>(xs: T[], n: number, f: (x: T) => Promise<void>) {
  let i = 0; await Promise.all(Array.from({ length: Math.min(n, xs.length) }, async () => { while (i < xs.length) { const x = xs[i++]; try { await f(x); } catch (_) { /* skip */ } } }));
}
async function yti(path: string, body: any, lang = "ko") {
  const r = await fetch(`https://www.youtube.com/youtubei/v1/${path}?prettyPrint=false`, { method: "POST",
    headers: { "User-Agent": UA, "Content-Type": "application/json" },
    body: JSON.stringify({ context: { client: { clientName: "WEB", clientVersion: "2.20251001.00.00", hl: lang === "en" ? "en" : "ko", gl: lang === "en" ? "US" : "KR" } }, ...body }) });
  if (!r.ok) throw new Error("yt " + r.status);
  return await r.json();
}
const txt = (o: any) => o?.simpleText ?? (o?.runs || []).map((r: any) => r.text).join("") ?? "";
const UNIT: Record<string, number> = { "천": 1e3, "만": 1e4, "억": 1e8, K: 1e3, M: 1e6, B: 1e9 };
function viewsOf(t: string): number | null {
  const m = String(t || "").replace(/,/g, "").match(/([\d.]+)\s*(천|만|억|K|M|B)?/i);
  if (!m) return null;
  return Math.round(Number(m[1]) * (UNIT[(m[2] || "").toUpperCase()] || UNIT[m[2] || ""] || 1));
}
function parseSubs(s: string): number | null {
  let m = s.match(/구독자\s*([\d.,]+)\s*(천|만|억)?\s*명/);
  if (m) return Math.round(Number(m[1].replace(/,/g, "")) * (UNIT[m[2] || ""] || 1));
  m = s.match(/([\d.,]+)\s*([KMB])?\s*subscribers/i);
  if (m) return Math.round(Number(m[1].replace(/,/g, "")) * (UNIT[(m[2] || "").toUpperCase()] || 1));
  return null;
}
const secOf = (t: string) => { const p = String(t || "").split(":").map(Number); return p.some(isNaN) ? 0 : p.reduce((a, b) => a * 60 + b, 0); };

async function channelInfo(id: string) {
  const j = await yti("browse", { browseId: id });
  const s = JSON.stringify(j?.header || {}).slice(0, 200000);
  const m = s.match(/구독자\s*[\d.,]+\s*(?:천|만|억)?\s*명/) || s.match(/[\d.,]+\s*[KMB]?\s*subscribers/i);
  const handle = (s.match(/"(@[A-Za-z0-9._-]{2,40})"/) || [])[1] || "";
  return { subs: m ? parseSubs(m[0]) : null, title: j?.metadata?.channelMetadataRenderer?.title || "", handle };
}
async function subsFor(ids: string[], maxNew = 70): Promise<Map<string, any>> {
  const out = new Map<string, any>();
  const { data: pub } = await sb.rpc("publisher_id");
  for (let i = 0; i < ids.length; i += 200) {
    const { data } = await sb.from("docs").select("id,data,updated_at").eq("owner", pub).eq("collection", "bench_ch").in("id", ids.slice(i, i + 200));
    (data || []).forEach((r: any) => { if (Date.parse(r.updated_at) > Date.now() - 7 * 864e5 && r.data?.subs != null) out.set(r.id, r.data); });
  }
  const need = ids.filter((x) => x && !out.has(x)).slice(0, maxNew);
  const save: any[] = [];
  await pool(need, 5, async (id) => { const c = await channelInfo(id); if (c.subs != null) { out.set(id, c); save.push({ owner: pub, collection: "bench_ch", id, data: c, updated_at: new Date().toISOString() }); } });
  for (let i = 0; i < save.length; i += 200) await sb.from("docs").upsert(save.slice(i, i + 200), { onConflict: "owner,collection,id" });
  return out;
}
function collectVids(node: any, out: Map<string, any>, tag: string, q: string, lang: string, depth = 0) {
  if (!node || typeof node !== "object" || depth > 40) return;
  if (Array.isArray(node)) { for (const x of node) collectVids(x, out, tag, q, lang, depth + 1); return; }
  const v = node.videoRenderer;
  if (v?.videoId) {
    const by = v.ownerText?.runs?.[0]; const len = txt(v.lengthText);
    const prev = out.get(v.videoId);
    if (prev) { if (!prev.via.includes(tag)) prev.via.push(tag); if (!prev.qs.includes(q)) prev.qs.push(q); return; }
    out.set(v.videoId, { id: v.videoId, title: txt(v.title), channel: by?.text || "", channel_id: by?.navigationEndpoint?.browseEndpoint?.browseId || "",
      views: viewsOf(txt(v.viewCountText)) || 0, length_s: secOf(len), length: len, published: txt(v.publishedTimeText), via: [tag], qs: [q], lang });
    return;
  }
  for (const k in node) collectVids(node[k], out, tag, q, lang, depth + 1);
}
async function suggest(topic: string, lang = "ko"): Promise<string[]> {
  try {
    const r = await fetch(`https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&hl=${lang}&gl=${lang === "en" ? "US" : "KR"}&q=${encodeURIComponent(topic)}`, { headers: { "User-Agent": UA } });
    const buf = new Uint8Array(await r.arrayBuffer());
    let s = ""; try { s = new TextDecoder("utf-8", { fatal: true }).decode(buf); } catch (_) { s = new TextDecoder("euc-kr").decode(buf); }
    const j = JSON.parse(s);
    return (j?.[1] || []).map((x: any) => String(x)).filter((x: string) => x && x !== topic).slice(0, 8);
  } catch (_) { return []; }
}

async function collect(p: any) {
  const topic = String(p.topic || "").trim();
  if (!topic && !(p.queries || []).length) throw new Error("주제를 넣어 주세요");
  const sug = p.no_suggest ? [] : await suggest(topic);
  const qs: string[] = [...new Set([topic, ...(p.queries || []), ...sug.slice(0, p.suggest_n ?? 4)].map((x: string) => String(x).trim()).filter(Boolean))].slice(0, 8);
  const qen: string[] = [...new Set((p.queries_en || []).map((x: string) => String(x).trim()).filter(Boolean))].slice(0, 4) as string[];
  const found = new Map<string, any>();
  const jobs: [string, string, string, string][] = [];
  for (const q of qs) for (const [tag, sp] of SP) jobs.push([q, tag, sp, "ko"]);
  for (const q of qen) for (const [tag, sp] of SP.slice(0, 2)) jobs.push([q, tag, sp, "en"]);
  await pool(jobs, 4, async ([q, tag, sp, lang]) => { collectVids(await yti("search", { query: q, params: decodeURIComponent(sp) }, lang), found, tag, q, lang); });
  const minV = p.min_views ?? 30000;
  // 롱폼만(3분 이상, 생방송 다시보기처럼 2시간 넘는 것은 제외)
  const vids = [...found.values()].filter((v) => v.views >= minV && v.length_s >= 180 && v.length_s <= 7200 && v.channel_id);
  vids.sort((a, b) => b.views - a.views);
  const top = vids.slice(0, p.pool ?? 160);
  const ch = await subsFor([...new Set(top.map((v) => v.channel_id))] as string[], p.max_new ?? 70);
  const rows = top.map((v) => {
    const c = ch.get(v.channel_id); const subs = c?.subs ?? null;
    return { video_id: v.id, url: "https://www.youtube.com/watch?v=" + v.id, title: v.title, channel: v.channel, channel_id: v.channel_id, handle: c?.handle || "",
      subs, views: v.views, ratio: subs ? Math.round((v.views / Math.max(subs, 1)) * 10) / 10 : null, length: v.length, published: v.published, via: v.via, qs: v.qs, lang: v.lang,
      thumb: `https://i.ytimg.com/vi/${v.id}/mqdefault.jpg`, thumb_hd: `https://i.ytimg.com/vi/${v.id}/maxresdefault.jpg` };
  });
  // 점수: 조회수(로그)와 구독자 대비 배수(로그)를 반반 — 큰 채널의 큰 조회수와 작은 채널의 이변을 같이 올린다
  const sc = (r: any) => Math.log10(Math.max(r.views, 1)) * 10 + Math.log10(Math.max(r.ratio ?? 0.3, 0.1)) * 12;
  rows.forEach((r: any) => { r.score = Math.round(sc(r) * 10) / 10; });
  rows.sort((a: any, b: any) => b.score - a.score);
  return { topic, queries: qs, queries_en: qen, suggested: sug, found: found.size, kept: vids.length, items: rows.slice(0, p.limit ?? 80), at: new Date().toISOString() };
}

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  try {
    const p = await req.json().catch(() => ({}));
    const out = p.action === "suggest" ? { suggested: await suggest(String(p.topic || "")) } : await collect(p);
    return Response.json({ ok: true, ...out }, { headers: CORS });
  } catch (e) { return Response.json({ ok: false, error: String((e as any)?.message || e).slice(0, 300) }, { status: 200, headers: CORS }); }
});
