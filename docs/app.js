// 今週は給油の買い時？：県の切り替え・燃料タブ・推移グラフ・全国表の並べ替え・近くのスタンド地図
(function(){
const $ = id => document.getElementById(id);
const ROOT = (document.querySelector('link[rel=stylesheet]').getAttribute('href').match(/^(\.\.\/)*/)||[''])[0];
const FN = {regular:'レギュラー', premium:'ハイオク', diesel:'軽油', kerosene:'灯油（店頭）'};
let L = null, hist = {}, pref = window.PREF || null, fuel = 'regular', range = 52;
const stars = s => '★'.repeat(s) + '☆'.repeat(5-s);
const sign = v => v==null ? '—' : Math.abs(v)<0.05 ? '±0円' : (v>0?'+':'−') + Math.abs(v).toFixed(1) + '円';
const yen = (v,f) => v==null ? '—' : f==='kerosene' ? Math.round(v).toLocaleString() : v.toFixed(1);
const md = s => { const d = new Date(s+'T00:00'); return (d.getMonth()+1)+'/'+d.getDate(); };
const ymd = s => { const d = new Date(s+'T00:00'); return d.getFullYear()+'/'+(d.getMonth()+1)+'/'+d.getDate(); };
const slugOf = n => (L.prefs.find(p=>p[0]===n)||[])[2] || 'zenkoku';
const fullOf = n => (L.prefs.find(p=>p[0]===n)||[])[1] || n;

async function load(){
  L = await fetch(ROOT+'data/latest.json').then(r=>r.json());
  if(!pref){ pref = localStorage.getItem('kyuyu-pref') || ($('card') && $('card').dataset.pref) || '東京'; }
  const sel = $('pref-sel');
  if(sel){
    sel.value = pref;
    sel.addEventListener('change', () => {
      if(window.PREF){ location.href = ROOT + 'p/' + slugOf(sel.value) + '/'; return; }
      setPref(sel.value);
    });
  }
  if($('geo-btn')) $('geo-btn').addEventListener('click', geoPref);
  document.querySelectorAll('#fuel-tabs button').forEach(b => b.addEventListener('click', () => { fuel = b.dataset.f; tabs('#fuel-tabs', 'f', fuel); render(); }));
  document.querySelectorAll('#range-tabs button').forEach(b => b.addEventListener('click', () => { range = +b.dataset.r; tabs('#range-tabs', 'r', b.dataset.r); chart(); }));
  document.querySelectorAll('#all-tabs button').forEach(b => b.addEventListener('click', () => { allFuel = b.dataset.f; tabs('#all-tabs', 'f', allFuel); allTable(); }));
  document.querySelectorAll('#all-table th[data-k]').forEach(th => th.addEventListener('click', () => { const k = th.dataset.k; sortDir = (sortKey===k) ? -sortDir : (k==='i'?1:(k==='s'?-1:1)); sortKey = k; allTable(); }));
  if($('map-btn')) $('map-btn').addEventListener('click', showMap);
  setPref(pref, true);
}
function tabs(sel, attr, v){ document.querySelectorAll(sel+' button').forEach(b => b.classList.toggle('on', b.dataset[attr]===String(v))); }
async function setPref(n, first){
  pref = n;
  if(!window.PREF) localStorage.setItem('kyuyu-pref', n);
  if($('c-name')) $('c-name').textContent = fullOf(n);
  if(!hist[n]) hist[n] = await fetch(ROOT+'data/p/'+slugOf(n)+'.json').then(r=>r.json());
  render(); allTable();
}
function render(){
  const r = L.fuels[fuel][pref]; if(!r || !$('c-verdict')) return;
  const v = $('c-verdict'); v.className = 'verdict s'+r.s;
  v.querySelector('.stars').textContent = stars(r.s);
  $('c-label').textContent = L.label[r.s];
  $('c-fuel').textContent = FN[fuel];
  $('c-price').textContent = yen(r.p, fuel);
  $('c-unit').textContent = L.unit[fuel];
  $('c-d').textContent = sign(r.d); $('c-d4').textContent = sign(r.d4); $('c-nd').textContent = sign(r.nd);
  $('c-why').textContent = 'この1年（'+md(r.since)+'〜）の'+r.n+'週のうち、今より高かった週が'+Math.round(r.share*100)+'%。最安'+yen(r.lo,fuel)+'円・最高'+yen(r.hi,fuel)+'円。';
  chart();
}

// ---- 推移グラフ（県＝実線、全国＝点線。なぞると値） ----
function chart(){
  const box = $('chart'), h = hist[pref]; if(!box || !h) return;
  const all = h.dates.length, from = range ? Math.max(0, all-range) : 0;
  const ds = h.dates.slice(from), a = h.fuels[fuel].slice(from), n = h.nat[fuel].slice(from);
  const showNat = pref !== '全国';
  const vals = a.concat(showNat?n:[]).filter(v=>v!=null);
  if(!vals.length){ box.innerHTML = '<p class="small">データがありません</p>'; return; }
  let lo = Math.min(...vals), hi = Math.max(...vals);
  const pad = Math.max(1, (hi-lo)*0.12); lo = Math.floor(lo-pad); hi = Math.ceil(hi+pad);
  const W = 720, Ht = 260, Lm = 46, Rm = 70, T = 14, B = 28, pw = W-Lm-Rm, ph = Ht-T-B;
  const x = i => Lm + (ds.length<2 ? 0 : i*pw/(ds.length-1));
  const y = v => T + (hi-v)/(hi-lo)*ph;
  const step = niceStep((hi-lo)/4);
  let g = '';
  for(let v=Math.ceil(lo/step)*step; v<=hi; v+=step) g += `<line x1="${Lm}" x2="${W-Rm}" y1="${y(v)}" y2="${y(v)}" stroke="#e3e8e6"/><text x="${Lm-6}" y="${y(v)+4}" text-anchor="end" font-size="11" fill="#5d6966">${fuel==='kerosene'?Math.round(v).toLocaleString():v}</text>`;
  // 年や月の目盛り
  const years = ds.length > 120;
  let lastLab = '';
  ds.forEach((d,i) => {
    const lab = years ? d.slice(0,4) : d.slice(0,7);
    if(lab !== lastLab && (years || +d.slice(5,7)%3===1)){
      if(lastLab) g += `<line x1="${x(i)}" x2="${x(i)}" y1="${T+ph}" y2="${T+ph+4}" stroke="#9aa5a2"/><text x="${x(i)}" y="${Ht-8}" text-anchor="middle" font-size="11" fill="#5d6966">${years?lab:(+d.slice(5,7))+'月'}</text>`;
      lastLab = lab;
    }
  });
  // 税が変わった週
  ((h.tax||{})[fuel==='diesel'?'diesel':(fuel==='kerosene'?'none':fuel)]||[]).forEach(t => {
    const i = ds.indexOf(t); if(i<=0) return;
    g += `<line x1="${x(i)}" x2="${x(i)}" y1="${T}" y2="${T+ph}" stroke="#9aa5a2" stroke-dasharray="2 3"/><text x="${x(i)+4}" y="${T+10}" font-size="10" fill="#5d6966">税が変わった週</text>`;
  });
  const path = arr => { let s='', pen=false; arr.forEach((v,i)=>{ if(v==null){pen=false;return;} s += (pen?'L':'M')+x(i).toFixed(1)+','+y(v).toFixed(1); pen=true; }); return s; };
  const lastI = a.length-1;
  let lines = '';
  if(showNat) lines += `<path d="${path(n)}" fill="none" stroke="#8b9592" stroke-width="2" stroke-dasharray="5 4"/>`;
  lines += `<path d="${path(a)}" fill="none" stroke="#0f6b5c" stroke-width="2" stroke-linejoin="round"/>`;
  // 線の右端に名前（重なるときはずらす）
  let ya = y(a[lastI]), yn = showNat && n[lastI]!=null ? y(n[lastI]) : null;
  if(yn!=null && Math.abs(ya-yn) < 14){ if(ya<=yn){ ya-=7; yn+=7; } else { ya+=7; yn-=7; } }
  lines += `<circle cx="${x(lastI)}" cy="${y(a[lastI])}" r="4" fill="#0f6b5c" stroke="#fff" stroke-width="2"/><text x="${x(lastI)+8}" y="${ya+4}" font-size="12" fill="#1c2321" font-weight="700">${fullOf(pref).replace(/[都府県]$/,'')} ${yen(a[lastI],fuel)}</text>`;
  if(yn!=null) lines += `<text x="${x(lastI)+8}" y="${yn+4}" font-size="11" fill="#5d6966">全国 ${yen(n[lastI],fuel)}</text>`;
  box.innerHTML = `<svg viewBox="0 0 ${W} ${Ht}" role="img" aria-label="${fullOf(pref)}の${FN[fuel]}の価格の推移">${g}${lines}<line id="cx" y1="${T}" y2="${T+ph}" stroke="#1c2321" stroke-width="1" opacity="0"/><circle id="cd" r="4" fill="#0f6b5c" stroke="#fff" stroke-width="2" opacity="0"/><rect x="${Lm}" y="${T}" width="${pw}" height="${ph}" fill="transparent" id="hit"/></svg><div class="tip" id="tip"></div>`
    + (showNat ? `<div class="legend"><span><i></i>${fullOf(pref)}</span><span><i class="nat"></i>全国平均</span><span>単位：${L.unit[fuel]}</span></div>` : `<div class="legend"><span>単位：${L.unit[fuel]}</span></div>`);
  const svg = box.querySelector('svg'), tip = $('tip'), cx = svg.querySelector('#cx'), cd = svg.querySelector('#cd');
  const move = ev => {
    const pt = svg.getBoundingClientRect(), sx = (ev.touches?ev.touches[0].clientX:ev.clientX) - pt.left;
    const vx = sx * W / pt.width; let i = Math.round((vx-Lm)/pw*(ds.length-1)); i = Math.max(0, Math.min(ds.length-1, i));
    if(a[i]==null) return;
    cx.setAttribute('x1', x(i)); cx.setAttribute('x2', x(i)); cx.setAttribute('opacity', .35);
    cd.setAttribute('cx', x(i)); cd.setAttribute('cy', y(a[i])); cd.setAttribute('opacity', 1);
    tip.innerHTML = ymd(ds[i]) + '<br>' + fullOf(pref) + ' ' + yen(a[i],fuel) + '円' + (showNat && n[i]!=null ? '<br>全国 ' + yen(n[i],fuel) + '円' : '');
    tip.style.left = (x(i)*pt.width/W) + 'px'; tip.style.top = (y(a[i])*pt.height/Ht) + 'px'; tip.style.opacity = 1;
  };
  const hit = svg.querySelector('#hit');
  hit.addEventListener('mousemove', move); hit.addEventListener('touchmove', move, {passive:true}); hit.addEventListener('touchstart', move, {passive:true});
  hit.addEventListener('mouseleave', () => { tip.style.opacity = 0; cx.setAttribute('opacity', 0); cd.setAttribute('opacity', 0); });
}
function niceStep(raw){ const p = Math.pow(10, Math.floor(Math.log10(raw||1))), m = raw/p; return (m<1.5?1:m<3?2:m<7?5:10)*p; }

// ---- 全国の表 ----
let allFuel = 'regular', sortKey = 'i', sortDir = 1;
function allTable(){
  const tb = document.querySelector('#all-table tbody'); if(!tb || !L) return;
  const rows = L.prefs.map((p,i) => ({i, n:p[0], f:p[1], s:p[2], r:L.fuels[allFuel][p[0]]})).filter(o=>o.r);
  const key = o => sortKey==='i' ? o.i : (o.r[sortKey] ?? 0);
  rows.sort((A,B) => (key(A)-key(B))*sortDir || A.i-B.i);
  tb.innerHTML = rows.map(o => `<tr${o.n===pref?' class="me"':''}><th><a href="${ROOT}p/${o.s}/">${o.f}</a></th><td class="num">${yen(o.r.p,allFuel)}</td><td class="st">${stars(o.r.s)}</td><td>${sign(o.r.d)}</td><td>${sign(o.r.nd)}</td></tr>`).join('');
  const th = document.querySelector('#all-table th[data-k="p"]'); if(th) th.textContent = '価格（' + L.unit[allFuel] + '）';
}

// ---- 現在地から都道府県 ----
function geoPref(){
  if(!navigator.geolocation) return;
  navigator.geolocation.getCurrentPosition(pos => {
    const {latitude:la, longitude:lo} = pos.coords;
    let best = null, bd = 1e9;
    L.prefs.forEach(p => { const d = (p[3]-la)**2 + ((p[4]-lo)*Math.cos(la*Math.PI/180))**2; if(d<bd){bd=d; best=p;} });
    if(best){ if($('pref-sel')) $('pref-sel').value = best[0]; setPref(best[0]); }
  }, () => { if($('loc-note')) $('loc-note').insertAdjacentHTML('beforeend', ' <span>（現在地を使えませんでした）</span>'); });
}

// ---- 近くのスタンド（OpenStreetMap。押したときだけ読み込む） ----
function loadLeaflet(){
  return new Promise((ok, ng) => {
    if(!document.querySelector('link[href*="leaflet.css"]')){ const c = document.createElement('link'); c.rel = 'stylesheet'; c.href = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css'; document.head.appendChild(c); }
    if(window.L && window.L.map) return ok();
    const s = document.createElement('script'); s.src = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js'; s.onload = ok; s.onerror = ng; document.head.appendChild(s);
  });
}
function showMap(){
  const btn = $('map-btn'), msg = $('map-msg');
  btn.disabled = true; msg.textContent = '現在地を確かめています…';
  const go = (la, lo, note) => {
    msg.textContent = (note||'') + 'スタンドを探しています…';
    // 0.5度ごとのファイル（OpenStreetMap から作ったもの）を、現在地のまわり9つ読む
    const keys = [];
    for(const da of [-0.5,0,0.5]) for(const dl of [-0.5,0,0.5]) keys.push((Math.floor((la+da)*2)/2).toFixed(1)+'_'+(Math.floor((lo+dl)*2)/2).toFixed(1));
    const tiles = Promise.all(keys.map(k => fetch(ROOT+'data/st/'+k+'.json').then(r => r.ok ? r.json() : []).catch(() => [])))
      .then(ts => ({elements: [].concat(...ts).map(s => ({lat:s[0], lon:s[1], tags:{name:s[2], brand:s[3], self_service: s[4]===1?'yes':s[4]===0?'no':undefined, opening_hours: s[5]?'24/7':undefined}}))}));
    Promise.all([loadLeaflet(), tiles])
    .then(([, j]) => {
      j.elements = j.elements.filter(e => Math.hypot((e.lat-la)*111, (e.lon-lo)*111*Math.cos(la*Math.PI/180)) <= 5);
      const area = $('map-area'); area.hidden = false;
      if(window._kmap) window._kmap.remove();
      const m = window._kmap = window.L.map(area).setView([la, lo], 14);
      window.L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom:19, attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).addTo(m);
      window.L.circleMarker([la, lo], {radius:7, color:'#fff', weight:2, fillColor:'#d9480f', fillOpacity:1}).addTo(m).bindPopup('現在地');
      const items = (j.elements||[]).map(e => {
        const t = e.tags||{}, p = e.lat!=null ? [e.lat, e.lon] : [e.center.lat, e.center.lon];
        const d = Math.hypot((p[0]-la)*111, (p[1]-lo)*111*Math.cos(la*Math.PI/180));
        return {p, d, name: t.name || t['name:ja'] || t.brand || 'ガソリンスタンド', brand: t.brand || t.operator || '', self: t.self_service==='yes' ? 'セルフ' : t.self_service==='no' ? 'フル' : '', h: t.opening_hours==='24/7' ? '24時間' : ''};
      }).sort((A,B)=>A.d-B.d);
      items.forEach(o => window.L.marker(o.p).addTo(m).bindPopup(`<b>${esc(o.name)}</b><br>${esc(o.brand)} ${o.self} ${o.h}<br>約${o.d.toFixed(1)}km`));
      $('map-list').innerHTML = items.slice(0,30).map(o => `<li>${esc(o.name)}${o.brand && o.brand!==o.name ? ' <span class="tag">'+esc(o.brand)+'</span>' : ''}${o.self ? ' <span class="tag'+(o.self==='セルフ'?' self':'')+'">'+o.self+'</span>' : ''}${o.h ? ' <span class="tag">'+o.h+'</span>' : ''} <span class="small">約${o.d.toFixed(1)}km</span></li>`).join('');
      msg.textContent = items.length ? `近くの${items.length}か所（近い順）。価格は表示していません。` : '近くにスタンドの登録が見つかりませんでした。';
      btn.disabled = false; btn.textContent = 'もう一度探す';
    }).catch(() => { msg.textContent = '地図を読み込めませんでした。少し待ってからもう一度押してください。'; btn.disabled = false; });
  };
  const fallback = () => { const p = L.prefs.find(p=>p[0]===pref) || L.prefs[12]; go(p[3], p[4], '現在地が使えないので' + p[1] + 'の県庁あたりを表示します。'); };
  if(navigator.geolocation) navigator.geolocation.getCurrentPosition(pos => go(pos.coords.latitude, pos.coords.longitude), fallback, {timeout:10000, maximumAge:600000});
  else fallback();
}
function esc(s){ return String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }

load();
})();
