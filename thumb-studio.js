/* 썸네일 스튜디오 (2026-12-08)
   대표 14:30 "항상 우리 병목이 썸네일" · 14:31 "황제의 일기 포함 다른 것도 다 쓸 수 있는 프로그램을 관리자 페이지에"
   · 14:35 "우리 기존 틀에만 국한되는 게 아니라, 어떤 주제를 던지면 그 주제로 잘 됐던 것들을 전부 수집해서 그에 맞게 재생산"
   흐름: ① 주제 → 함수 thumb-research 가 유튜브에서 그 주제로 터진 롱폼 썸네일을 모은다(바로)
        ② 분석 요청 → Claude가 모은 썸네일을 눈으로 보고 '통하는 유형'과 우리 시안(그리기 명세)을 채운다
        ③ 시안을 화면에서 바로 고치고(글자·크기·색·사진) A/B/C 로 확정
   원본: docs 'thumb_jobs' (id T<yymmdd>-<hhmmss>). 그리기는 전부 이 파일의 tsDraw() 한 벌 — 틀이 아니라 명세(spec)를 그린다. */
const TS = { jobs: null, job: null, loading: false, busy: false, sort: 'score', sel: -1, img: {}, saveT: 0, show: 40 };
const TS_BRANDS = {
  valuenote: { name: '밸류노트', accent: '#FF4D6D', font: '"SUIT Variable","SUIT",sans-serif', weight: 900, logo: 'vn' },
  emperor: { name: '황제의 일기', accent: '#D8B26A', font: '"SUIT Variable","SUIT",sans-serif', weight: 900, logo: '' },
  side: { name: '사이드 채널', accent: '#FFD84A', font: '"SUIT Variable","SUIT",sans-serif', weight: 900, logo: '' },
};
const TS_COL = { w: '#FFFFFF', g: '#EBEBF0', y: '#FFE14A', k: '#0C0C0E', r: '#E5202E', t: '#19E0C0' };
const tsColor = (c, b) => c === 'accent' || c === 'pink' ? b.accent : TS_COL[c] || c || '#fff';
const tsMan = v => v >= 1e8 ? (v / 1e8).toFixed(1) + '억' : v >= 1e4 ? Math.round(v / 1e4) + '만' : n0(v);

