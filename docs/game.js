// منطق لعبة الويست السوداني (4 لاعبين، فريقين، مزايدة على عدد الأكلات، واختيار البوهية/الحكم)
'use strict';
(() => {

const SUITS = ['S', 'H', 'D', 'C']; // سبيت، هارت، ديمن، شريا
const RANKS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]; // 11=J 12=Q 13=K 14=A

const DEFAULT_RULES = {
  minBid: 7,        // أقل طلب
  target: 31,       // نهاية الجيم
  kabootDouble: true // طلب 13 (كبوت) ينحسب دبل
};

function newDeck() {
  const d = [];
  for (const s of SUITS) for (const r of RANKS) d.push(s + r);
  for (let i = d.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [d[i], d[j]] = [d[j], d[i]];
  }
  return d;
}
const suitOf = c => c[0];
const rankOf = c => parseInt(c.slice(1), 10);
const next = s => (s + 1) % 4;
const teamOf = s => s % 2;

function sortHand(h) {
  const order = { S: 0, H: 1, C: 2, D: 3 };
  return h.sort((a, b) => order[suitOf(a)] - order[suitOf(b)] || rankOf(b) - rankOf(a));
}

class Game {
  constructor(rules = {}) {
    this.rules = { ...DEFAULT_RULES, ...rules };
    this.scores = [0, 0];
    this.dealer = Math.floor(Math.random() * 4);
    this.phase = 'lobby';
    this.round = 0;
    this.history = [];
    this.log = [];
  }

  startRound() {
    this.round++;
    this.dealer = next(this.dealer);
    const deck = newDeck();
    this.hands = [0, 1, 2, 3].map(i => sortHand(deck.slice(i * 13, i * 13 + 13)));
    this.phase = 'bidding';
    this.turn = next(this.dealer);
    this.bids = [null, null, null, null]; // null = لسه، 0 = باس، رقم = طلب
    this.passed = [false, false, false, false];
    this.highBid = 0;
    this.bidder = -1;
    this.trump = null;
    this.trick = [];        // [{seat, card}]
    this.lastTrick = null;
    this.tricksWon = [0, 0, 0, 0];
    this.leader = -1;
    this.roundResult = null;
  }

  legalBids(seat) {
    if (this.phase !== 'bidding' || this.turn !== seat) return [];
    const from = Math.max(this.rules.minBid, this.highBid + 1);
    const out = [];
    for (let b = from; b <= 13; b++) out.push(b);
    return out;
  }

  bid(seat, value) {
    if (this.phase !== 'bidding' || this.turn !== seat) return 'مش دورك';
    if (value === 0) {
      this.passed[seat] = true;
      this.bids[seat] = 0;
    } else {
      if (!this.legalBids(seat).includes(value)) return 'طلب غير مسموح';
      this.highBid = value;
      this.bidder = seat;
      this.bids[seat] = value;
    }
    const active = [0, 1, 2, 3].filter(s => !this.passed[s]);
    if (this.highBid === 13 || (this.bidder >= 0 && active.length === 1)) {
      this.phase = 'trump';
      this.turn = this.bidder;
      return null;
    }
    if (active.length === 0) { // الكل باس: نعيد التوزيع
      this.log.push('الكل قال باس، إعادة توزيع');
      this.dealer = (this.dealer + 3) % 4; // نفس الموزع يوزع تاني
      this.startRound();
      this.round--;
      return null;
    }
    let t = next(seat);
    while (this.passed[t]) t = next(t);
    this.turn = t;
    return null;
  }

  chooseTrump(seat, suit) {
    if (this.phase !== 'trump' || seat !== this.bidder) return 'مش دورك';
    if (!SUITS.includes(suit)) return 'بوهية غير صحيحة';
    this.trump = suit;
    this.phase = 'playing';
    this.turn = this.bidder;
    this.leader = this.bidder;
    return null;
  }

  legalCards(seat) {
    if (this.phase !== 'playing' || this.turn !== seat || this.trick.length >= 4) return [];
    const hand = this.hands[seat];
    if (this.trick.length === 0) return hand.slice();
    const led = suitOf(this.trick[0].card);
    const follow = hand.filter(c => suitOf(c) === led);
    return follow.length ? follow : hand.slice();
  }

  trickWinner(trick = this.trick) {
    const led = suitOf(trick[0].card);
    let best = trick[0];
    for (const t of trick.slice(1)) {
      const bs = suitOf(best.card), ts = suitOf(t.card);
      if (ts === bs) { if (rankOf(t.card) > rankOf(best.card)) best = t; }
      else if (ts === this.trump) best = t;
      else if (bs !== this.trump && bs !== led && ts === led) best = t;
    }
    return best.seat;
  }

  play(seat, card) {
    if (!this.legalCards(seat).includes(card)) return 'الورقة دي ما مسموحة';
    this.hands[seat] = this.hands[seat].filter(c => c !== card);
    this.trick.push({ seat, card });
    if (this.trick.length < 4) this.turn = next(seat);
    else this.turn = -1; // في انتظار قفل الأكلة
    return null;
  }

  // تُستدعى بعد مهلة قصيرة عشان اللاعبين يشوفوا الأكلة
  collectTrick() {
    if (this.trick.length !== 4) return;
    const w = this.trickWinner();
    this.tricksWon[w]++;
    this.lastTrick = { cards: this.trick, winner: w };
    this.trick = [];
    this.turn = w;
    this.leader = w;
    if (this.hands.every(h => h.length === 0)) this.endRound();
  }

  endRound() {
    const bt = teamOf(this.bidder), ot = 1 - bt;
    const teamTricks = [this.tricksWon[0] + this.tricksWon[2], this.tricksWon[1] + this.tricksWon[3]];
    const delta = [0, 0];
    const made = teamTricks[bt] >= this.highBid;
    if (made) {
      delta[bt] = teamTricks[bt];
      if (this.highBid === 13 && this.rules.kabootDouble) delta[bt] = 26;
    } else {
      delta[bt] = -this.highBid * (this.highBid === 13 && this.rules.kabootDouble ? 2 : 1);
      delta[ot] = teamTricks[ot];
    }
    this.scores[0] += delta[0];
    this.scores[1] += delta[1];
    this.roundResult = { bidder: this.bidder, bid: this.highBid, trump: this.trump, teamTricks, made, delta };
    this.history.push({ ...this.roundResult, scores: this.scores.slice() });
    const winners = [0, 1].filter(t => this.scores[t] >= this.rules.target);
    if (winners.length) {
      this.winner = winners.length === 2 ? bt : winners[0];
      this.phase = 'gameEnd';
    } else {
      this.phase = 'roundEnd';
    }
  }

  // ===== ذكاء الكمبيوتر =====
  botBid(seat) {
    const h = this.hands[seat];
    let best = 0;
    for (const s of SUITS) {
      const cards = h.filter(c => suitOf(c) === s);
      let est = cards.length - 3 >= 0 ? cards.length - 3 : 0; // ورق البوهية الزايد
      for (const c of h) {
        const r = rankOf(c), cs = suitOf(c);
        if (r === 14) est += 1;
        else if (r === 13 && h.filter(x => suitOf(x) === cs).length >= 2) est += 0.7;
        else if (r === 12 && cs === s) est += 0.5;
      }
      est += 2.5; // مساهمة الشريك المتوقعة
      best = Math.max(best, est);
    }
    const want = Math.floor(best);
    const legal = this.legalBids(seat);
    // ما نزايد فوق شريكنا إلا لو اليد قوية جداً
    if (this.bidder >= 0 && teamOf(this.bidder) === teamOf(seat) && want < this.highBid + 2) return 0;
    return legal.length && want >= legal[0] ? legal[0] : 0;
  }

  botTrump(seat) {
    const h = this.hands[seat];
    let bestS = 'S', bestV = -1;
    for (const s of SUITS) {
      const cs = h.filter(c => suitOf(c) === s);
      const v = cs.length * 2 + cs.reduce((a, c) => a + Math.max(0, rankOf(c) - 10), 0) * 0.5;
      if (v > bestV) { bestV = v; bestS = s; }
    }
    return bestS;
  }

  botPlay(seat) {
    const legal = this.legalCards(seat);
    const byLow = (a, b) => rankOf(a) - rankOf(b);
    const low = arr => arr.slice().sort(byLow)[0];
    const nonTrump = legal.filter(c => suitOf(c) !== this.trump);
    if (this.trick.length === 0) {
      const aces = legal.filter(c => rankOf(c) === 14 && suitOf(c) !== this.trump);
      if (aces.length) return aces[0];
      if (teamOf(seat) === teamOf(this.bidder)) {
        const trumps = legal.filter(c => suitOf(c) === this.trump).sort(byLow);
        if (trumps.length >= 3 && rankOf(trumps[trumps.length - 1]) >= 13) return trumps[trumps.length - 1];
      }
      return low(nonTrump.length ? nonTrump : legal);
    }
    const winnerNow = this.trickWinner();
    const partnerWinning = teamOf(winnerNow) === teamOf(seat);
    const winning = legal.filter(c => this.trickWinner([...this.trick, { seat, card: c }]) === seat);
    if (partnerWinning && (this.trick.length === 3 || rankOf(this.trick.find(t => t.seat === winnerNow).card) >= 13)) {
      return low(nonTrump.length ? nonTrump : legal);
    }
    if (winning.length) {
      if (this.trick.length === 3) return low(winning);
      const high = winning.slice().sort(byLow);
      const nt = high.filter(c => suitOf(c) !== this.trump);
      return nt.length ? nt[nt.length - 1] : high[0];
    }
    return low(nonTrump.length ? nonTrump : legal);
  }

  // ===== ما يشوفه كل لاعب =====
  viewFor(seat) {
    return {
      phase: this.phase,
      round: this.round,
      dealer: this.dealer,
      turn: this.turn,
      hand: seat >= 0 && this.hands ? this.hands[seat] : [],
      handCounts: this.hands ? this.hands.map(h => h.length) : [0, 0, 0, 0],
      bids: this.bids || [null, null, null, null],
      highBid: this.highBid || 0,
      bidder: this.bidder ?? -1,
      trump: this.trump || null,
      trick: this.trick || [],
      lastTrick: this.lastTrick || null,
      tricksWon: this.tricksWon || [0, 0, 0, 0],
      scores: this.scores,
      rules: this.rules,
      legalBids: seat >= 0 && this.hands ? this.legalBids(seat) : [],
      legalCards: seat >= 0 && this.hands ? this.legalCards(seat) : [],
      roundResult: this.roundResult || null,
      winner: this.winner ?? -1,
      history: this.history
    };
  }
}

if (typeof module !== 'undefined' && module.exports) module.exports = { Game, SUITS, suitOf, rankOf, teamOf };
else self.WQ = { Game, SUITS, suitOf, rankOf, teamOf };

})();
