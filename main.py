from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Ajedrez</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      background: linear-gradient(135deg, #1a0000, #3d0a0a, #1c0505);
      font-family: 'Segoe UI', system-ui, sans-serif;
      color: #fff;
      padding: 1rem;
    }

    h1 {
      font-size: clamp(1.8rem, 4vw, 2.8rem);
      font-weight: 800;
      letter-spacing: -1px;
      background: linear-gradient(90deg, #f87171, #fb923c, #fbbf24);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
      margin-bottom: 0.5rem;
    }

    #status {
      font-size: 1rem;
      color: rgba(255,255,255,0.75);
      margin-bottom: 1rem;
      min-height: 1.4em;
      text-align: center;
    }

    #board-wrap {
      position: relative;
    }

    #board {
      display: grid;
      grid-template-columns: repeat(8, 1fr);
      grid-template-rows: repeat(8, 1fr);
      width: min(90vw, 90vh, 560px);
      height: min(90vw, 90vh, 560px);
      border: 3px solid #c0392b;
      border-radius: 4px;
      overflow: hidden;
      box-shadow: 0 8px 40px rgba(0,0,0,0.6);
    }

    .cell {
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      position: relative;
      user-select: none;
    }
    .cell.light { background: #f0d9b5; }
    .cell.dark  { background: #b58863; }
    .cell.selected   { background: #f6f669 !important; }
    .cell.legal-move::after {
      content: '';
      width: 30%;
      height: 30%;
      border-radius: 50%;
      background: rgba(0,0,0,0.25);
      position: absolute;
    }
    .cell.legal-capture::after {
      content: '';
      width: 90%;
      height: 90%;
      border-radius: 50%;
      border: 5px solid rgba(0,0,0,0.22);
      position: absolute;
      background: transparent;
    }
    .cell.in-check { background: #e74c3c !important; }

    .piece {
      font-size: clamp(1.4rem, 3.5vw, 2.4rem);
      line-height: 1;
      pointer-events: none;
      z-index: 1;
    }

    #controls {
      margin-top: 1rem;
      display: flex;
      gap: 0.75rem;
      align-items: center;
      flex-wrap: wrap;
      justify-content: center;
    }

    button {
      padding: 0.55rem 1.4rem;
      border: none;
      border-radius: 8px;
      font-size: 1rem;
      font-weight: 600;
      cursor: pointer;
      transition: opacity .15s;
    }
    button:hover { opacity: 0.85; }

    #btn-play {
      background: linear-gradient(90deg, #e74c3c, #e67e22);
      color: #fff;
      font-size: 1.1rem;
      padding: 0.7rem 2rem;
    }

    #btn-restart {
      background: rgba(255,255,255,0.12);
      color: #fff;
      border: 1px solid rgba(255,255,255,0.25);
    }

    #mode-label {
      color: rgba(255,255,255,0.6);
      font-size: 0.9rem;
    }

    select {
      padding: 0.5rem 0.8rem;
      border-radius: 8px;
      background: rgba(255,255,255,0.1);
      color: #fff;
      border: 1px solid rgba(255,255,255,0.25);
      font-size: 0.95rem;
    }
    select option { background: #3d0a0a; color: #fff; }

    #splash {
      position: absolute;
      inset: 0;
      background: rgba(15,0,0,0.82);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 1.2rem;
      z-index: 10;
      border-radius: 2px;
    }
    #splash h2 {
      font-size: 2rem;
      background: linear-gradient(90deg, #f87171, #fbbf24);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }
  </style>
</head>
<body>
  <h1>♟ Ajedrez</h1>
  <div id="status">Elige el modo y pulsa Jugar</div>

  <div id="board-wrap">
    <div id="board"></div>
    <div id="splash">
      <h2>♟ Ajedrez</h2>
      <div style="display:flex;flex-direction:column;gap:.6rem;align-items:center">
        <label id="mode-label">Modo de juego</label>
        <select id="mode-select">
          <option value="pvp">2 Jugadores (local)</option>
          <option value="bot">vs Bot (movimientos aleatorios)</option>
        </select>
      </div>
      <button id="btn-play">Jugar</button>
    </div>
  </div>

  <div id="controls" style="display:none">
    <button id="btn-restart">↺ Nueva partida</button>
  </div>

<script>
// ── Constantes ──────────────────────────────────────────────────────────────
const PIECES = {
  wK:'♔', wQ:'♕', wR:'♖', wB:'♗', wN:'♘', wP:'♙',
  bK:'♚', bQ:'♛', bR:'♜', bB:'♝', bN:'♞', bP:'♟'
};

const INIT_BOARD = [
  ['bR','bN','bB','bQ','bK','bB','bN','bR'],
  ['bP','bP','bP','bP','bP','bP','bP','bP'],
  [null,null,null,null,null,null,null,null],
  [null,null,null,null,null,null,null,null],
  [null,null,null,null,null,null,null,null],
  [null,null,null,null,null,null,null,null],
  ['wP','wP','wP','wP','wP','wP','wP','wP'],
  ['wR','wN','wB','wQ','wK','wB','wN','wR'],
];

// ── Estado global ────────────────────────────────────────────────────────────
let board, turn, selected, legalMovesCache, gameOver, mode;
let castling; // {wK, wQ, bK, bQ} – derechos de enroque
let enPassant; // [r,c] casilla al paso o null
let botTimeout = null;

// ── Utilidades ───────────────────────────────────────────────────────────────
const color  = p => p ? p[0] : null;
const type   = p => p ? p.slice(1) : null;
const enemy  = c => c === 'w' ? 'b' : 'w';
const cloneBoard = b => b.map(r => [...r]);

function inBounds(r,c){ return r>=0&&r<8&&c>=0&&c<8; }

// ── Generación de movimientos pseudo-legales ─────────────────────────────────
function pseudoMoves(b, r, c, castl, ep) {
  const p = b[r][c];
  if (!p) return [];
  const col = color(p), t = type(p);
  const moves = [];
  const add = (nr, nc, flags={}) => { if(inBounds(nr,nc)) moves.push({r:nr,c:nc,...flags}); };

  if (t === 'P') {
    const dir = col === 'w' ? -1 : 1;
    const startRow = col === 'w' ? 6 : 1;
    // avanzar
    if (inBounds(r+dir,c) && !b[r+dir][c]) {
      add(r+dir, c);
      if (r === startRow && !b[r+2*dir][c]) add(r+2*dir, c, {twoStep:true});
    }
    // capturas
    for (const dc of [-1,1]) {
      if (inBounds(r+dir,c+dc)) {
        if (b[r+dir][c+dc] && color(b[r+dir][c+dc]) !== col) add(r+dir,c+dc);
        if (ep && ep[0]===r+dir && ep[1]===c+dc) add(r+dir,c+dc,{enPassant:true});
      }
    }
    return moves;
  }

  if (t === 'N') {
    for (const [dr,dc] of [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]]) {
      const nr=r+dr, nc=c+dc;
      if (inBounds(nr,nc) && color(b[nr][nc]) !== col) add(nr,nc);
    }
    return moves;
  }

  const slides = {
    B: [[1,1],[1,-1],[-1,1],[-1,-1]],
    R: [[1,0],[-1,0],[0,1],[0,-1]],
    Q: [[1,1],[1,-1],[-1,1],[-1,-1],[1,0],[-1,0],[0,1],[0,-1]],
  };

  if (slides[t]) {
    for (const [dr,dc] of slides[t]) {
      let nr=r+dr, nc=c+dc;
      while(inBounds(nr,nc)) {
        if (!b[nr][nc]) { add(nr,nc); nr+=dr; nc+=dc; }
        else { if (color(b[nr][nc]) !== col) add(nr,nc); break; }
      }
    }
    return moves;
  }

  if (t === 'K') {
    for (const [dr,dc] of [[1,1],[1,-1],[-1,1],[-1,-1],[1,0],[-1,0],[0,1],[0,-1]]) {
      const nr=r+dr,nc=c+dc;
      if (inBounds(nr,nc) && color(b[nr][nc]) !== col) add(nr,nc);
    }
    // enroque
    if (castl) {
      const row = col==='w'?7:0;
      if (r===row && c===4) {
        if (castl[col+'K'] && !b[row][5] && !b[row][6]) add(row,6,{castle:'K'});
        if (castl[col+'Q'] && !b[row][3] && !b[row][2] && !b[row][1]) add(row,2,{castle:'Q'});
      }
    }
    return moves;
  }
  return moves;
}

// ── ¿Está el rey de color `col` en jaque? ────────────────────────────────────
function isInCheck(b, col) {
  let kr=-1, kc=-1;
  for(let r=0;r<8;r++) for(let c=0;c<8;c++) if(b[r][c]===col+'K'){kr=r;kc=c;}
  if(kr<0) return true; // no debería pasar
  const opp = enemy(col);
  for(let r=0;r<8;r++) for(let c=0;c<8;c++) {
    if(color(b[r][c])===opp) {
      for(const m of pseudoMoves(b,r,c,null,null)) if(m.r===kr&&m.c===kc) return true;
    }
  }
  return false;
}

// ── Aplica un movimiento en un tablero (inmutable) ───────────────────────────
function applyMove(b, from, to, castl, ep) {
  const nb = cloneBoard(b);
  const p  = nb[from.r][from.c];
  const col = color(p), t = type(p);
  const nc2 = {...(castl||{})};
  let newEp = null;

  // mover pieza
  nb[to.r][to.c] = p;
  nb[from.r][from.c] = null;

  // al paso: quitar peón capturado
  if (to.enPassant) nb[from.r][to.c] = null;

  // peón al doble paso
  if (to.twoStep) newEp = [from.r + (to.r - from.r)/2, from.c];

  // promoción automática a reina
  if (t==='P' && (to.r===0||to.r===7)) nb[to.r][to.c] = col+'Q';

  // enroque: mover torre
  if (to.castle) {
    const row = col==='w'?7:0;
    if (to.castle==='K') { nb[row][5]=nb[row][7]; nb[row][7]=null; }
    else                 { nb[row][3]=nb[row][0]; nb[row][0]=null; }
  }

  // actualizar derechos de enroque
  if (t==='K') { nc2[col+'K']=false; nc2[col+'Q']=false; }
  if (p==='wR') { if(from.r===7&&from.c===7) nc2.wK=false; if(from.r===7&&from.c===0) nc2.wQ=false; }
  if (p==='bR') { if(from.r===0&&from.c===7) nc2.bK=false; if(from.r===0&&from.c===0) nc2.bQ=false; }

  return {board:nb, castling:nc2, enPassant:newEp};
}

// ── Movimientos legales (filtran los que dejan al rey en jaque) ──────────────
function legalMoves(b, r, c, castl, ep) {
  const col = color(b[r][c]);
  const pseudo = pseudoMoves(b,r,c,castl,ep);
  const legal = [];
  for (const m of pseudo) {
    // para enroque: verificar que el rey no pase por casillas atacadas
    if (m.castle) {
      const row = col==='w'?7:0;
      if (isInCheck(b, col)) continue;
      const midC = m.castle==='K'?5:3;
      const nb2 = cloneBoard(b); nb2[row][midC]=b[row][4]; nb2[row][4]=null;
      if (isInCheck(nb2, col)) continue;
    }
    const {board:nb} = applyMove(b, {r,c}, m, castl, ep);
    if (!isInCheck(nb, col)) legal.push(m);
  }
  return legal;
}

// ── Todos los movimientos legales de un color ────────────────────────────────
function allLegalMoves(b, col, castl, ep) {
  const all = [];
  for(let r=0;r<8;r++) for(let c=0;c<8;c++) {
    if(color(b[r][c])===col) {
      for(const m of legalMoves(b,r,c,castl,ep)) all.push({from:{r,c},to:m});
    }
  }
  return all;
}

// ── Render ───────────────────────────────────────────────────────────────────
function renderBoard() {
  const boardEl = document.getElementById('board');
  boardEl.innerHTML = '';
  const inCheckKing = isInCheck(board, turn) ? findKing(board, turn) : null;

  for (let r=0;r<8;r++) for(let c=0;c<8;c++) {
    const cell = document.createElement('div');
    cell.className = 'cell ' + ((r+c)%2===0 ? 'light' : 'dark');
    cell.dataset.r = r; cell.dataset.c = c;

    if (selected && selected.r===r && selected.c===c) cell.classList.add('selected');
    if (inCheckKing && inCheckKing.r===r && inCheckKing.c===c) cell.classList.add('in-check');

    if (legalMovesCache && selected) {
      const isLegal = legalMovesCache.find(m=>m.r===r&&m.c===c);
      if (isLegal) {
        cell.classList.add(board[r][c] ? 'legal-capture' : 'legal-move');
      }
    }

    if (board[r][c]) {
      const span = document.createElement('span');
      span.className = 'piece';
      span.textContent = PIECES[board[r][c]];
      cell.appendChild(span);
    }

    cell.addEventListener('click', onCellClick);
    boardEl.appendChild(cell);
  }
}

function findKing(b, col) {
  for(let r=0;r<8;r++) for(let c=0;c<8;c++) if(b[r][c]===col+'K') return {r,c};
  return null;
}

function setStatus(msg) { document.getElementById('status').textContent = msg; }

// ── Lógica de clicks ─────────────────────────────────────────────────────────
function onCellClick(e) {
  if (gameOver) return;
  if (mode==='bot' && turn==='b') return; // esperar al bot

  const r = +e.currentTarget.dataset.r;
  const c = +e.currentTarget.dataset.c;

  if (selected) {
    const move = legalMovesCache.find(m=>m.r===r&&m.c===c);
    if (move) {
      doMove({r:selected.r,c:selected.c}, move);
      return;
    }
  }

  // seleccionar pieza propia
  if (board[r][c] && color(board[r][c])===turn) {
    selected = {r,c};
    legalMovesCache = legalMoves(board,r,c,castling,enPassant);
    renderBoard();
  } else {
    selected = null;
    legalMovesCache = null;
    renderBoard();
  }
}

// ── Ejecutar movimiento ──────────────────────────────────────────────────────
function doMove(from, to) {
  const result = applyMove(board, from, to, castling, enPassant);
  board    = result.board;
  castling = result.castling;
  enPassant= result.enPassant;
  selected = null;
  legalMovesCache = null;
  turn = enemy(turn);
  checkGameState();
}

function checkGameState() {
  const moves = allLegalMoves(board, turn, castling, enPassant);
  const inCheck = isInCheck(board, turn);
  const colorName = turn==='w' ? 'Blancas' : 'Negras';

  if (moves.length === 0) {
    gameOver = true;
    if (inCheck) {
      const winner = turn==='w'?'Negras':'Blancas';
      setStatus(`♚ ¡Jaque mate! Ganan las ${winner}`);
    } else {
      setStatus('½ Tablas por ahogado');
    }
  } else if (inCheck) {
    setStatus(`¡Jaque! Turno de las ${colorName}`);
  } else {
    setStatus(`Turno de las ${colorName}`);
  }
  renderBoard();

  if (!gameOver && mode==='bot' && turn==='b') {
    botTimeout = setTimeout(botMove, 500);
  }
}

// ── Bot: movimiento aleatorio ─────────────────────────────────────────────────
function botMove() {
  const moves = allLegalMoves(board, 'b', castling, enPassant);
  if (moves.length === 0) return;
  const m = moves[Math.floor(Math.random()*moves.length)];
  doMove(m.from, m.to);
}

// ── Inicializar partida ──────────────────────────────────────────────────────
function startGame() {
  if (botTimeout) { clearTimeout(botTimeout); botTimeout=null; }
  board      = INIT_BOARD.map(r=>[...r]);
  turn       = 'w';
  selected   = null;
  legalMovesCache = null;
  gameOver   = false;
  castling   = {wK:true,wQ:true,bK:true,bQ:true};
  enPassant  = null;
  mode       = document.getElementById('mode-select').value;
  setStatus('Turno de las Blancas');
  renderBoard();
}

// ── Botones ──────────────────────────────────────────────────────────────────
document.getElementById('btn-play').addEventListener('click', () => {
  document.getElementById('splash').style.display='none';
  document.getElementById('controls').style.display='flex';
  startGame();
});

document.getElementById('btn-restart').addEventListener('click', () => {
  document.getElementById('splash').style.display='flex';
  document.getElementById('controls').style.display='none';
  if (botTimeout) { clearTimeout(botTimeout); botTimeout=null; }
});
</script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def read_root():
    return HTML