function tsImg(src){
  if(!src) return Promise.resolve(null);
  if(TS.img[src]) return TS.img[src];
  return TS.img[src] = new Promise(res => { const im = new Image(); if(/^https?:/.test(src) && !src.startsWith(location.origin)) im.crossOrigin = 'anonymous'; im.onload = () => res(im); im.onerror = () => res(null); im.src = src; });
}
/* 명세 하나를 1280×720 캔버스에 그린다 */
async function tsDraw(cv, spec, brand){
  const W = 1280, H = 720, b = brand || TS_BRANDS.valuenote; cv.width = W; cv.height = H;
  const x = cv.getContext('2d'), bg = spec.bg || {};
  try { await Promise.all([document.fonts.load(`${b.weight} 120px ${b.font}`), document.fonts.load('800 30px Montserrat'), document.fonts.load('300 30px Montserrat')]); } catch(e){}
  x.fillStyle = bg.color || '#0c0c0e'; x.fillRect(0, 0, W, H);
  const im = await tsImg(bg.src);
  if(im){
    const k = Math.max(W / im.width, H / im.height) * (bg.zoom || 1), sw = im.width * k, sh = im.height * k;
    const x0 = Math.min(0, Math.max(W - sw, (bg.px ?? .5) * W - (bg.cx ?? .5) * sw)), y0 = Math.min(0, Math.max(H - sh, (bg.py ?? .4) * H - (bg.cy ?? .4) * sh));
    x.save(); x.filter = `brightness(${bg.bright ?? 1}) saturate(${bg.sat ?? 1.05}) contrast(${bg.contrast ?? 1.06})${bg.blur ? ` blur(${bg.blur}px)` : ''}`;
    if(bg.flip){ x.translate(W, 0); x.scale(-1, 1); } x.drawImage(im, bg.flip ? W - x0 - sw : x0, y0, sw, sh); x.restore();
  }
  const pn = spec.panel;   // 한쪽을 단색으로 덮는 판(JIT 결: 왼쪽 검정 + 오른쪽 인물)
  if(pn){ const V = pn.side === 'bottom' || pn.side === 'top', D = V ? H : W, w = D * (pn.w || .45), f = D * (pn.fade ?? .16), S = pn.side === 'left' || pn.side === 'top' || !pn.side;
    const a0 = S ? 0 : D, a1 = S ? w + f : D - w - f, g = V ? x.createLinearGradient(0, a0, 0, a1) : x.createLinearGradient(a0, 0, a1, 0);
    const c = pn.color || '#000'; g.addColorStop(0, c); g.addColorStop(w / (w + f), c); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; const o = S ? 0 : D - w - f; V ? x.fillRect(0, o, W, w + f) : x.fillRect(o, 0, w + f, H); }
  (spec.shades || []).forEach(s => { const a = s.a ?? .85, sz = s.w ?? .6, p = s.pow ?? 1.25; let g;
    if(s.side === 'left') g = x.createLinearGradient(0, 0, W * sz, 0); else if(s.side === 'right') g = x.createLinearGradient(W, 0, W * (1 - sz), 0);
    else if(s.side === 'top') g = x.createLinearGradient(0, 0, 0, H * sz); else if(s.side === 'bottom') g = x.createLinearGradient(0, H, 0, H * (1 - sz));
    if(!g){ x.fillStyle = `rgba(0,0,0,${a})`; x.fillRect(0, 0, W, H); return; }
    for(let i = 0; i <= 8; i++) g.addColorStop(i / 8, `rgba(0,0,0,${a * Math.pow(1 - i / 8, p)})`); x.fillStyle = g; x.fillRect(0, 0, W, H); });
  if(b.logo === 'vn' && spec.logo !== false){ x.save(); x.fillStyle = '#fff'; x.textBaseline = 'top'; try { x.letterSpacing = '2.5px'; } catch(e){}
    x.font = '300 30px Montserrat'; const wn = x.measureText('NOTE').width; x.font = '800 30px Montserrat'; const wv = x.measureText('VALUE').width;
    x.shadowColor = 'rgba(0,0,0,.6)'; x.shadowBlur = 8; x.fillText('VALUE', W - 40 - wn - wv - 2, 36); x.font = '300 30px Montserrat'; x.fillText('NOTE', W - 40 - wn, 36); x.restore(); }
  const pos = spec.pos || {}, LX = pos.x ?? 64, gap = pos.gap ?? 6, lines = (spec.lines || []).filter(l => l && l.length && l.some(p => p.t));
  const fnt = (s, w) => `${w || b.weight} ${s}px ${b.font}`, lh = l => Math.max(...l.map(p => p.s || 120));
  const lw = l => l.reduce((a, p) => { x.font = fnt(p.s || 120, p.w); return a + x.measureText(p.t || '').width + (p.dx || 0); }, 0);
  const totalH = lines.reduce((a, l) => a + lh(l), 0) + gap * Math.max(0, lines.length - 1);
  let y = pos.anchor === 'top' ? (pos.top ?? 150) : pos.anchor === 'middle' ? (H - totalH) / 2 : H - (pos.bottom ?? 80) - totalH;
  const firstTop = y, sx = l => pos.align === 'right' ? W - LX - lw(l) : pos.align === 'center' ? (W - lw(l)) / 2 : LX;
  const st = spec.stroke, put = (t, px, py, col) => { x.save(); x.textBaseline = 'alphabetic'; x.lineJoin = 'round';
    if(st && st.w){ x.strokeStyle = st.c || '#000'; x.lineWidth = st.w; x.strokeText(t, px, py); }
    x.shadowColor = 'rgba(0,0,0,.88)'; x.shadowBlur = spec.shadow ?? 16; x.shadowOffsetX = 4; x.shadowOffsetY = 6; x.fillStyle = col; x.fillText(t, px, py); x.restore(); };
  const over = [];
  lines.forEach(l => { const h = lh(l), base = y + h * .86; let px = sx(l); const full = lw(l); if(full > W - LX - 24) over.push(Math.round(full));
    if(spec.box){ x.fillStyle = spec.box.c || 'rgba(0,0,0,.82)'; const pd = spec.box.pad ?? 12; x.fillRect(px - pd, y - 2, full + pd * 2, h + 6); }
    l.forEach(p => { if(!p.t) return; px += p.dx || 0; x.font = fnt(p.s || 120, p.w);
      if(p.bg){ const w = x.measureText(p.t).width, ps = p.s || 120; x.fillStyle = tsColor(p.bg, b); x.fillRect(px - ps * .08, base - ps * .86, w + ps * .16, ps * 1.08); }
      if(p.ul){ const w = x.measureText(p.t).width, uh = (p.s || 120) * .2; x.fillStyle = b.accent; x.beginPath(); x.roundRect(px - 6, base - uh * .45, w + 12, uh, uh / 2); x.fill(); }
      put(p.t, px, base, tsColor(p.c, b)); px += x.measureText(p.t).width; });
    y += h + gap; });
  let yTop = firstTop;
  if(spec.top && spec.top.t){ const ts = spec.top.s || 92; yTop = firstTop - 26 - ts; x.font = fnt(ts, 800); const w = x.measureText(spec.top.t).width, bar = spec.top.bar !== false;
    const tx = pos.align === 'right' ? W - LX - w : pos.align === 'center' ? (W - w) / 2 : LX + (bar ? 30 : 0);
    if(bar && (!pos.align || pos.align === 'left')){ x.fillStyle = b.accent; x.fillRect(LX, yTop + ts * .1, 12, ts * .86); }
    if(spec.top.bg){ x.fillStyle = tsColor(spec.top.bg, b); x.beginPath(); x.roundRect(tx - 18, yTop - 4, w + 36, ts + 14, 12); x.fill(); }
    put(spec.top.t, tx, yTop + ts * .86, tsColor(spec.top.c || 'g', b)); }
  if(spec.quote){ const q = spec.quote.s || 170; x.save(); x.font = `700 ${q}px Georgia,"Times New Roman",serif`; x.textBaseline = 'alphabetic'; x.shadowColor = 'rgba(0,0,0,.8)'; x.shadowBlur = 8; x.fillStyle = tsColor(spec.quote.c || 'accent', b);
    x.fillText('“', LX - 6, yTop - 16 + q * .42); x.restore(); }
  if(spec.badge && spec.badge.t){ const s = spec.badge.s || 46; x.font = fnt(s, 800); const w = x.measureText(spec.badge.t).width; x.fillStyle = tsColor(spec.badge.bg || 'accent', b); x.beginPath(); x.roundRect(LX - 8, 36, w + 40, s + 22, 12); x.fill();
    x.fillStyle = tsColor(spec.badge.c || 'w', b); x.textBaseline = 'alphabetic'; x.fillText(spec.badge.t, LX + 12, 36 + 11 + s * .86); }
  return { over };
}
const tsBrand = () => TS_BRANDS[(TS.job && TS.job.data.channel) || 'valuenote'] || TS_BRANDS.valuenote;

