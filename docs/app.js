'use strict';
(() => {
  const $ = s => document.querySelector(s);
  const SUIT = { S: '♠', H: '♥', D: '♦', C: '♣' };
  const SUIT_NAME = { S: 'سبيت', H: 'هارت', D: 'ديمن', C: 'شريا' };
  const RANK = { 11: 'J', 12: 'Q', 13: 'K', 14: 'A' };
  // رسم الشكل كـ SVG عشان بعض الموبايلات (الآيفون خاصة) بترسم ♠♣ كإيموجي بلون واحد
  const SUIT_PATH = {
    S: '<path d="M50 4C30 28 6 42 6 61c0 13 10 21 22 21 8 0 14-4 18-10-1 10-5 18-13 24h34c-8-6-12-14-13-24 4 6 10 10 18 10 12 0 22-8 22-21C94 42 70 28 50 4z"/>',
    H: '<path d="M50 90C20 66 4 49 4 30 4 15 15 5 29 5c9 0 16 5 21 13C55 10 62 5 71 5c14 0 25 10 25 25 0 19-16 36-46 60z"/>',
    D: '<path d="M50 3l38 47-38 47-38-47z"/>',
    C: '<circle cx="50" cy="27" r="21"/><circle cx="26" cy="58" r="21"/><circle cx="74" cy="58" r="21"/><circle cx="50" cy="52" r="12"/><path d="M46 56c-1 18-5 30-13 40h34c-8-10-12-22-13-40z"/>'
  };
  const sv = s => `<svg class="sv" viewBox="0 0 100 100" fill="currentColor" aria-hidden="true">${SUIT_PATH[s]}</svg>`;
  // أسماء الطلبات بالسوداني
  const bidName = b => b === 8 ? 'مربوطة' : b === 13 ? 'سيك' : String(b);
  const bidTxt = b => b === 8 || b === 13 ? `${bidName(b)} (${b})` : String(b);
  // ستيكرات سودانية (الترتيب مهم: الكمبيوتر بيرسلها برقمها)
  const STICKERS = [
    { t: 'سيك', e: '🔥', c: 'st0' }, { t: 'ماسورة', e: '🚰', c: 'st1' }, { t: 'زوووط', e: '💨', c: 'st2' },
    { t: 'بل شديد', e: '💦', c: 'st3' }, { t: 'زميل موية نار', e: '🤝', c: 'st4' }, { t: 'الليلة إلا تطير', e: '✈️', c: 'st5' }];
  const PHRASES = ['يلا يا زول 😄', 'أكلة سمحة 👏', 'ركّز معاي!', 'شيل بالحكم 💪', 'هههه 😂', 'الله يعينك 🙏', 'دي عليك 😎'];

  const store = {
    get id() { let v = localStorage.wq_id; if (!v) { v = Math.random().toString(36).slice(2) + Date.now().toString(36); localStorage.wq_id = v; } return v; },
    get name() { return localStorage.wq_name || ''; }, set name(v) { localStorage.wq_name = v; },
    get room() { return sessionStorage.wq_room || ''; }, set room(v) { v ? sessionStorage.wq_room = v : sessionStorage.removeItem('wq_room'); }
  };

  let S = null, lastPhase = null, lastTrickKey = '', shownResult = 0;
  let net = null, probeWait = null, busy = false;

  // ===== الاتصال المباشر بين الموبايلات (بدون سيرفر) =====
  const QS = new URLSearchParams(location.search);
  const PEER_OPTS = (() => {
    const o = { debug: 0, config: { iceServers: [
      { urls: 'stun:stun.l.google.com:19302' }, { urls: 'stun:stun1.l.google.com:19302' }, { urls: 'stun:stun.cloudflare.com:3478' }] } };
    const ps = QS.get('ps'); // للتجربة فقط
    if (ps) { const [host, port] = ps.split(':'); Object.assign(o, { host, port: +port, path: '/', secure: false }); }
    return o;
  })();
  const pid = code => 'wq-qaddala-' + code.toLowerCase();
  const rndCode = () => Array.from({ length: 5 }, () => 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'[Math.floor(Math.random() * 31)]).join('');

  function onMessage(m) {
    if (m.t === 'state') onState(m);
    else if (m.t === 'error') toast(m.msg);
    else if (m.t === 'chat') bubble(m.seat, m.text, m.stk);
    else if (m.t === 'probe' && probeWait) probeWait(m.ok);
  }
  function deliver(id, m) { // من الطاولة للاعب
    if (id === store.id) setTimeout(() => onMessage(m), 0);
    else { const c = net && net.conns && net.conns.get(id); if (c && c.open) c.send(m); }
  }
  function send(m) {
    m = { name: store.name, ...m };
    if (!net) return;
    if (net.mode === 'host') net.room.handle(store.id, m);
    else if (net.conn && net.conn.open) net.conn.send(m);
  }
  function closeNet() {
    if (!net) return;
    const n = net; net = null;
    voiceStop();
    if (n.room) clearTimeout(n.room.timer);
    try { n.peer && n.peer.destroy(); } catch (e) {}
  }

  // أكون صاحب الطاولة
  function hostRoom(code, isPublic, offline) {
    return new Promise((resolve, reject) => {
      const room = new WQRoom(code, isPublic, deliver);
      const me = { mode: 'host', room, conns: new Map(), code };
      if (offline) { net = me; return resolve(); }
      const peer = new Peer(pid(code), PEER_OPTS);
      me.peer = peer;
      let opened = false;
      peer.on('open', () => { opened = true; net = me; resolve(); });
      peer.on('error', e => { if (!opened) { peer.destroy(); reject(e.type || 'error'); } });
      peer.on('disconnected', () => { if (net === me && !peer.destroyed) setTimeout(() => peer.reconnect(), 1000); });
      peer.on('connection', c => {
        c.on('data', m => {
          if (!m || typeof m !== 'object') return;
          if (m.t === 'hello') { c.cid = String(m.id || '').slice(0, 40); me.conns.set(c.cid, c); return; }
          if (c.cid) room.handle(c.cid, m);
        });
        c.on('close', () => { if (c.cid && me.conns.get(c.cid) === c) { me.conns.delete(c.cid); room.disconnect(c.cid); } });
      });
    });
  }

  // أدخل طاولة زول تاني
  function connectTo(code, timeout = 10000) {
    return new Promise((resolve, reject) => {
      const peer = new Peer(PEER_OPTS);
      let done = false;
      const fail = why => { if (done) return; done = true; peer.destroy(); reject(why); };
      const timer = setTimeout(() => fail('timeout'), timeout);
      peer.on('error', e => fail(e.type === 'peer-unavailable' ? 'notfound' : e.type || 'error'));
      peer.on('open', () => {
        const conn = peer.connect(pid(code), { reliable: true, serialization: 'json' });
        conn.on('open', () => {
          if (done) return; done = true; clearTimeout(timer);
          conn.send({ t: 'hello', id: store.id });
          resolve({ peer, conn });
        });
      });
    });
  }
  function attachClient(code, peer, conn) {
    const me = { mode: 'client', peer, conn, code };
    net = me;
    conn.on('data', m => net === me && onMessage(m));
    conn.on('close', () => {
      if (net !== me) return;
      toast('الاتصال قطع، بنحاول نرجّعك...');
      closeNet();
      reconnect(code, 0);
    });
  }
  async function reconnect(code, n) {
    if (n >= 6 || net) { if (!net) { toast('صاحب الطاولة طلع أو النت قطع'); goHome(); } return; }
    try { const { peer, conn } = await connectTo(code, 7000); attachClient(code, peer, conn); send({ t: 'join' }); }
    catch (e) { setTimeout(() => reconnect(code, n + 1), 2500); }
  }

  async function joinTable(code) {
    if (busy) return; busy = true; toast('بنوصّلك بالطاولة...');
    try {
      const { peer, conn } = await connectTo(code);
      attachClient(code, peer, conn);
      send({ t: 'join' });
    } catch (e) {
      store.room = '';
      toast(e === 'notfound' ? 'الطاولة دي ما موجودة أو صاحبها قفلها' : 'ما قدرنا نوصل، جرّب تاني');
    }
    busy = false;
  }
  async function createTable() {
    if (busy) return; busy = true; toast('بنجهّز الطاولة...');
    for (let i = 0; i < 4; i++) {
      try { await hostRoom(rndCode(), false); send({ t: 'join' }); busy = false; return; } catch (e) { if (e !== 'unavailable-id') break; }
    }
    busy = false; toast('ما قدرنا نعمل الطاولة، اتأكد من النت وجرّب تاني');
  }
  async function solo() {
    closeNet();
    await hostRoom('SOLO', false, true);
    send({ t: 'join' }); send({ t: 'start' });
  }
  async function quickMatch() {
    if (busy) return; busy = true; toast('بندوّر ليك على طاولة...');
    const N = 6;
    // نسأل كل الطاولات العامة في نفس الوقت، وأول واحدة فيها مكان ندخلها
    const probe = k => connectTo('PUB' + k, 6000).then(c => new Promise((res, rej) => {
      const t = setTimeout(() => { c.peer.destroy(); rej('no'); }, 3000);
      c.conn.on('data', m => { if (m && m.t === 'probe') { clearTimeout(t); if (m.ok) res({ k, ...c }); else { c.peer.destroy(); rej('full'); } } });
      c.conn.send({ t: 'probe' });
    }));
    const tries = [];
    for (let k = 1; k <= N; k++) tries.push(probe(k));
    let found = null;
    try { found = await Promise.any(tries); } catch (e) {}
    if (found) {
      Promise.allSettled(tries).then(rs => rs.forEach(r => r.status === 'fulfilled' && r.value !== found && r.value.peer.destroy()));
      attachClient('PUB' + found.k, found.peer, found.conn); send({ t: 'join' }); busy = false; return;
    }
    for (let k = 1; k <= N; k++) {
      try { await hostRoom('PUB' + k, true); send({ t: 'join' }); busy = false; return; } catch (e) { if (e !== 'unavailable-id') break; }
    }
    busy = false; toast('ما قدرنا نوصل، اتأكد من النت وجرّب تاني');
  }
  function goHome() {
    closeNet(); store.room = ''; S = null; lastTrickKey = ''; shownResult = 0; closeModal();
    history.replaceState(null, '', location.pathname + (QS.get('ps') ? '?ps=' + QS.get('ps') : '')); show('home');
  }


  // ===== المايك (صوت مباشر بين الموبايلات) =====
  const V = { calls: new Map(), mic: null, silent: null, ctx: null, talking: new Set(), muted: new Set(), meters: new Map(), timer: null, hinted: false };
  function vctx() {
    if (!V.ctx) { const AC = window.AudioContext || window.webkitAudioContext; if (AC) V.ctx = new AC(); }
    if (V.ctx && V.ctx.state === 'suspended') V.ctx.resume().catch(() => {});
    return V.ctx;
  }
  function silentTrack() {
    if (V.silent && V.silent.readyState === 'live') return V.silent;
    const c = vctx();
    V.silent = c ? c.createMediaStreamDestination().stream.getAudioTracks()[0] : null;
    return V.silent;
  }
  const outTrack = () => (V.mic && V.mic.readyState === 'live' ? V.mic : silentTrack());
  const voiceOn = () => !!(net && net.peer && net.peer.id && !net.peer.destroyed);
  function meter(key, stream) {
    const c = vctx(); if (!c || V.meters.has(key)) return;
    try {
      const src = c.createMediaStreamSource(stream), an = c.createAnalyser();
      an.fftSize = 512; src.connect(an);
      V.meters.set(key, { an, buf: new Uint8Array(an.fftSize), src });
    } catch (e) {}
    if (!V.timer) V.timer = setInterval(tickMeters, 180);
  }
  function tickMeters() {
    if (!S) return;
    const now = new Set();
    V.meters.forEach((m, key) => {
      m.an.getByteTimeDomainData(m.buf);
      let sum = 0; for (const v of m.buf) { const d = v - 128; sum += d * d; }
      if (Math.sqrt(sum / m.buf.length) > 6) {
        const seat = key === 'me' ? (V.mic ? S.you : -1) : S.players.findIndex(p => p && p.pid === key);
        if (seat >= 0 && !V.muted.has(seat)) now.add(seat);
      }
    });
    for (let s = 0; s < 4; s++) {
      const el = S && $('#p' + rel(s)); if (el) el.classList.toggle('talk', now.has(s));
    }
    V.talking = now;
  }
  function playRemote(pid, stream) {
    const v = V.calls.get(pid); if (!v) return;
    if (!v.audio) { v.audio = document.createElement('audio'); v.audio.autoplay = true; v.audio.playsInline = true; v.audio.setAttribute('playsinline', ''); document.body.appendChild(v.audio); }
    v.audio.srcObject = stream;
    const seat = S ? S.players.findIndex(p => p && p.pid === pid) : -1;
    v.audio.muted = V.muted.has(seat);
    v.audio.play().catch(() => {});
    meter(pid, stream);
  }
  function hookCall(pid, call) {
    const old = V.calls.get(pid);
    if (old && old.call !== call) { try { old.call.close(); } catch (e) {} }
    const v = old || {}; v.call = call; V.calls.set(pid, v);
    call.on('stream', st => playRemote(pid, st));
    call.on('close', () => dropCall(pid, call));
    call.on('error', () => dropCall(pid, call));
  }
  function dropCall(pid, call) {
    const v = V.calls.get(pid); if (!v || (call && v.call !== call)) return;
    try { v.call.close(); } catch (e) {}
    if (v.audio) { v.audio.srcObject = null; v.audio.remove(); }
    const m = V.meters.get(pid); if (m) { try { m.src.disconnect(); } catch (e) {} V.meters.delete(pid); }
    V.calls.delete(pid);
  }
  function voiceAttach(peer) {
    if (peer._wqv) return; peer._wqv = true;
    peer.on('call', call => {
      const t = outTrack();
      call.answer(t ? new MediaStream([t]) : undefined);
      hookCall(call.peer, call);
    });
  }
  function voiceSync() {
    if (!voiceOn() || !S) return;
    const peer = net.peer, me = S.players[S.you];
    voiceAttach(peer);
    if (me && (me.pid !== peer.id || me.mic !== !!V.mic)) send({ t: 'voice', pid: peer.id, mic: !!V.mic });
    const want = new Set();
    S.players.forEach((p, i) => { if (p && i !== S.you && p.pid && p.online && !p.bot) want.add(p.pid); });
    [...V.calls.keys()].forEach(pid => { if (!want.has(pid)) dropCall(pid); });
    want.forEach(pid => {
      if (V.calls.has(pid) || peer.id > pid) return; // الأصغر هو البيتصل، عشان ما يتصلوا الاتنين ببعض
      const t = outTrack(); if (!t) return;
      hookCall(pid, peer.call(pid, new MediaStream([t])));
    });
    V.calls.forEach((v, pid) => { if (v.audio) v.audio.muted = V.muted.has(S.players.findIndex(p => p && p.pid === pid)); });
    renderMic();
  }
  function setOut() {
    const t = outTrack(); if (!t) return;
    V.calls.forEach(v => {
      const pc = v.call && v.call.peerConnection; if (!pc) return;
      pc.getSenders().forEach(sn => { if (!sn.track || sn.track.kind === 'audio') sn.replaceTrack(t).catch(() => {}); });
    });
  }
  async function toggleMic() {
    if (!voiceOn()) return toast('المايك بيشتغل لما تلعب مع ناس (برابط أو «العب مع أي زول»)، ما في اللعب ضد الكمبيوتر');
    vctx();
    if (V.mic) {
      V.mic.stop(); V.mic = null;
      const m = V.meters.get('me'); if (m) { try { m.src.disconnect(); } catch (e) {} V.meters.delete('me'); }
      setOut(); voiceSync(); toast('المايك اتقفل'); return;
    }
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return toast('الموبايل ده ما بيدعم المايك هنا');
    try {
      const st = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } });
      V.mic = st.getAudioTracks()[0];
      meter('me', st);
      setOut(); voiceSync(); toast('🎤 المايك شغال، اتكلم براحتك');
    } catch (e) { toast('ما سمحت بالمايك. افتح إعدادات المتصفح واسمح بيهو'); }
  }
  function voiceStop() {
    [...V.calls.keys()].forEach(pid => dropCall(pid));
    if (V.mic) { V.mic.stop(); V.mic = null; }
    V.meters.forEach(m => { try { m.src.disconnect(); } catch (e) {} });
    V.meters.clear(); V.talking.clear(); V.muted.clear();
  }
  function renderMic() {
    const b = $('#micBtn'); if (!b) return;
    const ok = voiceOn() && S && S.game.phase !== 'lobby';
    b.classList.toggle('hidden', !S || S.game.phase === 'lobby');
    b.classList.toggle('na', !voiceOn());
    b.classList.toggle('on', !!V.mic);
    b.innerHTML = V.mic ? '🎤 <b>المايك شغال</b>' : '🎤 <b>اتكلم</b>';
    b.setAttribute('aria-label', V.mic ? 'اقفل المايك' : 'افتح المايك');
    if (ok && !V.hinted) { V.hinted = true; setTimeout(() => toast('اضغط 🎤 عشان تتكلم مع الطاولة'), 1500); }
  }
  function toggleMute(seat) {
    const p = S.players[seat]; if (!p || !p.pid || seat === S.you) return;
    V.muted.has(seat) ? V.muted.delete(seat) : V.muted.add(seat);
    toast(V.muted.has(seat) ? `🔇 كتمت صوت ${p.name}` : `🔊 رجّعت صوت ${p.name}`);
    voiceSync(); renderTable();
  }
  // المتصفحات ما بتشغّل الصوت إلا بعد لمسة، فنعيد المحاولة مع كل لمسة
  document.addEventListener('pointerdown', () => {
    if (V.ctx && V.ctx.state === 'suspended') V.ctx.resume().catch(() => {});
    V.calls.forEach(v => { if (v.audio && v.audio.paused) v.audio.play().catch(() => {}); });
  }, true);

  // ===== أدوات =====
  function show(id) { document.querySelectorAll('.screen').forEach(s => s.classList.toggle('active', s.id === id)); }
  let tt;
  function toast(t) { const el = $('#toast'); el.textContent = t; el.classList.add('show'); clearTimeout(tt); tt = setTimeout(() => el.classList.remove('show'), 2200); }
  const rel = seat => (seat - S.you + 4) % 4;
  const myTeam = () => S.you % 2;
  const pname = s => (S.players[s] && S.players[s].name) || '...';
  const isRed = c => c[0] === 'H' || c[0] === 'D';
  const suitCls = s => s === 'H' || s === 'D' ? 'sred' : s === 'C' ? 'sgreen' : 'sblack';
  function cardEl(c, cls = '') {
    const r = parseInt(c.slice(1), 10), rk = RANK[r] || r, face = r > 10;
    const el = document.createElement('div');
    el.className = `card ${isRed(c) ? 'red' : c[0] === 'C' ? 'green' : ''} ${face ? 'face' : ''} ${cls}`;
    el.innerHTML = `<div class="tl"><span class="rk${r === 10 ? ' ten' : ''}">${rk}</span>${sv(c[0])}</div><div class="ct">${sv(c[0])}</div>`;
    el.dataset.c = c;
    return el;
  }
  const suitHtml = s => `<span class="suit ${s === 'S' ? '' : suitCls(s)}">${sv(s)}</span> ${SUIT_NAME[s]}`;
  const vibrate = ms => navigator.vibrate && navigator.vibrate(ms);
  function inviteLink() { return `${location.origin}${location.pathname}?r=${S.room.code}${QS.get('ps') ? '&ps=' + QS.get('ps') : ''}`; }

  // ===== استقبال الحالة =====
  // ===== نطق الطلبات بصوت =====
  const BID_WORDS = { 0: 'باصْ', 7: 'سبعة', 8: 'مربوطة', 9: 'تسعة', 10: 'عشرة', 11: 'حداشرْ', 12: 'اطناشرْ', 13: 'سيكْ' };
  const SAY = { on: localStorage.wq_say !== '0', voice: null, prev: null, round: -1 };
  const tts = window.speechSynthesis;
  function pickVoice() {
    if (!tts) return null;
    const vs = tts.getVoices().filter(v => /^ar/i.test(v.lang));
    SAY.voice = vs.find(v => /SA|EG|SD/i.test(v.lang)) || vs[0] || null;
    return SAY.voice;
  }
  if (tts) { pickVoice(); tts.onvoiceschanged = pickVoice; }
  function say(text) {
    if (!SAY.on || !tts) return;
    const u = new SpeechSynthesisUtterance(text);
    u.lang = (SAY.voice && SAY.voice.lang) || 'ar-SA';
    if (SAY.voice) u.voice = SAY.voice;
    u.rate = 0.95; u.pitch = 1;
    tts.speak(u);
  }
  // الآيفون ما بيطلع صوت إلا بعد أول لمسة
  document.addEventListener('pointerdown', function unlock() {
    if (tts) { const u = new SpeechSynthesisUtterance(' '); u.volume = 0; tts.speak(u); }
    document.removeEventListener('pointerdown', unlock, true);
  }, true);
  function announceBids(g) {
    if (g.round !== SAY.round || !SAY.prev) { SAY.round = g.round; SAY.prev = g.bids.slice(); return; }
    g.bids.forEach((b, s) => { if (b !== null && b !== SAY.prev[s] && BID_WORDS[b] !== undefined) say(BID_WORDS[b]); });
    SAY.prev = g.bids.slice();
  }

  function onState(m) {
    S = m;
    announceBids(m.game);
    if (net && net.mode === 'client') store.room = m.room.code;
    const g = m.game;
    if (g.phase === 'lobby') { renderLobby(); show('lobby'); }
    else { show('table'); renderTable(); }
    voiceSync(); renderMic();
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
    $('#startBtn').classList.toggle('hidden', !isHost);
    $('#lobbyHint').textContent = S.room.isPublic
      ? `بندوّر ليك على لاعبين... (${4 - empty}/4) اللعب بيبدأ براهو لما تكتمل الطاولة${isHost ? '، أو ابدأ هسي والكمبيوتر بيكمّل' : ''}`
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
      c.innerHTML = `<b>${esc(pname(g.bidder))}</b> طلب <b>${bidTxt(g.highBid)}</b>${g.trump ? ' · البوهية ' + suitHtml(g.trump) : ''}${g.phase === 'playing' ? ` · أكلوا <b>${teamT}</b>` : ''}`;
    } else c.textContent = g.phase === 'bidding' ? `الجولة ${g.round} · المزايدة` : '';

    // اللاعبين
    for (let s = 0; s < 4; s++) {
      const el = $('#p' + rel(s)), p = S.players[s] || {};
      const bid = g.bids[s];
      const team = s % 2;
      const tricks = g.tricksWon[s];
      let info = '';
      if (g.phase === 'bidding' || g.phase === 'trump') info = bid === null ? '' : bid === 0 ? '<span>باص</span>' : `<span class="badge">${bidName(bid)}</span>`;
      else info = s === g.bidder ? `<span class="badge">${bidName(g.highBid)}</span>` : '';
      const bubbleOld = el.querySelector('.bubble');
      el.className = `player p${rel(s)} team${team} ${g.turn === s ? 'turn' : ''} ${V.talking.has(s) ? 'talk' : ''}`;
      el.onclick = p.pid && s !== S.you ? () => toggleMute(s) : null;
      el.innerHTML = `<div class="av">${esc((p.name || '?').trim().charAt(0))}${p.online === false ? '<span class="off"></span>' : ''}</div>
        <div class="nm">${V.muted.has(s) ? '🔇 ' : p.mic ? '🎤 ' : ''}${esc(p.name || '')}${p.bot ? ' 🤖' : ''}${s === g.dealer ? ' 🃏' : ''}</div><div class="info">${info}</div>`;
      if (bubbleOld) el.appendChild(bubbleOld);
    }

    renderPiles();
    renderTrick();
    renderAction();
    renderHand();
    renderCenter();
    if (g.phase === 'roundEnd' || g.phase === 'gameEnd') showResult();
    else if (!$('#modal').classList.contains('hidden') && $('#sheet').dataset.kind === 'result') closeModal();
  }

  // أكلات كل فريق في كومة واحدة (مش مقسومة بين الشريكين)
  function renderPiles() {
    const g = S.game, mt = myTeam(), tw = g.tricksWon, on = g.phase !== 'bidding' && g.phase !== 'trump';
    [['#pileUs', mt, 'أكلاتنا'], ['#pileThem', 1 - mt, 'أكلاتهم']].forEach(([id, t, lbl]) => {
      const el = $(id), n = tw[t] + tw[t + 2];
      el.classList.toggle('hidden', !on);
      if (!on || el.dataset.n === String(n)) return;
      el.dataset.n = n;
      el.innerHTML = `<div class="stack">${Array.from({ length: n }, (_, i) => `<i style="--k:${i}"></i>`).join('')}</div><div class="pl"><b>${n}</b> ${lbl}</div>`;
    });
  }

  function renderTrick() {
    const g = S.game, box = $('#trick');
    const key = JSON.stringify(g.trick);
    if (key === lastTrickKey) return;
    lastTrickKey = key;
    box.innerHTML = '';
    const probe = cardEl('S2'); box.appendChild(probe); const cw = probe.getBoundingClientRect().width || 60; probe.remove();
    const pos = { 0: [0, 0.55], 1: [0.75, 0], 2: [0, -0.55], 3: [-0.75, 0] };
    const winner = g.trick.length === 4 ? winnerOf(g.trick, g.trump) : -1;
    g.trick.forEach((t, i) => {
      const r = rel(t.seat);
      const el = cardEl(t.card, t.seat === winner ? 'w' : '');
      const [dx, dy] = pos[r];
      const rot = (r - 1.5) * 6;
      el.style.transform = `translate(calc(-50% + ${dx * cw * 1.3}px), calc(-50% + ${dy * cw * 1.45}px)) rotate(${rot}deg)`;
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
      p.innerHTML = `<p>${g.highBid ? `أعلى طلب ${bidTxt(g.highBid)} (${esc(pname(g.bidder))})، ` : ''}كم أكلة بتطلب؟</p>`;
      const row = document.createElement('div'); row.className = 'bids';
      g.legalBids.forEach(b => { const x = document.createElement('button'); x.className = 'btn'; x.innerHTML = b === 8 || b === 13 ? `<span class="bn">${bidName(b)}</span><small>${b}</small>` : b; if (b === 8 || b === 13) x.classList.add('named'); x.onclick = () => send({ t: 'bid', v: b }); row.appendChild(x); });
      const ps = document.createElement('button'); ps.className = 'btn pass'; ps.textContent = 'باص'; ps.onclick = () => send({ t: 'bid', v: 0 });
      row.appendChild(ps); p.appendChild(row); box.appendChild(p);
    } else if (g.phase === 'trump') {
      const p = document.createElement('div'); p.className = 'panel';
      p.innerHTML = `<p>إنت طلبت ${bidTxt(g.highBid)}، اختار البوهية (الحكم)</p>`;
      const row = document.createElement('div'); row.className = 'suits';
      ['S', 'H', 'C', 'D'].forEach(s => {
        const x = document.createElement('button'); x.className = 'btn ' + suitCls(s);
        const n = g.hand.filter(c => c[0] === s).length;
        x.innerHTML = `${sv(s)}<small>${SUIT_NAME[s]} (${n})</small>`; x.onclick = () => send({ t: 'trump', s });
        row.appendChild(x);
      });
      p.appendChild(row); box.appendChild(p);
    }
  }

  function renderHand() {
    const g = S.game, box = $('#hand'), cnt = $('#counts');
    box.innerHTML = ''; cnt.innerHTML = '';
    const playing = g.phase === 'playing' && g.turn === S.you;
    box.classList.toggle('wait', !playing);
    const n = g.hand.length;
    if (!n) return;
    // صف واحد على طول الشاشة: كل كرت بيظهر منه ركنه
    const probe = cardEl('S2'); box.appendChild(probe);
    const cw = probe.getBoundingClientRect().width || 80; probe.remove();
    const W = box.clientWidth;
    const strip = n > 1 ? Math.min((W - cw) / (n - 1), cw * 0.72) : 0;
    const off = Math.max(0, (W - (cw + (n - 1) * strip)) / 2);
    g.hand.forEach((c, i) => {
      const ok = playing && g.legalCards.includes(c);
      const el = cardEl(c, `${playing ? (ok ? 'ok' : 'no') : ''} ${g.trump && c[0] === g.trump ? 'trumpc' : ''}`);
      el.style.left = (off + i * strip) + 'px';
      el.style.zIndex = i + 1;
      if (ok) el.onclick = () => { send({ t: 'play', c }); el.style.visibility = 'hidden'; vibrate(15); };
      box.appendChild(el);
    });
    // شريط عدد كل شكل، فوق كروته بالضبط
    let i = 0;
    ['S', 'H', 'C', 'D'].forEach(s => {
      const k = g.hand.filter(c => c[0] === s).length;
      if (!k) return;
      const seg = document.createElement('div');
      seg.className = 'seg ' + suitCls(s);
      seg.style.left = (off + i * strip) + 'px';
      const last = i + k === n;
      seg.style.width = (last ? (k - 1) * strip + cw : k * strip) + 'px';
      seg.innerHTML = `${sv(s)}<b>${k}</b>`;
      cnt.appendChild(seg);
      i += k;
    });
  }
  window.addEventListener('resize', () => { if (S && S.game.phase !== 'lobby') renderHand(); });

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
    const sweep = r.teamTricks.indexOf(13);
    if (sweep >= 0) html += `<div class="sikBanner">🔥 سيك! ${sweep === mt ? 'أكلتوا الـ13 كلها' : 'أكلوا الـ13 كلها'} 🔥</div>`;
    html += `<p>${esc(pname(r.bidder))} (${mine ? 'فريقنا' : 'الفريق التاني'}) طلب <b>${bidTxt(r.bid)}</b> ${suitHtml(r.trump)} وجاب <b>${r.teamTricks[bt]}</b> — <b class="${r.made === mine ? 'good' : 'bad'}">${r.made ? 'نجح الطلب ✔' : 'وقع الطلب ✘'}</b></p>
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
    <h3>المزايدة (الطلب)</h3><ul><li>كل لاعب بدوره يا يطلب عدد أكلات (من 7 لحدي 13) أعلى من الطلب الفات، يا يقول باص.</li>
    <li>الزول القال باص بيطلع من المزايدة. آخر زول فاضل بطلبه هو اللي بياخد الطلب.</li><li>لو الكل قال باص الورق بيتوزع من جديد. طلب 8 اسمه <b>مربوطة</b>، وطلب 13 اسمه <b>سيك</b> (تاكل الـ13 أكلة كلها والفريق التاني صفر).</li></ul>
    <h3>البوهية (الحكم)</h3><ul><li>صاحب الطلب بيختار البوهية، وهو اللي بيبدأ اللعب.</li></ul>
    <h3>اللعب</h3><ul><li>لازم تنزل من نفس لون الورقة الأولى لو عندك.</li><li>لو ما عندك، تقدر تقطع بالبوهية أو ترمي أي ورقة.</li>
    <li>الأكلة لأعلى بوهية، ولو ما في بوهية لأعلى ورقة من اللون الأول. صاحب الأكلة بيبدأ التانية.</li></ul>
    <h3>الحساب</h3><ul><li>لو فريق الطلب جاب طلبه أو أكتر: بياخد عدد الأكلات الجابها.</li>
    <li>لو وقع: بيتخصم منه قدر الطلب، والفريق التاني بياخد أكلاته.</li><li>السيك (13) لو نجح بـ 26 ولو وقع بـ -26.</li>
    <li>أول فريق يوصل <b>31</b> بيفوز بالجيم.</li></ul>
    <h3>😄 الستيكرات</h3><ul><li>اضغط 💬 فوق على الشمال واختار ستيكر: سيك، ماسورة، زوووط، بل شديد، زميل موية نار، الليلة إلا تطير. بيظهر كبير في نص الطاولة عند الكل.</li></ul>
    <h3>🔊 صوت الطلبات</h3><ul><li>كل ما زول يطلب، الموبايل بيقول الطلب بصوت (سبعة، مربوطة، تسعة... سيك، باص). تقدر تقفله من القائمة ⋯.</li></ul>
    <h3>🎤 المايك</h3><ul><li>اضغط زر 🎤 في الطاولة عشان تتكلم، واضغطه تاني عشان تقفله. الدائرة الخضراء حول الاسم معناها الزول ده بيتكلم.</li><li>عايز تكتم زول؟ اضغط على صورته، واضغط تاني عشان ترجّع صوته.</li><li>في اللعب ضد الكمبيوتر ما في مايك.</li></ul>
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
      g.history.forEach((r, i) => { h += `<tr><td>${i + 1}</td><td>${bidName(r.bid)} <span class="suit ${r.trump === 'S' ? '' : suitCls(r.trump)}">${sv(r.trump)}</span> ${r.made ? '✔' : '✘'}</td><td>${num(r.scores[mt])}</td><td>${num(r.scores[1 - mt])}</td></tr>`; });
      h += `</table></div>`;
    }
    h += `<button class="btn" id="mInvite">📤 أدعو زول للطاولة (يقعد مكان الكمبيوتر)</button>
      <button class="btn" id="mSay">${SAY.on ? '🔊 صوت الطلبات: شغال' : '🔇 صوت الطلبات: مقفول'}</button>
      <button class="btn" id="mRules">📖 القوانين</button>
      <button class="btn" id="mLeave" style="color:var(--red)">خروج من الطاولة</button>`;
    return h;
  }

  // ===== الدردشة السريعة =====
  function showSticker(seat, i) {
    const st = STICKERS[i]; if (!S || !st) return;
    const felt = document.querySelector('.felt'); if (!felt) return;
    felt.querySelectorAll('.stickerShow').forEach(x => x.remove());
    const d = document.createElement('div'); d.className = 'stickerShow';
    d.innerHTML = `<div class="sticker ${st.c}"><span class="se">${st.e}</span><span class="stx">${st.t}</span></div><div class="sfrom">${esc(pname(seat))}</div>`;
    felt.appendChild(d); vibrate(40);
    setTimeout(() => d.classList.add('out'), 2300);
    setTimeout(() => d.remove(), 2700);
  }
  function bubble(seat, text, stk) {
    if (!S) return;
    if (stk !== undefined && stk !== null) return showSticker(seat, stk);
    const el = $('#p' + rel(seat)); if (!el) return;
    el.querySelectorAll('.bubble').forEach(b => b.remove());
    const b = document.createElement('div'); b.className = 'bubble'; b.textContent = text; el.appendChild(b);
    setTimeout(() => b.remove(), 3000);
  }
  function renderQuickChat() {
    const q = $('#quickChat'); q.innerHTML = '';
    const btn = document.createElement('button'); btn.className = 'icon'; btn.textContent = '💬';
    const opts = document.createElement('div'); opts.className = 'opts hidden';
    const grid = document.createElement('div'); grid.className = 'stkGrid';
    STICKERS.forEach((st, i) => {
      const b = document.createElement('button'); b.className = 'sticker mini ' + st.c;
      b.innerHTML = `<span class="se">${st.e}</span><span class="stx">${st.t}</span>`;
      b.onclick = () => { send({ t: 'chat', text: '', stk: i }); opts.classList.add('hidden'); };
      grid.appendChild(b);
    });
    opts.appendChild(grid);
    PHRASES.forEach(p => { const b = document.createElement('button'); b.textContent = p; b.onclick = () => { send({ t: 'chat', text: p }); opts.classList.add('hidden'); }; opts.appendChild(b); });
    btn.onclick = () => opts.classList.toggle('hidden');
    q.appendChild(btn); q.appendChild(opts);
    $('#micBtn').onclick = toggleMic;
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
      case 'create': if (needName()) createTable(); break;
      case 'quick': if (needName()) quickMatch(); break;
      case 'solo': if (needName()) solo(); break;
      case 'join': {
        if (!needName()) return;
        const c = $('#codeInput').value.trim().toUpperCase();
        if (c.length < 4) return toast('اكتب كود الطاولة');
        joinTable(c); break;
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
        $('#mSay').onclick = () => { SAY.on = !SAY.on; localStorage.wq_say = SAY.on ? '1' : '0'; $('#mSay').textContent = SAY.on ? '🔊 صوت الطلبات: شغال' : '🔇 صوت الطلبات: مقفول'; if (SAY.on) say('سبعة'); };
        $('#mLeave').onclick = () => { closeModal(); leave(); };
        break;
      }
    }
  });
  function leave() {
    if (S && S.game.phase !== 'lobby' && S.game.phase !== 'gameEnd' && !confirm('متأكد عايز تطلع؟ الكمبيوتر بيكمل مكانك')) return;
    if (net && net.mode === 'host' && net.peer && S && S.players.some((p, i) => p && !p.bot && i !== S.you) && !confirm('إنت صاحب الطاولة، لو طلعت الطاولة بتقفل عند الكل. متأكد؟')) return;
    send({ t: 'leave' });
    setTimeout(goHome, 150);
  }

  // ===== التثبيت على الموبايل =====
  let deferred = null;
  const UA = navigator.userAgent;
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  const isIOS = /iphone|ipad|ipod/i.test(UA) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const inApp = /FBAN|FBAV|FB_IAB|Instagram|WhatsApp|Line\/|Snapchat|TikTok|musical_ly|Telegram|; wv\)/i.test(UA);
  const iosNotSafari = isIOS && /CriOS|FxiOS|EdgiOS|OPiOS|GSA\//.test(UA);
  function installSteps() {
    const url = location.origin + location.pathname;
    let h = '<h2>📲 نزّل ويست قدالة على موبايلك</h2>';
    if (inApp) {
      h += `<p>إنت فاتح الرابط <b>جوة تطبيق تاني</b> (زي واتساب أو فيسبوك)، ومن هنا ما بينزل كتطبيق.</p><ul>
        <li>اضغط النقاط <b>⋮</b> أو <b>⋯</b> فوق، واختار <b>«فتح في المتصفح»</b> (${isIOS ? 'Safari' : 'Chrome'}).</li>
        <li>أو انسخ الرابط وافتحه في ${isIOS ? '<b>Safari</b>' : '<b>Chrome</b>'}:</li></ul>
        <div class="linkBox">${url}</div><button class="btn" id="cpApp">نسخ الرابط</button>`;
    } else if (isIOS) {
      h += `<ul><li>${iosNotSafari ? 'الأسهل تفتح الرابط في <b>Safari</b>. (لو في Chrome: اضغط زر المشاركة <b>⬆︎</b> جنب العنوان.)' : 'إنت في <b>Safari</b>، تمام 👍'}</li>
        <li>اضغط زر المشاركة <b>⬆︎</b> (المربع والسهم، تحت في نص الشاشة أو جنب العنوان).</li>
        <li>نزّل لتحت واختار <b>«إضافة إلى الشاشة الرئيسية»</b> (Add to Home Screen).</li>
        <li>اضغط <b>«إضافة»</b> فوق، والأيقونة بتظهر في الشاشة زي أي تطبيق.</li></ul>`;
    } else {
      h += `<ul><li>افتح الرابط في <b>Chrome</b>.</li>
        <li>اضغط النقاط التلاتة <b>⋮</b> فوق على اليمين.</li>
        <li>اختار <b>«تثبيت التطبيق»</b> أو <b>«إضافة إلى الشاشة الرئيسية»</b>.</li>
        <li>اضغط <b>«تثبيت»</b>، والأيقونة بتظهر مع تطبيقاتك.</li></ul>`;
    }
    h += '<p class="hint">التطبيق ما بياخد مساحة تقريباً، وبيتحدّث براهو.</p><button class="btn primary" id="okInst">تمام</button>';
    openModal(h);
    $('#okInst').onclick = closeModal;
    const c = $('#cpApp'); if (c) c.onclick = () => navigator.clipboard?.writeText(url).then(() => toast('اتنسخ الرابط ✔'), () => toast(url));
  }
  async function install() {
    if (deferred) { deferred.prompt(); const r = await deferred.userChoice; deferred = null; if (r.outcome === 'accepted') { $('#installHint').classList.add('hidden'); toast('🎉 اتنزّل! لقاه في شاشة الموبايل'); } return; }
    installSteps();
  }
  if (!standalone) {
    const h = $('#installHint'); h.classList.remove('hidden');
    h.innerHTML = '<button class="btn small primary" id="instBtn">📲 نزّل التطبيق على موبايلك</button>';
    $('#instBtn').onclick = install;
  }
  window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); deferred = e; });
  window.addEventListener('appinstalled', () => { $('#installHint').classList.add('hidden'); deferred = null; });
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('./sw.js').catch(() => {});

  // ===== البداية =====
  $('#nameInput').value = store.name;
  renderQuickChat();
  const rc = (QS.get('r') || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  if (rc) {
    $('#codeInput').value = rc;
    if (store.name) joinTable(rc);
    else toast('اكتب اسمك واضغط «ادخل» عشان تقعد في الطاولة');
  } else if (store.room) joinTable(store.room);
  window.addEventListener('pagehide', () => { if (net && net.mode === 'host') closeNet(); });
})();
