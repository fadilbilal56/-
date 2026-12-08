const { Game } = require('../docs/game.js');
let games = 0, rounds = 0;
for (let n = 0; n < 300; n++) {
  const g = new Game(); g.startRound();
  let guard = 0;
  while (g.phase !== 'gameEnd' && guard++ < 100000) {
    if (g.phase === 'roundEnd') { rounds++; g.startRound(); continue; }
    const s = g.turn;
    if (g.phase === 'bidding') { if (g.bid(s, g.botBid(s))) throw 'bid'; }
    else if (g.phase === 'trump') { if (g.chooseTrump(s, g.botTrump(s))) throw 'trump'; }
    else if (g.phase === 'playing') {
      if (g.trick.length === 4) { g.collectTrick(); continue; }
      const c = g.botPlay(s); if (g.play(s, c)) throw 'play ' + c;
    }
    const total = g.hands.reduce((a, h) => a + h.length, 0) + g.trick.length + g.tricksWon.reduce((a,b)=>a+b,0)*4;
    if (g.phase === 'playing' && total !== 52) throw 'card count ' + total;
  }
  if (g.phase !== 'gameEnd') throw 'stuck';
  games++;
}
console.log('OK games', games, 'rounds', rounds);
