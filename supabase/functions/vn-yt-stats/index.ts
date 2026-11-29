// vn-yt-stats (2026-11-13): 밸류노트 영상별 성과를 유튜브 분석 API로 직접 수집 — PC 크롬(스튜디오 화면 읽기) 없이.
// 대표 11/13 "통계수집 진행해" (11/9 이후 롱폼 클릭률·지속률이 비어 있었음). 크론 3시간마다, x-cron 헤더 = app_config vn_cron_secret.
// youtube_posts.stats.api 에 원본을, stats.studio 에는 관리자·진단이 읽는 칸(views·avg_sec·avg_pct·watch_hours·subs·impressions·ctr·retention)을 채운다.
// 2026-11-29: 노출·클릭률을 영상 묶음 조회로 못 받을 때 롱폼은 한 편씩(차원 없이 → 날짜별) 다시 물어본다. 조회수는 공개 조회수와 비교해 큰 값을 쓴다.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2.45.4";
const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const VN_CH = "UCXh2Zs40HIrLZK5GTrHyYSQ";
const json = (o: unknown, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "Content-Type": "application/json; charset=utf-8" } });
async function cfg(key: string) { const { data } = await sb.from("app_config").select("value").eq("key", key).maybeSingle(); return data?.value; }
async function tok() {
  const { data: a } = await sb.from("youtube_account").select("*").eq("id", 1).maybeSingle();
  if (!a?.refresh_token || a.channel_id !== VN_CH) throw new Error("밸류노트 유튜브 연결 없음");
  if (a.access_token && a.expires_at && Date.parse(a.expires_at) - Date.now() > 300e3) return a.access_token as string;
  const form = new URLSearchParams({ client_id: Deno.env.get("YOUTUBE_CLIENT_ID")!, client_secret: Deno.env.get("YOUTUBE_CLIENT_SECRET")!, grant_type: "refresh_token", refresh_token: a.refresh_token });
  const t = await (await fetch("https://oauth2.googleapis.com/token", { method: "POST", body: form })).json();
  if (!t.access_token) throw new Error("토큰 갱신 실패");
  await sb.from("youtube_account").update({ access_token: t.access_token, expires_at: new Date(Date.now() + (t.expires_in || 3600) * 1000).toISOString(), updated_at: new Date().toISOString() }).eq("id", 1);
  return t.access_token as string;
}
const r1 = (n: number) => Math.round(n * 10) / 10;
Deno.serve(async (req) => {
  const secret = await cfg("vn_cron_secret");
  if (!secret || req.headers.get("x-cron") !== secret) return json({ error: "key" }, 403);
  try {
    const T = await tok();
    const H = { Authorization: "Bearer " + T };
    const today = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
    const { data: rows, error } = await sb.from("youtube_posts").select("id,kind,youtube_id,duration,stats,scheduled_at")
      .eq("status", "uploaded").not("youtube_id", "is", null).lte("scheduled_at", new Date().toISOString()).order("scheduled_at", { ascending: false }).limit(120);
    if (error) throw new Error(error.message);
    const list = rows || [];
    const report = async (metrics: string, ids: string[]) => {
      const u = `https://youtubeanalytics.googleapis.com/v2/reports?ids=channel%3D%3DMINE&startDate=2026-10-01&endDate=${today}&metrics=${metrics}&dimensions=video&filters=video%3D%3D${ids.join(",")}&maxResults=200&sort=-views`;
      const j = await (await fetch(u, { headers: H })).json();
      if (j.error) throw new Error(j.error.message || "analytics error");
      const cols = (j.columnHeaders || []).map((c: any) => c.name);
      const out: Record<string, Record<string, number>> = {};
      for (const row of (j.rows || [])) { const o: Record<string, number> = {}; cols.forEach((c: string, i: number) => { if (i > 0) o[c] = Number(row[i]); }); out[String(row[0])] = o; }
      return out;
    };
    const base: Record<string, Record<string, number>> = {};
    const imp: Record<string, Record<string, number>> = {};
    let impNote = "ok";
    const ids = list.map((r: any) => r.youtube_id);
    for (let i = 0; i < ids.length; i += 40) {
      const part = ids.slice(i, i + 40);
      Object.assign(base, await report("views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,comments,shares", part));
      if (impNote === "ok") {
        try { Object.assign(imp, await report("views,videoThumbnailImpressions,videoThumbnailImpressionsClickRate", part)); }
        catch (e) { impNote = "노출·클릭률은 API에서 받지 못함: " + String((e as Error).message).slice(0, 120); }
      }
    }
    // 묶음 조회가 안 되면 롱폼 최근 25편을 한 편씩 다시 묻는다: ① 차원 없이 ② 날짜별(합산)
    let impMode = impNote === "ok" ? "video" : "";
    if (impNote !== "ok") {
      const M = "videoThumbnailImpressions,videoThumbnailImpressionsClickRate";
      const one = async (vid: string, dim: string) => {
        const u = `https://youtubeanalytics.googleapis.com/v2/reports?ids=channel%3D%3DMINE&startDate=2026-10-01&endDate=${today}&metrics=${M}${dim ? "&dimensions=" + dim : ""}&filters=video%3D%3D${vid}`;
        const j = await (await fetch(u, { headers: H })).json();
        if (j.error) throw new Error(j.error.message || "analytics error");
        const rs: number[][] = (j.rows || []).map((x: any[]) => x.slice(dim ? 1 : 0).map(Number));
        let I = 0, C = 0; for (const x of rs) { I += x[0] || 0; C += (x[0] || 0) * (x[1] || 0); }
        return I > 0 ? { videoThumbnailImpressions: I, videoThumbnailImpressionsClickRate: C / I } : null;
      };
      const longs = list.filter((x: any) => x.kind === "long").slice(0, 25);
      let errs = "";
      for (const dim of ["", "day"]) {
        try {
          for (const r of longs) { const o = await one(r.youtube_id, dim); if (o) imp[r.youtube_id] = o; }
          impMode = dim || "single"; impNote = "ok (" + impMode + ")"; break;
        } catch (e) { errs += " / " + (dim || "single") + ": " + String((e as Error).message).slice(0, 90); }
      }
      if (!impMode) impNote += errs;
    }
    // 롱폼 최근 10편 시청 지속 곡선
    const ret: Record<string, Record<string, number>> = {};
    let retNote = "ok";
    for (const r of list.filter((x: any) => x.kind === "long" && Number(x.duration) > 60).slice(0, 10)) {
      try {
        const u = `https://youtubeanalytics.googleapis.com/v2/reports?ids=channel%3D%3DMINE&startDate=2026-10-01&endDate=${today}&metrics=audienceWatchRatio&dimensions=elapsedVideoTimeRatio&filters=video%3D%3D${r.youtube_id}`;
        const j = await (await fetch(u, { headers: H })).json();
        if (j.error) { retNote = String(j.error.message).slice(0, 120); continue; }
        const pts: [number, number][] = (j.rows || []).map((x: any) => [Number(x[0]), Number(x[1])]);
        if (pts.length < 20) continue;
        const d = Number(r.duration);
        const at = (ratio: number) => { let best = pts[0]; for (const p of pts) if (Math.abs(p[0] - ratio) < Math.abs(best[0] - ratio)) best = p; return r1(best[1] * 100); };
        ret[r.id] = { s15: at(15 / d), s30: at(30 / d), m1: at(60 / d), p25: at(0.25), p50: at(0.5), p75: at(0.75), end: at(0.97) };
      } catch (e) { retNote = String((e as Error).message).slice(0, 120); }
    }
    const nowIso = new Date().toISOString();
    let n = 0;
    for (const r of list) {
      const b = base[r.youtube_id]; if (!b) continue;
      const im = imp[r.youtube_id] || {};
      const old = (r.stats || {}) as any; const os = (old.studio || {}) as any;
      const api: any = { views: b.views, watch_hours: r1((b.estimatedMinutesWatched || 0) / 60), avg_sec: Math.round(b.averageViewDuration || 0), avg_pct: r1(b.averageViewPercentage || 0), subs: b.subscribersGained || 0, likes: b.likes || 0, comments: b.comments || 0, shares: b.shares || 0, at: nowIso };
      if (im.videoThumbnailImpressions != null) { api.impressions = im.videoThumbnailImpressions; api.ctr = r1((im.videoThumbnailImpressionsClickRate || 0) * (im.videoThumbnailImpressionsClickRate <= 1 ? 100 : 1)); }
      const pubViews = Number(old.public?.views || 0);
      const studio: any = { ...os, views: Math.max(Number(os.views || 0), api.views, pubViews), watch_hours: api.watch_hours, avg_sec: api.avg_sec, avg_pct: api.avg_pct, subs: api.subs, likes: api.likes, at: nowIso, by: "analytics-api" };
      if (api.impressions != null) { studio.impressions = api.impressions; studio.ctr = api.ctr; studio.ctr_at = nowIso; studio.ctr_by = "analytics-api"; }
      if (ret[r.id]) studio.retention = { ...(os.retention || {}), ...ret[r.id] };
      await sb.from("youtube_posts").update({ stats: { ...old, api, studio } }).eq("id", r.id);
      n++;
    }
    return json({ ok: true, videos: list.length, updated: n, impressions: impNote, imp_mode: impMode, imp_rows: Object.keys(imp).length, retention: Object.keys(ret).length, retention_note: retNote });
  } catch (e) { return json({ error: String((e as Error).message || e).slice(0, 400) }, 500); }
});
