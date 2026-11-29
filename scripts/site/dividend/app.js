/* ---------- 배당 비교 ---------- */
var sticky = $('#sticky');
function stk(){ var h = $('#hk').getBoundingClientRect(), e = $('.end').getBoundingClientRect().top; sticky.classList.toggle('on', h.bottom < 0 && e > innerHeight * .85); }
addEventListener('scroll', stk, { passive:true }); stk();
document.addEventListener('click', function(e){ var a = e.target.closest && e.target.closest('[data-ev]'); if(a) hit(a.getAttribute('data-ev')); });
var CN = {KR:'한국', JP:'일본', CN:'중국', HK:'홍콩', US:'미국'};
var PICK = ['8306-t','8725-t','8750-t','000333-sz'];
var D = [], ST = { m:'ALL', p4:false, sort:'pass', n:30, open:null };
function f1(v){ return v == null ? '–' : (Math.round(v*10)/10).toFixed(1); }
function sg(v){ return v == null ? '–' : (v > 0 ? '+' : '') + Math.round(v) + '%'; }
function okOf(r){ var o = [r.keep >= 10 ? 1:0, r.g5 != null && r.g5 >= 10 ? 1:0, r.yld != null && r.yld >= 3 ? 1:0, r.eps != null && r.eps > 0 ? 1:0, r.px5 != null && r.px5 > 0 ? 1:0]; return (r.ok && r.ok.length === 5) ? r.ok : o; }
function grOf(r){ return r.pass === 5 ? 'S' : r.pass === 4 ? 'A' : r.pass === 3 ? 'B' : ''; }
function badge(r){ var g = grOf(r); return g ? '<i class="gr gr-' + g + '">' + g + '</i>' : '<i class="gr">–</i>'; }
function dots(o){ return '<span class="dots">' + o.map(function(x){ return '<i class="' + (x ? 'on' : '') + '"></i>'; }).join('') + '</span>'; }
function bars(r, lg){ var y = r.yrs || [], mx = Math.max.apply(null, y.map(function(p){ return p[1]; }).concat([0.0001]));
  return '<div class="bars' + (lg ? ' lg' : '') + '">' + y.map(function(p){ return '<i style="height:' + Math.max(3, p[1]/mx*100) + '%"></i>'; }).join('') + '</div><div class="bx"><span>' + (y[0] ? y[0][0] + '년' : '') + '</span><span>' + (y.length ? y[y.length-1][0] + '년' : '') + '</span></div>'; }
function pickHtml(r){ var o = okOf(r);
  return '<a href="/c/' + r.k + '" data-ev="pick">' +
    '<div class="top"><span class="nm">' + badge(r) + '<small class="c-' + r.m + '">' + CN[r.m] + '</small>' + esc(r.n) + '</span><span class="y num"><small>배당률</small>' + f1(r.yld) + '%</span></div>' +
    '<div class="kv"><span>5년 배당 <b>해마다 ' + sg(r.g5) + '</b></span><span>안 깎은 햇수 <b>' + (r.keep >= 10 ? '10년 이상' : r.keep + '년') + '</b></span><span>주가 5년 <b class="' + (r.px5 < 0 ? 'dn' : '') + '">' + sg(r.px5) + '</b></span></div>' + bars(r) + '</a>'; }
function detail(r){ var o = okOf(r), L = ['10년 동안 안 깎았다','5년 배당 해마다 10% 이상','배당률 3% 이상','이익도 늘었다','주가도 5년 동안 올랐다'];
  return '<div class="dd"><div class="grl">' + badge(r) + (grOf(r) ? ' 등급 · 기준 5개 가운데 ' + r.pass + '개 통과' : ' 기준 5개 가운데 ' + r.pass + '개 통과') + '</div>' + bars(r, 1) +
    '<div class="ok4">' + L.map(function(t, i){ return '<div><span>' + t + '</span><span class="' + (o[i] ? 'p' : 'f') + '">' + (o[i] ? '통과' : '미달') + '</span></div>'; }).join('') + '</div>' +
    '<div class="g"><div><span>안 깎은 햇수</span><b>' + (r.keep >= 10 ? '10년 이상' : r.keep + '년') + '</b></div><div><span>연속 증가</span><b>' + (r.up >= 10 ? '10년 이상' : r.up + '년') + '</b></div>' +
    '<div><span>이익 증가(연)</span><b class="' + (r.eps < 0 ? 'dn' : '') + '">' + (r.eps == null ? '자료 없음' : sg(r.eps)) + '</b></div><div><span>주가 5년</span><b class="' + (r.px5 < 0 ? 'dn' : '') + '">' + sg(r.px5) + '</b></div></div>' +
    (r.sc != null ? '<div class="sc">참고: 밸류노트 점수 <b>' + r.sc + '</b> · <button type="button" data-sc>이 점수는 무엇인가요?</button><p hidden>회사의 체력(품질)과 주가 수준을 합쳐 0~100으로 매긴 밸류노트의 참고 점수입니다. 위의 배당 등급(S·A·B)과는 따로 계산하며, 점수가 높다고 주가가 오른다는 뜻은 아닙니다.</p></div>' : '') +
    '<a class="go" href="/c/' + r.k + '" data-ev="row-go">' + esc(r.n) + ' 자세히 보기 →</a></div>'; }