/* ── 데이터 ── */
async function tsLoad(){
  if(TS.loading) return; TS.loading = true;
  const { data } = await sb.from('docs').select('id,data,updated_at').eq('collection', 'thumb_jobs').order('updated_at', { ascending: false }).limit(40);
  TS.jobs = data || []; TS.loading = false;
  const want = location.hash.split('/')[1]; const j = TS.jobs.find(x => x.id === want) || (TS.job && TS.jobs.find(x => x.id === TS.job.id)); if(j) TS.job = j;
  if(page() === 'thumb') render();
}
async function tsSave(now){
  const j = TS.job; if(!j) return; clearTimeout(TS.saveT);
  const go = async () => { const t = new Date().toISOString();
    const { error } = j.isNew ? await sb.from('docs').insert({ owner: (await sb.auth.getUser()).data.user.id, collection: 'thumb_jobs', id: j.id, data: j.data, updated_at: t })
      : await sb.from('docs').update({ data: j.data, updated_at: t }).eq('collection', 'thumb_jobs').eq('id', j.id);
    if(error) toast('저장하지 못했습니다: ' + error.message, true); else j.isNew = false; };
  if(now) return go(); TS.saveT = setTimeout(go, 1200);
}
async function tsCollect(){
  const topic = $('#ts-topic').value.trim(); if(!topic){ toast('주제를 넣어 주세요', true); return; }
  const sp = s => s.split(/[,\n]/).map(v => v.trim()).filter(Boolean);
  TS.busy = true; render();
  const { data, error } = await sb.functions.invoke('thumb-research', { body: { action: 'collect', topic, queries: sp($('#ts-q').value), queries_en: sp($('#ts-qen').value) } }).catch(e => ({ error: e }));
  TS.busy = false;
  if(error || !data || !data.ok){ toast('수집하지 못했습니다: ' + ((data && data.error) || (error && error.message) || ''), true); render(); return; }
  const d = new Date(Date.now() + 9 * 3600e3).toISOString(), id = 'T' + d.slice(2, 10).replace(/-/g, '') + '-' + d.slice(11, 19).replace(/:/g, '');
  TS.job = { id, isNew: true, data: { channel: $('#ts-ch').value, topic, title: $('#ts-title').value.trim(), brief: $('#ts-brief').value.trim(), status: 'collected', at: new Date().toISOString(), refs: data, starred: [], patterns: [], variants: [], photos: [], picked: {} } };
  TS.jobs = [TS.job, ...(TS.jobs || [])]; TS.sel = -1; await tsSave(true); toast(`터진 썸네일 ${data.items.length}장을 모았습니다`); render();
}

