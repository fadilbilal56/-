'use strict';
(() => {
  const $ = s => document.querySelector(s);
  const SUIT = { S: '♠', H: '♥', D: '♦', C: '♣' };
  const SUIT_NAME = { S: 'سبيت', H: 'هارت', D: 'ديمن', C: 'شريا' };
  const RANK = { 11: 'J', 12: 'Q', 13: 'K', 14: 'A' };
  const PHRASES = ['يلا يا زول 😄', 'أكلة سمحة 👏', 'ركّز معاي!', 'شيل بالحكم 💪', 'هههه 😂', 'الله يعينك 🙏', 'دي عليك 😎'];

  const store = {
    get id() { let v = localStorage.wq_id; if (!v) { v = Math.random().toString(36).slice(2) + Date.now().toString(36); localStorage.wq_id = v; } return v; },
    get name() { return localStorage.wq_name || ''; }, set name(v) { localStorage.wq_name = v; },
    get room() { return sessionStorage.wq_room || ''; }, set room(v) { v ? sessionStorage.wq_room = v : sessionStorage.removeItem('wq_room'); }
  };

  let ws, S = null, pending = null, lastPhase = null, lastTrickKey = '', shownResult = 0;

  // ===== الاتصال =====
  function connect() {
    const proto = location.protocol === 'https:' ? 'wss' : 'ws';
    ws = new WebSocket(`${proto}://${location.host}`);
    ws.onopen = () => {
      ws.send(JSON.stringify({ t: 'hello', id: store.id }));
      if (pending) { send(pending); pending = null; }
      else if (store.room) send({ t: 'join', code: store.room, name: store.name });
    };
    ws.onmessage = e => {
      const m = JSON.parse(e.data);
      if (m.t === 'state') onState(m);
      else if (m.t === 'error') { toast(m.msg); if (m.msg.includes('ما موجودة')) { store.room = ''; show('home'); } }
      else if (m.t === 'chat') bubble(m.seat, m.text);
    };
    ws.onclose = () => setTimeout(connect, 1500);
  }
  function send(m) {
    if (ws && ws.readyState === 1) ws.send(JSON.stringify({ name: store.name, ...m }));
    else pending = m;
  }

  // ===== أدوات =====
  function show(id) { document.querySelectorAll('.screen').forEach(s => s.classList.toggle('active', s.id === id)); }
  let tt;
  function toast(t) { const el = $('#toast'); el.textContent = t; el.classList.add('show'); clearTimeout(tt); tt = setTimeout(() => el.classList.remove('show'), 2200); }
  const rel = seat => (seat - S.you + 4) % 4;
  const myTeam = () => S.you % 2;
  const pname = s => (S.players[s] && S.players[s].name) || '...';
  const isRed = c => c[0] === 'H' || c[0] === 'D';
  function cardEl(c, cls = '') {
    const r = parseInt(c.slice(1), 10), rk = RANK[r] || r, face = r > 10;
    const el = document.createElement('div');
    el.className = `card ${isRed(c) ? 'red' : ''} ${face ? 'face' : ''} ${cls}`;
    el.innerHTML = `<div class="tl">${rk}<small>${SUIT[c[0]]}</small></div><div class="ct">${face ? rk + SUIT[c[0]] : SUIT[c[0]]}</div>`;
    el.dataset.c = c;
    return el;
  }
  const suitHtml = s => `<span class="suit ${s === 'H' || s === 'D' ? 'sred' : ''}">${SUIT[s]}</span> ${SUIT_NAME[s]}`;
  const vibrate = ms => navigator.vibrate && navigator.vibrate(ms);
  function inviteLink() { return `${location.origin}/r/${S.room.code}`; }

  // ===== استقبال الحالة =====
  function onState(m) {
    S = m;
    store.room = m.room.code;
    const g = m.game;
    if (g.phase === 'lobby') { renderLobby(); show('lobby'); }
    else { renderTable(); show('table'); }
    if (g.turn === m.you && lastPhase !== null && ['bidding', 'trump', 'playing'].includes(g.phase)) vibrate(30);
    lastPhase = g.phase;
  }

  // ===== الانتظار =====
  function renderLobby() {
    $('#lobbyCode').textContent = S.room.code;
    $('#linkBox').textContent = inviteLink();
    const isHost = S.room.hostSeat === S.you;
    const box = $('#seats'); box.innerHTML = '';
    // ترتيب العرض: أنا وشريكي فوق بعض
    [0, 1, 2, 3].forEach(seat => {
      const p = S.players[seat];
      const d = document.createElement('div');
      d.className = `seat team${seat % 2} ${seat === S.you ? 'me' : ''}`;
      const teamLbl = seat % 2 === myTeam() ? 'فريقنا' : 'الفريق التاني';
      if (p) {
        d.innerHTML = `<div class="nm">${esc(p.name)} ${p.bot ? '🤖' : ''}${seat === S.you ? ' (إنت)' : ''}</div><div class="tg">${teamLbl}${seat === S.room.hostSeat ? ' · صاحب الطاولة' : ''}${!p.online ? ' · غايب' : ''}</div>`;
        if (p.bot && isHost) { const b = mini('شيل الكمبيوتر', () => send({ t: 'bot', seat })); d.appendChild(b); }
      } else {
        d.innerHTML = `<div class="tg">${teamLbl}</div><div class="nm" style="color:var(--muted)">مقعد فاضي</div>`;
        d.appendChild(mini('اقعد هنا', () => send({ t: 'sit', seat })));
        if (isHost) d.appendChild(mini('+ كمبيوتر', () => send({ t: 'bot', seat })));
      }
      box.appendChild(d);
    });
    const empty = S.players.filter(p => !p).length;
    $('#startBtn').classList.toggle('hidden', !isHost || S.room.isPublic);
    $('#lobbyHint').textContent = S.room.isPublic
      ? `بندوّر ليك على لاعبين... (${4 - empty}/4) اللعب بيبدأ براهو لما تكتمل الطاولة`
      : isHost ? (empty ? `المقاعد الفاضية (${empty}) بيقعد فيها الكمبيوتر لو بدأت هسي` : 'الطاولة كاملة، يلا ابدأ!')
        : 'مستنين صاحب الطاولة يبدأ اللعب...';
  }
  function mini(t, fn) { const b = document.createElement('button'); b.className = 'mini'; b.textContent = t; b.onclick = fn; return b; }
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  // ===== الطاولة =====
  function renderTable() {
    const g = S.game, mt = myTeam();
    $('#sc0').textContent = g.scores[mt];
    $('#sc1').textContent = g.scores[1 - mt];
    $('#target').textContent = '/' + g.rules.target;

    // العقد
    const c = $('#contract');
    if (g.bidder >= 0 && g.highBid) {
      const tt = g.tricksWon;
      const bt = g.bidder % 2;
      const teamT = tt[bt] + tt[bt + 2];
      c.innerHTML = `<b>${esc(pname(g.bidder))}</b> طلب <b>${g.highBid}</b>${g.trump ? ' · البوهية ' + suitHtml(g.trump) : ''}${g.phase === 'playing' ? ` · أكلوا <b>${teamT}</b>` : ''}`;
    } else c.textContent = g.phase === 'bidding' ? `الجولة ${g.round} · المزايدة` : '';

    // اللاعبين
    for (let s = 0; s < 4; s++) {
      const el = $('#p' + rel(s)), p = S.players[s] || {};
      const bid = g.bids[s];
      const team = s % 2;
      const tricks = g.tricksWon[s];
      let info = '';
      if (g.phase === 'bidding' || g.phase === 'trump') info = bid === null ? '' : bid === 0 ? '<span>باس</span>' : `<span class="badge">${bid}</span>`;
      else info = `<span>🂠 ${tricks}</span>${s === g.bidder ? `<span class="badge">${g.highBid}</span>` : ''}`;
      const bubbleOld = el.querySelector('.bubble');
      el.className = `player p${rel(s)} team${team} ${g.turn === s ? 'turn' : ''}`;
      el.innerHTML = `<div class="av">${esc((p.name || '?').trim().charAt(0))}${p.online === false ? '<span class="off"></span>' : ''}</div>
        <div class="nm">${esc(p.name || '')}${p.bot ? ' 🤖' : ''}${s === g.dealer ? ' 🃏' : ''}</div><div class="info">${info}</div>`;
      if (bubbleOld) el.appendChild(bubbleOld);
    }

    renderTrick();
    renderAction();
    renderHand();
    renderCenter();
    if (g.phase === 'roundEnd' || g.phase === 'gameEnd') showResult();
    else if (!$('#modal').classList.contains('hidden') && $('#sheet').dataset.kind === 'result') closeModal();
  }

  function renderTrick() {
    const g = S.game, box = $('#trick');
    const key = JSON.stringify(g.trick);
    if (key === lastTrickKey) return;
    lastTrickKey = key;
    box.innerHTML = '';
    const cw = parseFloat(getComputedStyle($('.card') || document.body).width) || 60;
    const pos = { 0: [0, 0.55], 1: [0.75, 0], 2: [0, -0.55], 3: [-0.75, 0] };
    const winner = g.trick.length === 4 ? winnerOf(g.trick, g.trump) : -1;
    g.trick.forEach((t, i) => {
      const r = rel(t.seat);
      const el = cardEl(t.card, t.seat === winner ? 'w' : '');
      const [dx, dy] = pos[r];
      const rot = (r - 1.5) * 6;
      el.style.transform = `translate(calc(-50% + ${dx * cw * 1.3}px), calc(-50% + ${dy * cw * 1.6}px)) rotate(${rot}deg)`;
      el.style.zIndex = i + 1;
      box.appendChild(el);
    });
  }
  function winnerOf(trick, trump) {
    const led = trick[0].card[0]; let best = trick[0];
    const rk = c => parseInt(c.slice(1), 10);
    for (const t of trick.slice(1)) {
      const bs = best.card[0], ts = t.card[0];
      if (ts === bs) { if (rk(t.card) > rk(best.card)) best = t; }
      else if (ts === trump) best = t;
      else if (bs !== trump && bs !== led && ts === led) best = t;
    }
    return best.seat;
  }

  function renderCenter() {
    const g = S.game, el = $('#centerMsg');
    let t = '';
    if (g.phase === 'bidding' && g.turn !== S.you) t = `${esc(pname(g.turn))} بيفكر في الطلب...`;
    else if (g.phase === 'trump' && g.turn !== S.you) t = `${esc(pname(g.turn))} بيختار البوهية...`;
    else if (g.phase === 'playing' && g.trick.length === 0 && g.turn >= 0) t = g.turn === S.you ? 'دورك تنزل' : '';
    el.innerHTML = t;
  }

  function renderAction() {
    const g = S.game, box = $('#action');
    box.innerHTML = '';
    if (g.turn !== S.you) return;
    if (g.phase === 'bidding') {
      const p = document.createElement('div'); p.className = 'panel';
      p.innerHTML = `<p>${g.highBid ? `أعلى طلب ${g.highBid} (${esc(pname(g.bidder))})، ` : ''}كم أكلة بتطلب؟</p>`;
      const row = document.createElement('div'); row.className = 'bids';
      g.legalBids.forEach(b => { const x = document.createElement('button'); x.className = 'btn'; x.textContent = b; x.onclick = () => send({ t: 'bid', v: b }); row.appendChild(x); });
      const ps = document.createElement('button'); ps.className = 'btn pass'; ps.textContent = 'باس'; ps.onclick = () => send({ t: 'bid', v: 0 });
      row.appendChild(ps); p.appendChild(row); box.appendChild(p);
    } else if (g.phase === 'trump') {
      const p = document.createElement('div'); p.className = 'panel';
      p.innerHTML = `<p>إنت طلبت ${g.highBid}، اختار البوهية (الحكم)</p>`;
      const row = document.createElement('div'); row.className = 'suits';
      ['S', 'H', 'C', 'D'].forEach(s => {
        const x = document.createElement('button'); x.className = 'btn ' + (s === 'H' || s === 'D' ? 'sred' : 'sblack');
        const n = g.hand.filter(c => c[0] === s).length;
        x.innerHTML = `${SUIT[s]}<small>${SUIT_NAME[s]} (${n})</small>`; x.onclick = () => send({ t: 'trump', s });
        row.appendChild(x);
      });
      p.appendChild(row); box.appendChild(p);
    }
  }

  function renderHand() {
    const g = S.game, box = $('#hand');
    box.innerHTML = '';
    const playing = g.phase === 'playing' && g.turn === S.you;
    box.classList.toggle('wait', !playing);
    g.hand.forEach(c => {
      const ok = playing && g.legalCards.includes(c);
      const el = cardEl(c, `${playing ? (ok ? 'ok' : 'no') : ''} ${g.trump && c[0] === g.trump ? 'trumpc' : ''}`);
      if (ok) el.onclick = () => { send({ t: 'play', c }); el.style.visibility = 'hidden'; vibrate(15); };
      box.appendChild(el);
    });
  }

  // ===== النتيجة =====
  function showResult() {
    const g = S.game, r = g.roundResult;
    const key = g.round + g.phase;
    if (shownResult === key) return;
    shownResult = key;
    const mt = myTeam(), bt = r.bidder % 2, mine = bt === mt;
    let html = '<div class="res">';
    if (g.phase === 'gameEnd') {
      const won = g.winner === mt;
      html += `<h2>${won ? '🏆 مبروك! فزتوا' : 'المرة الجاية إن شاء الله'}</h2><div class="big ${won ? 'good' : 'bad'}">${num(g.scores[mt])} : ${num(g.scores[1 - mt])}</div>`;
    } else {
      html += `<h2>نهاية الجولة ${g.round}</h2>`;
    }
    html += `<p>${esc(pname(r.bidder))} (${mine ? 'فريقنا' : 'الفريق التاني'}) طلب <b>${r.bid}</b> ${suitHtml(r.trump)} وجاب <b>${r.teamTricks[bt]}</b> — <b class="${r.made === mine ? 'good' : 'bad'}">${r.made ? 'نجح الطلب ✔' : 'وقع الطلب ✘'}</b></p>
      <table><tr><th></th><th>نحنا</th><th>هم</th></tr>
      <tr><td>الأكلات</td><td>${r.teamTricks[mt]}</td><td>${r.teamTricks[1 - mt]}</td></tr>
      <tr><td>نقاط الجولة</td><td class="${r.delta[mt] < 0 ? 'bad' : 'good'}">${fmt(r.delta[mt])}</td><td class="${r.delta[1 - mt] < 0 ? 'bad' : 'good'}">${fmt(r.delta[1 - mt])}</td></tr>
      <tr><td><b>المجموع</b></td><td><b>${num(g.scores[mt])}</b></td><td><b>${num(g.scores[1 - mt])}</b></td></tr></table></div>`;
    const isHost = S.room.hostSeat === S.you;
    if (g.phase === 'roundEnd') html += `<button class="btn primary" id="nextBtn">الجولة الجاية ▶</button>`;
    else if (isHost) html += `<button class="btn primary" id="nextBtn">جيم جديد 🔄</button>`;
    else html += `<p class="hint">مستنين صاحب الطاولة يبدأ جيم جديد</p>`;
    html += `<button class="btn" id="closeRes">شوف الطاولة</button>`;
    openModal(html, 'result');
    const nb = $('#nextBtn'); if (nb) nb.onclick = () => { send({ t: 'next' }); closeModal(); };
    $('#closeRes').onclick = closeModal;
    if (g.phase === 'gameEnd' && g.winner === mt) vibrate([60, 60, 120]);
  }
  const fmt = n => `<span class="num">${(n > 0 ? '+' : '') + n}</span>`;
  const num = n => `<span class="num">${n}</span>`;

  function openModal(html, kind = '') { $('#sheet').innerHTML = html; $('#sheet').dataset.kind = kind; $('#modal').classList.remove('hidden'); }
  function closeModal() { $('#modal').classList.add('hidden'); }
  $('#modal').addEventListener('click', e => { if (e.target.id === 'modal') closeModal(); });

  function rulesHtml() {
    return `<h2>📖 قوانين ويست قدالة</h2>
    <h3>اللاعبين</h3><ul><li>أربعة لاعبين، كل اتنين قاعدين قصاد بعض فريق واحد.</li><li>الكوتشينة 52 ورقة، كل لاعب بياخد 13 ورقة.</li></ul>
    <h3>المزايدة (الطلب)</h3><ul><li>كل لاعب بدوره يا يطلب عدد أكلات (من 7 لحدي 13) أعلى من الطلب الفات، يا يقول باس.</li>
    <li>الزول القال باس بيطلع من المزايدة. آخر زول فاضل بطلبه هو اللي بياخد الطلب.</li><li>لو الكل قال باس الورق بيتوزع من جديد. طلب 13 اسمه <b>كبوت</b>.</li></ul>
    <h3>البوهية (الحكم)</h3><ul><li>صاحب الطلب بيختار البوهية، وهو اللي بيبدأ اللعب.</li></ul>
    <h3>اللعب</h3><ul><li>لازم تنزل من نفس لون الورقة الأولى لو عندك.</li><li>لو ما عندك، تقدر تقطع بالبوهية أو ترمي أي ورقة.</li>
    <li>الأكلة لأعلى بوهية، ولو ما في بوهية لأعلى ورقة من اللون الأول. صاحب الأكلة بيبدأ التانية.</li></ul>
    <h3>الحساب</h3><ul><li>لو فريق الطلب جاب طلبه أو أكتر: بياخد عدد الأكلات الجابها.</li>
    <li>لو وقع: بيتخصم منه قدر الطلب، والفريق التاني بياخد أكلاته.</li><li>الكبوت (13) لو نجح بـ 26 ولو وقع بـ -26.</li>
    <li>أول فريق يوصل <b>31</b> بيفوز بالجيم.</li></ul>
    <button class="btn primary" onclick="document.getElementById('modal').classList.add('hidden')">تمام</button>`;
  }

  function menuHtml() {
    const g = S.game, mt = myTeam();
    let h = `<h2>القائمة</h2>`;
    if (g.lastTrick) {
      h += `<h3>آخر أكلة (أكلها ${esc(pname(g.lastTrick.winner))})</h3><div style="display:flex;gap:6px;justify-content:center;direction:ltr">`;
      h += g.lastTrick.cards.map(t => cardEl(t.card).outerHTML).join('') + '</div>';
    }
    if (g.history.length) {
      h += `<h3>سجل النقاط</h3><div class="res"><table><tr><th>الجولة</th><th>الطلب</th><th>نحنا</th><th>هم</th></tr>`;
      g.history.forEach((r, i) => { h += `<tr><td>${i + 1}</td><td>${r.bid} ${SUIT[r.trump]} ${r.made ? '✔' : '✘'}</td><td>${num(r.scores[mt])}</td><td>${num(r.scores[1 - mt])}</td></tr>`; });
      h += `</table></div>`;
    }
    h += `<button class="btn" id="mInvite">📤 أدعو زول للطاولة (يقعد مكان الكمبيوتر)</button>
      <button class="btn" id="mRules">📖 القوانين</button>
      <button class="btn" id="mLeave" style="color:var(--red)">خروج من الطاولة</button>`;
    return h;
  }

  // ===== الدردشة السريعة =====
  function bubble(seat, text) {
    if (!S) return;
    const el = $('#p' + rel(seat)); if (!el) return;
    el.querySelectorAll('.bubble').forEach(b => b.remove());
    const b = document.createElement('div'); b.className = 'bubble'; b.textContent = text; el.appendChild(b);
    setTimeout(() => b.remove(), 3000);
  }
  function renderQuickChat() {
    const q = $('#quickChat'); q.innerHTML = '';
    const btn = document.createElement('button'); btn.className = 'icon'; btn.textContent = '💬';
    const opts = document.createElement('div'); opts.className = 'opts hidden';
    PHRASES.forEach(p => { const b = document.createElement('button'); b.textContent = p; b.onclick = () => { send({ t: 'chat', text: p }); opts.classList.add('hidden'); }; opts.appendChild(b); });
    btn.onclick = () => opts.classList.toggle('hidden');
    q.appendChild(opts); q.appendChild(btn);
  }

  // ===== المشاركة =====
  async function share() {
    const url = inviteLink(), text = `تعال نلعب ويست قدالة 🎴 الطاولة ${S.room.code}`;
    if (navigator.share) { try { await navigator.share({ title: 'ويست قدالة', text, url }); return; } catch (e) { if (e.name === 'AbortError') return; } }
    copy();
  }
  function copy() { navigator.clipboard?.writeText(inviteLink()).then(() => toast('اتنسخ الرابط ✔'), () => toast(inviteLink())); }
  function whatsapp() { window.open(`https://wa.me/?text=${encodeURIComponent('تعال نلعب ويست قدالة 🎴 ' + inviteLink())}`, '_blank'); }

  // ===== الأزرار =====
  function needName() {
    const n = $('#nameInput').value.trim();
    if (!n) { toast('اكتب اسمك الأول'); $('#nameInput').focus(); return false; }
    store.name = n; return true;
  }
  document.addEventListener('click', e => {
    const a = e.target.closest('[data-act]'); if (!a) return;
    const act = a.dataset.act;
    switch (act) {
      case 'create': case 'quick': case 'solo': if (needName()) send({ t: act }); break;
      case 'join': {
        if (!needName()) return;
        const c = $('#codeInput').value.trim().toUpperCase();
        if (c.length < 4) return toast('اكتب كود الطاولة');
        send({ t: 'join', code: c }); break;
      }
      case 'rules': openModal(rulesHtml()); break;
      case 'share': share(); break;
      case 'copy': copy(); break;
      case 'whatsapp': whatsapp(); break;
      case 'start': send({ t: 'start' }); break;
      case 'leave': leave(); break;
      case 'menu': {
        openModal(menuHtml());
        $('#mInvite').onclick = share; $('#mRules').onclick = () => openModal(rulesHtml());
        $('#mLeave').onclick = () => { closeModal(); leave(); };
        break;
      }
    }
  });
  function leave() {
    if (S && S.game.phase !== 'lobby' && S.game.phase !== 'gameEnd' && !confirm('متأكد عايز تطلع؟ الكمبيوتر بيكمل مكانك')) return;
    send({ t: 'leave' }); store.room = ''; S = null; lastTrickKey = ''; shownResult = 0; closeModal();
    history.replaceState(null, '', '/'); show('home');
  }

  // ===== التثبيت على الموبايل =====
  let deferred;
  window.addEventListener('beforeinstallprompt', e => {
    e.preventDefault(); deferred = e;
    const h = $('#installHint'); h.classList.remove('hidden');
    h.innerHTML = `<button class="btn small primary">📲 نزّل التطبيق على موبايلك</button>`;
    h.firstChild.onclick = async () => { deferred.prompt(); await deferred.userChoice; h.classList.add('hidden'); };
  });
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  if (/iphone|ipad|ipod/i.test(navigator.userAgent) && !standalone) {
    const h = $('#installHint'); h.classList.remove('hidden');
    h.innerHTML = '📲 عشان تنزّله على الآيفون: اضغط زر المشاركة <b>⬆︎</b> في سفاري، وبعدها <b>«إضافة إلى الشاشة الرئيسية»</b>';
  }
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(() => {});

  // ===== البداية =====
  $('#nameInput').value = store.name;
  renderQuickChat();
  const m = location.pathname.match(/^\/r\/([A-Z0-9]{4,6})/i);
  if (m) {
    const code = m[1].toUpperCase();
    $('#codeInput').value = code;
    if (store.name) { store.room = code; }
    else toast('اكتب اسمك واضغط «ادخل» عشان تقعد في الطاولة');
  }
  connect();
})();