function list(){ var a = D.filter(function(r){ return (ST.m === 'ALL' || r.m === ST.m || (ST.m === 'CN' && r.m === 'HK')) && (!ST.p4 || r.pass >= 4); });
  var k = ST.sort; a.sort(function(x, y){ if(k === 'pass' && y.pass !== x.pass) return y.pass - x.pass; if(k === 'pass') return (y.yld||0) - (x.yld||0); return (y[k] == null ? -1e9 : y[k]) - (x[k] == null ? -1e9 : x[k]); }); return a; }
function draw(){ var a = list(), h = '<div class="hd"><span>회사</span><span>배당률</span><span>5년 배당</span><span>등급</span></div>';
  a.slice(0, ST.n).forEach(function(r){ h += '<div class="r" data-k="' + r.k + '"><span class="nm"><b>' + esc(r.n) + '</b><small class="c-' + r.m + '">' + CN[r.m] + '</small></span><span class="v num">' + f1(r.yld) + '%</span><span class="v num ' + (r.g5 < 0 ? 'dn' : '') + '">' + sg(r.g5) + '</span><span>' + badge(r) + '</span></div>' + (ST.open === r.k ? detail(r) : ''); });
  if(!a.length) h += '<div class="r" style="display:block;color:var(--muted);cursor:default">조건에 맞는 회사가 없습니다.</div>';
  if(a.length > ST.n) h += '<button class="more" type="button" id="more">더 보기 (' + (a.length - ST.n) + '개 남음)</button>';
  $('#dt').innerHTML = h; $('#dt-note').textContent = '배당을 주는 회사 ' + a.length + '개 · 5년 배당은 해마다 평균 증가율 · 등급은 기준 5개 가운데 통과한 개수(S 5개 · A 4개 · B 3개) · 회사를 누르면 10년 배당 기록이 펼쳐집니다'; }
function calc(){ var v = Math.max(0, parseFloat($('#amt').value) || 0) * 1e4; var T = [['한국',.154],['미국',.15],['일본',.15315],['중국',.144],['홍콩',.154]];
  $('#calc-o').innerHTML = T.map(function(t){ return '<div class="o"><span>' + t[0] + ' 주식<small>세금 ' + Math.round(v*t[1]).toLocaleString('ko-KR') + '원</small></span><b class="num">' + Math.round(v*(1-t[1])).toLocaleString('ko-KR') + '원</b></div>'; }).join(''); }
$('#amt').addEventListener('input', function(){ calc(); hit('calc'); }); calc();
$('#flt').addEventListener('click', function(e){ var b = e.target.closest('button'); if(!b) return; ST.m = b.getAttribute('data-m'); ST.n = 30; ST.open = null; [].forEach.call(this.children, function(c){ c.classList.toggle('on', c === b); }); draw(); hit('flt-' + ST.m); });
$('#tg4').addEventListener('click', function(){ ST.p4 = !ST.p4; ST.n = 30; this.classList.toggle('on', ST.p4); draw(); hit('p4'); });
$('#sort').addEventListener('change', function(){ ST.sort = this.value; ST.n = 30; draw(); hit('sort-' + ST.sort); });
$('#dt').addEventListener('click', function(e){ if(e.target.closest('#more')){ ST.n += 30; draw(); hit('more'); return; }
  var s = e.target.closest('[data-sc]'); if(s){ var p = s.parentNode.querySelector('p'); p.hidden = !p.hidden; hit('score-q'); return; }
  if(e.target.closest('.dd')) return; var r = e.target.closest('.r[data-k]'); if(!r) return; var k = r.getAttribute('data-k'); ST.open = ST.open === k ? null : k; draw(); hit('row-open'); });
fetch('/c/div-screen.json').then(function(r){ return r.json(); }).then(function(j){
  var all = 0; Object.keys(j.c).forEach(function(k){ var r = j.c[k]; if(r.err) return; all++; r.k = k; r.pass = okOf(r).reduce(function(a, b){ return a + b; }, 0); if(r.yld > 0 && r.yld < 25 && r.ttm > 0) D.push(r); });
  var p4 = D.filter(function(r){ return r.pass === 5; }).length;
  $('#h-n').textContent = p4; $('#h-all2').textContent = all; $('#h-all').textContent = all + '개'; $('#h-p4').textContent = p4 + '개'; $('#h-asof').textContent = String(j.built || '').slice(5).replace('-', '/');
  var by = {}; D.forEach(function(r){ by[r.k] = r; }); $('#pk').innerHTML = PICK.filter(function(k){ return by[k]; }).map(function(k){ return pickHtml(by[k]); }).join('');
  draw();
}).catch(function(){ $('#dt').innerHTML = '<div class="r" style="display:block;color:var(--muted)">자료를 불러오지 못했습니다. 잠시 뒤 다시 열어 주세요.</div>'; });
