// منطق الطاولة: بيشتغل في موبايل صاحب الطاولة (بدل السيرفر)
'use strict';
(() => {
  const BOT_NAMES = ['ود البلد', 'حاج أحمد', 'أبو سيك', 'عم الطيب', 'ست النفر', 'الأستاذ'];

  class Room {
    // sendTo(clientId, msg)
    constructor(code, isPublic, sendTo) {
      this.code = code; this.isPublic = isPublic; this.sendTo = sendTo;
      this.seats = [null, null, null, null];
      this.online = new Set();
      this.game = new WQ.Game();
      this.timer = null;
      this.hostId = null;
    }
    seatOf(id) { return this.seats.findIndex(s => s && s.id === id); }
    joinable() { return this.game.phase === 'lobby' && this.seats.some(s => !s); }

    makeBot(i) {
      const used = this.seats.filter(Boolean).map(x => x.name);
      this.seats[i] = { id: 'bot' + i + Date.now(), name: BOT_NAMES.find(n => !used.includes(n)) || 'كمبيوتر', bot: true };
    }
    fillBots() { this.seats.forEach((s, i) => { if (!s) this.makeBot(i); }); }

    broadcast() {
      const players = this.seats.map(s => s && { name: s.name, bot: !!s.bot, online: s.bot || this.online.has(s.id), pid: !s.bot && this.online.has(s.id) ? s.pid || null : null, mic: !!s.mic });
      const hostSeat = this.seatOf(this.hostId);
      this.seats.forEach((p, seat) => {
        if (!p || p.bot || !this.online.has(p.id)) return;
        this.sendTo(p.id, { t: 'state', room: { code: this.code, isPublic: this.isPublic, hostSeat }, you: seat, players, game: this.game.viewFor(seat) });
      });
    }

    tick() {
      clearTimeout(this.timer);
      const g = this.game;
      if (g.phase === 'playing' && g.trick.length === 4) {
        this.timer = setTimeout(() => { g.collectTrick(); this.broadcast(); if (g.phase === 'roundEnd' || g.phase === 'gameEnd') this.botReact(); this.tick(); }, 1300);
        return;
      }
      if (!['bidding', 'trump', 'playing'].includes(g.phase)) return;
      const p = this.seats[g.turn];
      if (!p) return;
      const away = !p.bot && !this.online.has(p.id);
      if (!p.bot && !away) return;
      this.timer = setTimeout(() => {
        const s = g.turn;
        if (g.phase === 'bidding') g.bid(s, g.botBid(s));
        else if (g.phase === 'trump') g.chooseTrump(s, g.botTrump(s));
        else if (g.phase === 'playing') g.play(s, g.botPlay(s));
        this.broadcast(); this.tick();
      }, away ? 2500 : 800 + Math.random() * 500);
    }

    // ستيكر من الكمبيوتر بعد الجولة: 0 سيك، 1 ماسورة، 3 بل شديد، 4 زميل موية نار، 5 الليلة إلا تطير
    sticker(seat, stk) {
      this.seats.forEach(p => p && !p.bot && this.online.has(p.id) && this.sendTo(p.id, { t: 'chat', seat, text: '', stk }));
    }
    botReact() {
      const g = this.game, r = g.roundResult; if (!r) return;
      const bt = r.bidder % 2, bots = t => [t, t + 2].filter(s => this.seats[s] && this.seats[s].bot);
      let seat = -1, stk = -1;
      const sweep = r.teamTricks.indexOf(13);
      if (g.phase === 'gameEnd' && bots(g.winner).length) { seat = bots(g.winner)[0]; stk = 5; }
      else if (sweep >= 0 && bots(sweep).length) { seat = bots(sweep)[0]; stk = 0; }
      else if (!r.made && bots(1 - bt).length) { seat = bots(1 - bt)[0]; stk = r.teamTricks[bt] <= r.bid - 3 ? 3 : 1; }
      else if (r.made && !this.seats[r.bidder].bot && this.seats[(r.bidder + 2) % 4] && this.seats[(r.bidder + 2) % 4].bot) { seat = (r.bidder + 2) % 4; stk = 4; }
      if (seat >= 0) setTimeout(() => this.sticker(seat, stk), 700);
    }

    startGame() {
      this.fillBots();
      this.game = new WQ.Game();
      this.game.startRound();
      this.broadcast(); this.tick();
    }

    join(id, name, seatWanted) {
      this.online.add(id);
      let seat = this.seatOf(id);
      if (seat === -1) {
        seat = seatWanted != null && (!this.seats[seatWanted] || this.seats[seatWanted].bot) ? seatWanted : this.seats.findIndex(s => !s);
        if (seat === -1) seat = this.seats.findIndex(s => s && s.bot);
        if (seat === -1) { this.sendTo(id, { t: 'error', msg: 'الطاولة مليانة' }); return false; }
        this.seats[seat] = { id, name };
      } else if (name) this.seats[seat].name = name;
      if (!this.hostId) this.hostId = id;
      this.broadcast();
      if (this.isPublic && this.game.phase === 'lobby' && this.seats.every(s => s && !s.bot)) this.startGame();
      this.tick();
      return true;
    }

    disconnect(id) {
      this.online.delete(id);
      const seat = this.seatOf(id);
      if (seat >= 0 && this.game.phase === 'lobby') {
        setTimeout(() => { const s = this.seatOf(id); if (s >= 0 && !this.online.has(id) && this.game.phase === 'lobby') { this.seats[s] = null; this.broadcast(); } }, 30000);
      }
      this.broadcast(); this.tick();
    }

    handle(id, m) {
      const g = this.game, seat = this.seatOf(id), isHost = id === this.hostId;
      const name = String(m.name || 'لاعب').slice(0, 16);
      let err = null;
      switch (m.t) {
        case 'probe': this.sendTo(id, { t: 'probe', ok: this.joinable() || seat >= 0 }); return;
        case 'join': this.join(id, name, m.seat); return;
        case 'leave':
          if (seat >= 0) {
            if (g.phase === 'lobby') this.seats[seat] = null;
            else this.seats[seat] = { id: 'bot' + seat + Date.now(), name: this.seats[seat].name + ' (كمبيوتر)', bot: true };
            this.online.delete(id); this.broadcast(); this.tick();
          }
          return;
        case 'sit':
          if (seat >= 0 && g.phase === 'lobby' && m.seat >= 0 && m.seat < 4 && !this.seats[m.seat]) {
            this.seats[m.seat] = this.seats[seat]; this.seats[seat] = null; this.broadcast();
          }
          return;
        case 'bot':
          if (isHost && g.phase === 'lobby' && m.seat >= 0 && m.seat < 4) {
            if (!this.seats[m.seat]) this.makeBot(m.seat);
            else if (this.seats[m.seat].bot) this.seats[m.seat] = null;
            this.broadcast();
          }
          return;
        case 'start': if (isHost && g.phase === 'lobby') this.startGame(); return;
        case 'bid': err = g.bid(seat, Number(m.v) || 0); break;
        case 'trump': err = g.chooseTrump(seat, m.s); break;
        case 'play': err = g.play(seat, m.c); break;
        case 'next':
          if (g.phase === 'roundEnd') g.startRound();
          else if (g.phase === 'gameEnd' && isHost) { this.game = new WQ.Game(g.rules); this.game.startRound(); }
          break;
        case 'voice': // معرّف الاتصال الصوتي وحالة المايك
          if (seat >= 0) { this.seats[seat].pid = String(m.pid || '').slice(0, 64) || null; this.seats[seat].mic = !!m.mic; this.broadcast(); }
          return;
        case 'chat':
          if (seat >= 0) {
            const text = String(m.text || '').slice(0, 80);
            const stk = Number.isInteger(m.stk) && m.stk >= 0 && m.stk < 20 ? m.stk : undefined;
            this.seats.forEach(p => p && !p.bot && this.online.has(p.id) && this.sendTo(p.id, { t: 'chat', seat, text, stk }));
          }
          return;
        default: return;
      }
      if (err) this.sendTo(id, { t: 'error', msg: err });
      this.broadcast(); this.tick();
    }
  }
  self.WQRoom = Room;
})();