/* ── 화면 ── */
function vThumb(){
  if(!TS.jobs){ tsLoad(); return head('썸네일 스튜디오', '주제를 넣으면 그 주제로 터진 썸네일을 모아, 그 유형대로 우리 시안을 만듭니다', 'thumb') + '<div class="card"><div class="empty">불러오는 중</div></div>'; }
  const j = TS.job, d = j && j.data;
  const form = `<div class="card ts-form">
    <div class="ts-row"><select id="ts-ch">${Object.entries(TS_BRANDS).map(([k, v]) => `<option value="${k}"${d && d.channel === k ? ' selected' : ''}>${v.name}</option>`).join('')}</select>
      <input id="ts-topic" placeholder="주제 (예: AI 일자리, 금값 전망, 옵티머스 로봇)" value="${esc((d && d.topic) || '')}">
      <button class="soc-btn" id="ts-go"${TS.busy ? ' disabled' : ''}>${TS.busy ? '모으는 중… (10~20초)' : '터진 썸네일 모으기'}</button></div>
    <div class="ts-row"><input id="ts-q" placeholder="추가 검색어, 쉼표로 (비워도 유튜브 자동완성 검색어를 함께 찾습니다)" value="${esc(d && d.refs ? (d.refs.queries || []).slice(1).join(', ') : '')}">
      <input id="ts-qen" placeholder="영어 검색어 (해외 사례까지 볼 때)" value="${esc(d && d.refs ? (d.refs.queries_en || []).join(', ') : '')}"></div>
    <div class="ts-row"><input id="ts-title" placeholder="우리 영상 제목 (시안 문구를 만들 때 씁니다)" value="${esc((d && d.title) || '')}"></div>
    <textarea id="ts-brief" rows="2" placeholder="영상 내용 한두 줄·꼭 넣을 인물이나 숫자">${esc((d && d.brief) || '')}</textarea>
    ${TS.jobs.length ? `<div class="ts-jobs">${TS.jobs.slice(0, 14).map(x => `<button data-ts-job="${esc(x.id)}" class="${j && j.id === x.id ? 'on' : ''}">${esc(x.data.topic || x.id)}<small>${esc((TS_BRANDS[x.data.channel] || {}).name || '')} · ${x.data.variants && x.data.variants.length ? '시안 ' + x.data.variants.length : x.data.status === 'requested' ? '분석 대기' : '수집'}</small></button>`).join('')}</div>` : ''}
  </div>`;
  if(!j) return head('썸네일 스튜디오', '주제를 넣으면 그 주제로 터진 썸네일을 모아, 그 유형대로 우리 시안을 만듭니다', 'thumb') + form;
  const refs = (d.refs && d.refs.items) || [], star = new Set(d.starred || []), byId = Object.fromEntries(refs.map(r => [r.video_id, r]));
  const sorted = [...refs].sort((a, b) => TS.sort === 'views' ? b.views - a.views : TS.sort === 'ratio' ? (b.ratio || 0) - (a.ratio || 0) : (b.score || 0) - (a.score || 0));
  const ref = r => `<div class="ts-ref${star.has(r.video_id) ? ' on' : ''}" data-ts-ref="${esc(r.video_id)}"><a href="${esc(r.url)}" target="_blank" rel="noopener"><img src="${esc(r.thumb)}" loading="lazy" alt=""></a>
    <button class="st" title="이 느낌으로">${star.has(r.video_id) ? '★' : '☆'}</button>
    <div class="x"><b>${tsMan(r.views)}회</b>${r.ratio != null ? ` · 구독자의 ${r.ratio}배` : ''}${r.lang === 'en' ? ' · 해외' : ''}</div><div class="t">${esc(r.title)}</div><div class="m">${esc(r.channel)} · ${esc(r.published || '')}</div></div>`;
  const pats = (d.patterns || []).map((p, i) => `<div class="ts-pat"><div class="h"><b>${i + 1}. ${esc(p.name)}</b>${p.share ? `<span>${esc(p.share)}</span>` : ''}</div>
    <div class="m">${esc(p.why || '')}</div>${p.recipe ? `<div class="rc">${esc(p.recipe)}</div>` : ''}
    <div class="ex">${(p.refs || []).slice(0, 4).map(id => byId[id] ? `<a href="${esc(byId[id].url)}" target="_blank" rel="noopener" title="${esc(byId[id].title)}"><img src="${esc(byId[id].thumb)}" loading="lazy" alt=""></a>` : '').join('')}</div></div>`).join('');
  const vars = d.variants || [], pk = d.picked || {}, slotOf = i => Object.keys(pk).find(k => pk[k] && pk[k].i === i);
  const varsHtml = vars.map((v, i) => `<div class="ts-var${TS.sel === i ? ' on' : ''}" data-ts-var="${i}"><canvas width="1280" height="720"></canvas><div class="cap"><b>${esc(v.label || '시안 ' + (i + 1))}</b>${v.pattern ? `<span>${esc(v.pattern)}</span>` : ''}${slotOf(i) ? `<em>${slotOf(i).toUpperCase()}안</em>` : ''}</div></div>`).join('');
  const analysis = (d.patterns || []).length ? `<h2>이 주제에서 통한 유형 <span class="qcount">${d.patterns.length}가지 · ${esc(d.analyzed_note || '')}</span></h2><div class="card ts-pats">${pats}</div>`
    : `<h2>유형 분석·시안</h2><div class="card"><div class="ts-row"><div class="m" style="flex:1">${d.status === 'requested' ? '분석 요청을 올려 두었습니다. Claude가 모은 썸네일을 직접 보고 통하는 유형과 시안을 채웁니다 — 채팅에서 "썸네일 분석해 줘"라고 하면 바로 시작합니다.' : '모은 썸네일에서 통하는 유형(문구 공식·구도·색)을 뽑고, 그 유형대로 우리 시안을 만듭니다. 마음에 드는 썸네일은 ☆로 표시해 두면 그 느낌을 우선합니다.'}</div>
      ${d.status === 'requested' ? '' : '<button class="soc-btn" id="ts-req">유형 분석·시안 요청</button>'}</div></div>`;
  return head('썸네일 스튜디오', '주제를 넣으면 그 주제로 터진 썸네일을 모아, 그 유형대로 우리 시안을 만듭니다', 'thumb') + form +
    (vars.length ? `<h2>시안 <span class="qcount">${vars.length}장 · 누르면 글자·사진을 바로 고칩니다</span></h2><div class="ts-vars">${varsHtml}</div><div id="ts-edit"></div>` : '') + analysis +
    `<h2>이 주제로 터진 썸네일 <span class="qcount">${refs.length}장 · 검색어 ${((d.refs && d.refs.queries) || []).length + ((d.refs && d.refs.queries_en) || []).length}개 · 후보 ${(d.refs && d.refs.found) || 0}편 중</span></h2>
    <div class="card"><div class="ts-sort">${[['score', '종합'], ['views', '조회수'], ['ratio', '구독자 대비']].map(([k, l]) => `<button data-ts-sort="${k}" class="${TS.sort === k ? 'on' : ''}">${l}</button>`).join('')}
      <span class="m">검색어: ${esc(((d.refs && d.refs.queries) || []).concat((d.refs && d.refs.queries_en) || []).join(' · '))}</span></div>
      <div class="ts-refs">${sorted.slice(0, TS.show).map(ref).join('') || '<div class="empty">조건(롱폼·조회 3만 이상)에 맞는 영상이 없습니다</div>'}</div>
      ${sorted.length > TS.show ? `<button class="soc-btn ghost" id="ts-more" style="margin-top:10px">더 보기 (${sorted.length - TS.show}장)</button>` : ''}</div>`;
}
function tsEditor(){
  const el = $('#ts-edit'), j = TS.job; if(!el || !j) return; const v = (j.data.variants || [])[TS.sel]; if(!v){ el.innerHTML = ''; return; }
  const s = v.spec, bg = s.bg = s.bg || {}, cols = [['w', '흰색'], ['accent', '강조색'], ['y', '노랑'], ['t', '청록'], ['r', '빨강'], ['g', '밝은 회색']];
  const sel = (c, at) => `<select ${at}>${cols.map(([k, l]) => `<option value="${k}"${(c || 'w') === k || (k === 'accent' && c === 'pink') ? ' selected' : ''}>${l}</option>`).join('')}</select>`;
  const photos = j.data.photos || [];
  el.innerHTML = `<div class="card ts-ed"><div class="l">
      <label>위 작은 줄</label><div class="ts-row"><input data-ts-f="top.t" value="${esc((s.top && s.top.t) || '')}" placeholder="(없음)"><input type="number" data-ts-f="top.s" value="${(s.top && s.top.s) || 92}" min="40" max="140"></div>
      ${(s.lines || []).map((l, li) => `<label>큰 글씨 ${li + 1}줄</label>${l.map((p, pi) => `<div class="ts-row"><input data-ts-p="${li}.${pi}.t" value="${esc(p.t || '')}"><input type="number" data-ts-p="${li}.${pi}.s" value="${p.s || 120}" min="40" max="220">${sel(p.c, `data-ts-p="${li}.${pi}.c"`)}</div>`).join('')}`).join('')}
      <div class="ts-row"><button class="soc-btn ghost" data-ts-add="line">＋ 줄</button><button class="soc-btn ghost" data-ts-add="part">＋ 마지막 줄에 조각</button><button class="soc-btn ghost" data-ts-add="del">－ 마지막 조각</button></div>
      <div id="ts-warn" class="ts-warn"></div>
    </div><div class="r">
      <label>사진</label><div class="ts-ph">${photos.map((p, i) => `<button data-ts-ph="${i}" class="${bg.src === p.src ? 'on' : ''}" title="${esc(p.note || '')}"><img src="${esc(p.src)}" alt=""></button>`).join('')}<label class="up">＋ 내 사진<input type="file" id="ts-file" accept="image/*" hidden></label></div>
      ${[['zoom', '확대', 1, 3, .05, bg.zoom || 1], ['cx', '사진 가로 초점', 0, 1, .01, bg.cx ?? .5], ['cy', '사진 세로 초점', 0, 1, .01, bg.cy ?? .4], ['px', '화면에서 놓일 자리', 0, 1, .01, bg.px ?? .5], ['bright', '밝기', .4, 1.3, .02, bg.bright ?? 1]].map(([k, l, a, b, st, val]) => `<div class="ts-sl"><span>${l}</span><input type="range" data-ts-bg="${k}" min="${a}" max="${b}" step="${st}" value="${val}"></div>`).join('')}
      <div class="ts-row" style="margin-top:10px">${['a', 'b', 'c'].map(k => `<button class="soc-btn" data-ts-pick="${k}">${k.toUpperCase()}안으로 확정</button>`).join('')}<button class="soc-btn ghost" id="ts-dl">내려받기</button><button class="soc-btn ghost" id="ts-dup">복제</button></div>
    </div></div>`;
  const cv = $(`[data-ts-var="${TS.sel}"] canvas`), redraw = async () => { const r = await tsDraw(cv, s, tsBrand()); const w = $('#ts-warn'); if(w) w.textContent = r.over.length ? '글자가 화면을 넘칩니다 — 문구를 줄이거나 크기를 낮춰 주세요' : ''; tsSave(); };
  const setPath = (o, path, val) => { const ks = path.split('.'); let t = o; ks.slice(0, -1).forEach(k => { t = t[k] = t[k] || {}; }); t[ks.at(-1)] = val; };
  el.querySelectorAll('[data-ts-f]').forEach(i => i.oninput = () => { setPath(s, i.dataset.tsF, i.type === 'number' ? +i.value : i.value); redraw(); });
  el.querySelectorAll('[data-ts-p]').forEach(i => { const f = () => { const [li, pi, k] = i.dataset.tsP.split('.'); s.lines[+li][+pi][k] = i.type === 'number' ? +i.value : i.value; redraw(); }; i.oninput = f; i.onchange = f; });
  el.querySelectorAll('[data-ts-bg]').forEach(i => i.oninput = () => { bg[i.dataset.tsBg] = +i.value; redraw(); });
  el.querySelectorAll('[data-ts-ph]').forEach(b => b.onclick = () => { const p = photos[+b.dataset.tsPh]; Object.assign(bg, { src: p.src, cx: p.cx ?? .5, cy: p.cy ?? .4, zoom: p.zoom ?? bg.zoom ?? 1 }); tsEditor(); });
  el.querySelectorAll('[data-ts-add]').forEach(b => b.onclick = () => { const k = b.dataset.tsAdd, L = s.lines = s.lines || [];
    if(k === 'line') L.push([{ t: '새 줄', c: 'w', s: 110 }]); else if(k === 'part') (L.at(-1) || L[L.push([]) - 1]).push({ t: '조각', c: 'w', s: 96 }); else if(L.length){ L.at(-1).pop(); if(!L.at(-1).length) L.pop(); } tsEditor(); });
  $('#ts-file').onchange = e => { const f = e.target.files[0]; if(!f) return; const rd = new FileReader(); rd.onload = () => { const im = new Image(); im.onload = () => { const c = document.createElement('canvas'), k = Math.min(1, 1920 / im.width); c.width = im.width * k; c.height = im.height * k; c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
    const src = c.toDataURL('image/jpeg', .86); photos.push({ src, note: f.name }); j.data.photos = photos; bg.src = src; tsEditor(); }; im.src = rd.result; }; rd.readAsDataURL(f); };
  const blob = () => new Promise(r => cv.toBlob(r, 'image/jpeg', .93));
  $('#ts-dl').onclick = async () => { const a = document.createElement('a'); a.href = URL.createObjectURL(await blob()); a.download = `${j.id}-${TS.sel + 1}.jpg`; a.click(); };
  $('#ts-dup').onclick = () => { j.data.variants.push({ ...JSON.parse(JSON.stringify(v)), label: (v.label || '시안') + ' 복제' }); TS.sel = j.data.variants.length - 1; tsSave(); render(); };
  el.querySelectorAll('[data-ts-pick]').forEach(b => b.onclick = async () => { const k = b.dataset.tsPick; b.disabled = true; let url = '';
    try { const up = await sb.storage.from('media').upload(`thumbs/${j.id}/${k}.jpg`, await blob(), { upsert: true, contentType: 'image/jpeg', cacheControl: '60' }); if(!up.error) url = sb.storage.from('media').getPublicUrl(`thumbs/${j.id}/${k}.jpg`).data.publicUrl; } catch(e){}
    j.data.picked = { ...(j.data.picked || {}), [k]: { i: TS.sel, spec: JSON.parse(JSON.stringify(s)), url, at: new Date().toISOString() } }; j.data.status = 'picked'; await tsSave(true);
    toast(`${k.toUpperCase()}안으로 확정했습니다${url ? '' : ' (파일 올리기는 실패 — 내려받기로 받아 주세요)'}`); render(); });
  redraw();
}
function bindThumb(){
  const m = $('#main'), j = TS.job;
  const go = $('#ts-go'); if(go) go.onclick = tsCollect;
  const tp = $('#ts-topic'); if(tp) tp.onkeydown = e => { if(e.key === 'Enter') tsCollect(); };
  m.querySelectorAll('[data-ts-job]').forEach(b => b.onclick = () => { TS.job = TS.jobs.find(x => x.id === b.dataset.tsJob); TS.sel = -1; TS.show = 40; history.replaceState(null, '', '#thumb/' + TS.job.id); render(); });
  if(!j) return;
  ['title', 'brief'].forEach(k => { const i = $('#ts-' + k); if(i) i.onchange = () => { j.data[k] = i.value.trim(); tsSave(); }; });
  const ch = $('#ts-ch'); if(ch) ch.onchange = () => { j.data.channel = ch.value; tsSave(); render(); };
  m.querySelectorAll('[data-ts-sort]').forEach(b => b.onclick = () => { TS.sort = b.dataset.tsSort; render(); });
  m.querySelectorAll('.ts-ref .st').forEach(b => b.onclick = () => { const id = b.closest('[data-ts-ref]').dataset.tsRef, s = new Set(j.data.starred || []); s.has(id) ? s.delete(id) : s.add(id); j.data.starred = [...s]; tsSave(); render(); });
  const more = $('#ts-more'); if(more) more.onclick = () => { TS.show += 40; render(); };
  const rq = $('#ts-req'); if(rq) rq.onclick = async () => { j.data.status = 'requested'; j.data.req_at = new Date().toISOString(); await tsSave(true); toast('분석 요청을 올렸습니다'); render(); };
  m.querySelectorAll('[data-ts-var]').forEach(el => { const i = +el.dataset.tsVar; tsDraw(el.querySelector('canvas'), j.data.variants[i].spec, tsBrand()); el.onclick = () => { if(TS.sel === i) return; TS.sel = i; m.querySelectorAll('.ts-var').forEach(x => x.classList.toggle('on', +x.dataset.tsVar === i)); tsEditor(); }; });
  if(TS.sel >= 0) tsEditor();
}
document.head.insertAdjacentHTML('beforeend', `<style>
.ts-form .ts-row,.ts-ed .ts-row{display:flex;gap:8px;margin-bottom:8px;align-items:center;flex-wrap:wrap}
.ts-form input,.ts-form select,.ts-form textarea,.ts-ed input,.ts-ed select{font:inherit;font-size:14px;padding:9px 11px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink);min-width:0}
.ts-form input,.ts-form textarea{flex:1;width:100%}.ts-form select{flex:0 0 auto}.ts-ed input[type=number]{flex:0 0 78px;width:78px}.ts-ed .ts-row input:not([type=number]){flex:1}
.ts-jobs{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}.ts-jobs button{border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:10px;padding:6px 10px;font:inherit;font-size:13px;font-weight:700;cursor:pointer;text-align:left}
.ts-jobs button small{display:block;font-weight:500;color:var(--muted);font-size:11px}.ts-jobs button.on{border-color:#FF4D6D;box-shadow:inset 0 0 0 1px #FF4D6D}
.ts-sort{display:flex;gap:6px;align-items:center;margin-bottom:12px;flex-wrap:wrap}.ts-sort button{border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:999px;padding:5px 12px;font:inherit;font-size:13px;cursor:pointer}.ts-sort button.on{background:#191919;color:#fff;border-color:#191919}
.ts-refs{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px}.ts-ref{position:relative;min-width:0}.ts-ref img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:10px;display:block;background:#111}
.ts-ref.on img{outline:3px solid #FF4D6D}.ts-ref .st{position:absolute;top:6px;right:6px;border:0;border-radius:8px;background:rgba(0,0,0,.65);color:#FFE14A;font-size:17px;width:32px;height:32px;cursor:pointer}
.ts-ref .x{font-size:12.5px;margin-top:6px}.ts-ref .t{font-size:13px;font-weight:700;line-height:1.35;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin-top:2px}.ts-ref .m{font-size:12px;color:var(--muted);margin-top:2px}
.ts-pats{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}.ts-pat .h{display:flex;justify-content:space-between;gap:8px;align-items:baseline}.ts-pat .h span{font-size:12px;color:var(--muted)}
.ts-pat .m{font-size:13px;line-height:1.5;margin:4px 0}.ts-pat .rc{font-size:12.5px;background:var(--bg);border-radius:8px;padding:7px 9px;margin:6px 0}.ts-pat .ex{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}.ts-pat .ex img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:6px;display:block}
.ts-vars{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px;margin-bottom:14px}.ts-var{cursor:pointer;min-width:0}.ts-var canvas{width:100%;display:block;border-radius:12px;background:#111}.ts-var.on canvas{outline:3px solid #FF4D6D}
.ts-var .cap{display:flex;gap:8px;align-items:baseline;font-size:13px;margin-top:6px}.ts-var .cap span{color:var(--muted);font-size:12px}.ts-var .cap em{margin-left:auto;font-style:normal;font-weight:800;color:#FF4D6D}
.ts-ed{display:grid;grid-template-columns:1.1fr 1fr;gap:20px;margin-bottom:16px}.ts-ed label{display:block;font-size:12px;color:var(--muted);margin:8px 0 4px}.ts-ed .l>label:first-child,.ts-ed .r>label:first-child{margin-top:0}
.ts-ph{display:flex;gap:6px;flex-wrap:wrap}.ts-ph button,.ts-ph .up{width:96px;height:54px;border:1px solid var(--line);border-radius:8px;overflow:hidden;padding:0;cursor:pointer;background:var(--bg);display:flex;align-items:center;justify-content:center;font-size:12px;color:var(--muted);margin:0}
.ts-ph img{width:100%;height:100%;object-fit:cover}.ts-ph button.on{outline:3px solid #FF4D6D}
.ts-sl{display:flex;align-items:center;gap:10px;font-size:12.5px;margin-top:6px}.ts-sl span{flex:0 0 120px;color:var(--muted)}.ts-sl input{flex:1}.ts-warn{color:#FF4D6D;font-size:12.5px;font-weight:700;min-height:18px}
@media(max-width:760px){.ts-ed{grid-template-columns:1fr}}
</style>`);
