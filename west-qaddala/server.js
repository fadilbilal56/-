'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');
const { WebSocketServer } = require('ws');
const { Game } = require('./game');

const PORT = process.env.PORT || 3000;
const PUBLIC = path.join(__dirname, 'public');
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.webmanifest': 'application/manifest+json', '.json': 'application/json'
};

const server = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split('?')[0]);
  if (p === '/' || p.startsWith('/r/')) p = '/index.html';
  const file = path.join(PUBLIC, path.normalize(p));
  if (!file.startsWith(PUBLIC)) { res.writeHead(403); return res.end(); }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); return res.end('Not found'); }
    res.writeHead(200, {
      'Content-Type': MIME[path.extname(file)] || 'application/octet-stream',
      'Cache-Control': p === '/sw.js' || p === '/index.html' ? 'no-cache' : 'public, max-age=3600'
    });
    res.end(data);
  });
});

const wss = new WebSocketServer({ server });
const rooms = new Map();
const BOT_NAMES = ['ود البلد', 'حاج أحمد', 'أبو سيك', 'عم الطيب', 'ست النفر', 'الأستاذ'];

function code() {
  const A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  let c;
  do { c = Array.from({ length: 5 }, () => A[Math.floor(Math.random() * A.length)]).join(''); } while (rooms.has(c));
  return c;
}

function createRoom(isPublic) {
  const room = { code: code(), isPublic, seats: [null, null, null, null], game: new Game(), chat: [], timer: null, created: Date.now() };
  rooms.set(room.code, room);
  return room;
}

const humans = room => room.seats.filter(s => s && !s.bot);
const send = (ws, msg) => { if (ws && ws.readyState === 1) ws.send(JSON.stringify(msg)); };

function broadcast(room) {
  room.seats.forEach((p, seat) => {
    if (!p || p.bot || !p.ws) return;
    send(p.ws, {
      t: 'state',
      room: { code: room.code, isPublic: room.isPublic, hostSeat: seatOf(room, room.hostId) },
      you: seat,
      players: room.seats.map(s => s && { name: s.name, bot: !!s.bot, online: s.bot || (s.ws && s.ws.readyState === 1) }),
      game: room.game.viewFor(seat)
    });
  });
}

function seatOf(room, id) { return room.seats.findIndex(s => s && s.id === id); }

// تشغيل الكمبيوتر أو اللاعب الغايب
function tick(room) {
  clearTimeout(room.timer);
  const g = room.game;
  if (g.phase === 'playing' && g.trick.length === 4) {
    room.timer = setTimeout(() => { g.collectTrick(); broadcast(room); tick(room); }, 1300);
    return;
  }
  if (!['bidding', 'trump', 'playing'].includes(g.phase)) return;
  const p = room.seats[g.turn];
  if (!p) return;
  const away = !p.bot && (!p.ws || p.ws.readyState !== 1);
  if (!p.bot && !away) return;
  room.timer = setTimeout(() => {
    const s = g.turn;
    if (g.phase === 'bidding') g.bid(s, g.botBid(s));
    else if (g.phase === 'trump') g.chooseTrump(s, g.botTrump(s));
    else if (g.phase === 'playing') g.play(s, g.botPlay(s));
    broadcast(room); tick(room);
  }, away ? 2500 : 800 + Math.random() * 500);
}

function makeBot(room, i) {
  const used = room.seats.filter(Boolean).map(x => x.name);
  const name = BOT_NAMES.find(n => !used.includes(n)) || 'كمبيوتر';
  room.seats[i] = { id: 'bot' + i + Date.now(), name, bot: true };
}
function fillBots(room) { room.seats.forEach((s, i) => { if (!s) makeBot(room, i); }); }

function startGame(room) {
  fillBots(room);
  room.game = new Game();
  room.game.startRound();
  broadcast(room); tick(room);
}

function join(ws, room, name, seatWanted) {
  let seat = seatOf(room, ws.id);
  if (seat === -1) {
    seat = seatWanted != null && (!room.seats[seatWanted] || room.seats[seatWanted].bot) ? seatWanted : room.seats.findIndex(s => !s);
    if (seat === -1) seat = room.seats.findIndex(s => s && s.bot); // نأخذ مكان كمبيوتر
    if (seat === -1) return send(ws, { t: 'error', msg: 'الطاولة مليانة' });
    room.seats[seat] = { id: ws.id, name, ws };
  } else {
    room.seats[seat].ws = ws;
    room.seats[seat].name = name || room.seats[seat].name;
  }
  if (!room.hostId || !humans(room).some(h => h.id === room.hostId)) room.hostId = ws.id;
  ws.room = room.code;
  broadcast(room);
  // غرفة عامة: تبدأ تلقائي لما تكتمل
  if (room.isPublic && room.game.phase === 'lobby' && room.seats.every(s => s && !s.bot)) startGame(room);
  tick(room);
}

wss.on('connection', ws => {
  ws.isAlive = true;
  ws.on('pong', () => (ws.isAlive = true));
  ws.on('message', raw => {
    let m; try { m = JSON.parse(raw); } catch { return; }
    const name = String(m.name || 'لاعب').slice(0, 16);
    if (m.t === 'hello') { ws.id = String(m.id || Math.random()).slice(0, 40); return; }
    if (!ws.id) return;
    const room = rooms.get(ws.room);
    const seat = room ? seatOf(room, ws.id) : -1;
    const g = room && room.game;
    let err = null;
    switch (m.t) {
      case 'create': { const r = createRoom(false); join(ws, r, name); break; }
      case 'join': {
        const r = rooms.get(String(m.code || '').toUpperCase());
        if (!r) return send(ws, { t: 'error', msg: 'الغرفة ما موجودة أو انتهت' });
        join(ws, r, name, m.seat); break;
      }
      case 'quick': {
        let r = [...rooms.values()].find(x => x.isPublic && x.game.phase === 'lobby' && x.seats.some(s => !s));
        if (!r) r = createRoom(true);
        join(ws, r, name); break;
      }
      case 'solo': { const r = createRoom(false); join(ws, r, name); startGame(r); break; }
      case 'leave': {
        if (room && seat >= 0) {
          if (g.phase === 'lobby') room.seats[seat] = null;
          else room.seats[seat] = { id: 'bot' + seat + Date.now(), name: room.seats[seat].name + ' (كمبيوتر)', bot: true };
          ws.room = null; broadcast(room); tick(room);
        }
        break;
      }
      case 'sit': {
        if (room && seat >= 0 && g.phase === 'lobby' && m.seat >= 0 && m.seat < 4 && !room.seats[m.seat]) {
          room.seats[m.seat] = room.seats[seat]; room.seats[seat] = null; broadcast(room);
        }
        break;
      }
      case 'bot': {
        if (room && room.hostId === ws.id && g.phase === 'lobby' && m.seat >= 0 && m.seat < 4) {
          if (!room.seats[m.seat]) makeBot(room, m.seat);
          else if (room.seats[m.seat].bot) room.seats[m.seat] = null;
          broadcast(room);
        }
        break;
      }
      case 'start': if (room && room.hostId === ws.id && g.phase === 'lobby') startGame(room); break;
      case 'bid': if (room) err = g.bid(seat, Number(m.v) || 0); break;
      case 'trump': if (room) err = g.chooseTrump(seat, m.s); break;
      case 'play': if (room) err = g.play(seat, m.c); break;
      case 'next':
        if (room && g.phase === 'roundEnd') { g.startRound(); }
        else if (room && g.phase === 'gameEnd' && room.hostId === ws.id) { const sc = g; room.game = new Game(sc.rules); room.game.startRound(); }
        break;
      case 'chat': {
        if (room && seat >= 0) {
          const text = String(m.text || '').slice(0, 80);
          room.seats.forEach(p => p && !p.bot && send(p.ws, { t: 'chat', seat, text }));
        }
        return;
      }
      default: return;
    }
    if (err) send(ws, { t: 'error', msg: err });
    if (room && ['bid', 'trump', 'play', 'next'].includes(m.t)) { broadcast(room); tick(room); }
  });
  ws.on('close', () => {
    const room = rooms.get(ws.room);
    if (!room) return;
    const seat = seatOf(room, ws.id);
    if (seat >= 0 && room.seats[seat].ws === ws) {
      if (room.game.phase === 'lobby') {
        room.seats[seat].ws = null;
        // نخلي المقعد دقيقة لو رجع
        setTimeout(() => { const s = seatOf(room, ws.id); if (s >= 0 && !room.seats[s].ws && room.game.phase === 'lobby') { room.seats[s] = null; broadcast(room); } }, 60000);
      }
      broadcast(room); tick(room);
    }
  });
});

// نظافة: قطع الاتصالات الميتة وحذف الغرف الفاضية
setInterval(() => {
  wss.clients.forEach(ws => { if (!ws.isAlive) return ws.terminate(); ws.isAlive = false; ws.ping(); });
  for (const [c, r] of rooms) {
    const online = r.seats.some(s => s && !s.bot && s.ws && s.ws.readyState === 1);
    if (!online && Date.now() - (r.lastOnline || r.created) > 30 * 60000) { clearTimeout(r.timer); rooms.delete(c); }
    if (online) r.lastOnline = Date.now();
  }
}, 30000);

server.listen(PORT, () => console.log('ويست قدالة شغال على http://localhost:' + PORT));
