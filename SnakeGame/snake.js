const canvas = document.getElementById('game-canvas');
const ctx = canvas.getContext('2d');

const GRID = 20;
const COLS = canvas.width / GRID;
const ROWS = canvas.height / GRID;

const scoreEl = document.getElementById('score');
const highScoreEl = document.getElementById('high-score');
const levelEl = document.getElementById('level');
const startBtn = document.getElementById('start-btn');
const pauseBtn = document.getElementById('pause-btn');

const COLORS = {
  head: '#4ade80',
  body: '#22c55e',
  bodyDim: '#16a34a',
  food: '#f87171',
  foodGlow: 'rgba(248, 113, 113, 0.4)',
  grid: 'rgba(255,255,255,0.03)',
  text: '#eee',
  overlay: 'rgba(13, 13, 26, 0.85)',
};

let snake, direction, nextDirection, food, score, highScore, level, speed;
let gameLoop = null;
let paused = false;
let gameOver = false;
let started = false;

function init() {
  snake = [
    { x: 10, y: 10 },
    { x: 9, y: 10 },
    { x: 8, y: 10 },
  ];
  direction = { x: 1, y: 0 };
  nextDirection = { x: 1, y: 0 };
  score = 0;
  level = 1;
  speed = 150;
  gameOver = false;
  paused = false;
  highScore = parseInt(localStorage.getItem('snakeHighScore') || '0');
  updateUI();
  spawnFood();
  drawGame();
}

function spawnFood() {
  let pos;
  do {
    pos = {
      x: Math.floor(Math.random() * COLS),
      y: Math.floor(Math.random() * ROWS),
    };
  } while (snake.some(s => s.x === pos.x && s.y === pos.y));
  food = pos;
}

function updateUI() {
  scoreEl.textContent = score;
  highScoreEl.textContent = highScore;
  levelEl.textContent = level;
}

function step() {
  direction = nextDirection;
  const head = { x: snake[0].x + direction.x, y: snake[0].y + direction.y };

  // Wall collision
  if (head.x < 0 || head.x >= COLS || head.y < 0 || head.y >= ROWS) {
    endGame();
    return;
  }

  // Self collision
  if (snake.some(s => s.x === head.x && s.y === head.y)) {
    endGame();
    return;
  }

  snake.unshift(head);

  if (head.x === food.x && head.y === food.y) {
    score += 10 * level;
    if (score > highScore) {
      highScore = score;
      localStorage.setItem('snakeHighScore', highScore);
    }
    level = Math.floor(score / 100) + 1;
    speed = Math.max(60, 150 - (level - 1) * 10);
    updateUI();
    spawnFood();
    // Restart loop at new speed
    clearInterval(gameLoop);
    gameLoop = setInterval(step, speed);
  } else {
    snake.pop();
  }

  drawGame();
}

function drawGame() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  drawGrid();
  drawFood();
  drawSnake();
  if (gameOver) drawOverlay('游戏结束', `得分: ${score}`);
  if (!started) drawOverlay('贪食蛇', '点击"开始游戏"');
  if (paused && !gameOver) drawOverlay('已暂停', '按空格键继续');
}

function drawGrid() {
  ctx.strokeStyle = COLORS.grid;
  ctx.lineWidth = 0.5;
  for (let x = 0; x <= canvas.width; x += GRID) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, canvas.height);
    ctx.stroke();
  }
  for (let y = 0; y <= canvas.height; y += GRID) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(canvas.width, y);
    ctx.stroke();
  }
}

function drawSnake() {
  snake.forEach((seg, i) => {
    const ratio = 1 - (i / snake.length) * 0.5;
    ctx.fillStyle = i === 0 ? COLORS.head : (i % 2 === 0 ? COLORS.body : COLORS.bodyDim);
    const pad = i === 0 ? 1 : 2;
    ctx.beginPath();
    ctx.roundRect(seg.x * GRID + pad, seg.y * GRID + pad, GRID - pad * 2, GRID - pad * 2, i === 0 ? 4 : 3);
    ctx.fill();

    // Eyes on head
    if (i === 0) {
      ctx.fillStyle = '#0d0d1a';
      const eyeSize = 3;
      const ex = direction.x !== 0 ? GRID * 0.6 : GRID * 0.3;
      const ey = direction.y !== 0 ? GRID * 0.6 : GRID * 0.3;
      const offX = direction.x === 1 ? [ex, ex] : direction.x === -1 ? [GRID - ex, GRID - ex] : [GRID * 0.3, GRID * 0.7];
      const offY = direction.y === 1 ? [ey, ey] : direction.y === -1 ? [GRID - ey, GRID - ey] : [GRID * 0.3, GRID * 0.7];
      ctx.beginPath();
      ctx.arc(seg.x * GRID + offX[0], seg.y * GRID + offY[0], eyeSize, 0, Math.PI * 2);
      ctx.arc(seg.x * GRID + offX[1], seg.y * GRID + offY[1], eyeSize, 0, Math.PI * 2);
      ctx.fill();
    }
  });
}

function drawFood() {
  const cx = food.x * GRID + GRID / 2;
  const cy = food.y * GRID + GRID / 2;
  // Glow
  ctx.shadowColor = COLORS.food;
  ctx.shadowBlur = 12;
  ctx.fillStyle = COLORS.food;
  ctx.beginPath();
  ctx.arc(cx, cy, GRID / 2 - 3, 0, Math.PI * 2);
  ctx.fill();
  ctx.shadowBlur = 0;
}

function drawOverlay(title, subtitle) {
  ctx.fillStyle = COLORS.overlay;
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = COLORS.head;
  ctx.font = 'bold 36px Segoe UI';
  ctx.textAlign = 'center';
  ctx.fillText(title, canvas.width / 2, canvas.height / 2 - 20);
  ctx.fillStyle = COLORS.text;
  ctx.font = '18px Segoe UI';
  ctx.fillText(subtitle, canvas.width / 2, canvas.height / 2 + 20);
}

function startGame() {
  if (gameLoop) clearInterval(gameLoop);
  init();
  started = true;
  startBtn.textContent = '重新开始';
  pauseBtn.disabled = false;
  gameLoop = setInterval(step, speed);
}

function togglePause() {
  if (!started || gameOver) return;
  paused = !paused;
  pauseBtn.textContent = paused ? '继续' : '暂停';
  if (paused) {
    clearInterval(gameLoop);
    drawGame();
  } else {
    gameLoop = setInterval(step, speed);
  }
}

function endGame() {
  clearInterval(gameLoop);
  gameLoop = null;
  gameOver = true;
  pauseBtn.disabled = true;
  drawGame();
}

document.addEventListener('keydown', e => {
  switch (e.key) {
    case 'ArrowUp':
    case 'w':
    case 'W':
      if (direction.y !== 1) nextDirection = { x: 0, y: -1 };
      break;
    case 'ArrowDown':
    case 's':
    case 'S':
      if (direction.y !== -1) nextDirection = { x: 0, y: 1 };
      break;
    case 'ArrowLeft':
    case 'a':
    case 'A':
      if (direction.x !== 1) nextDirection = { x: -1, y: 0 };
      break;
    case 'ArrowRight':
    case 'd':
    case 'D':
      if (direction.x !== -1) nextDirection = { x: 1, y: 0 };
      break;
    case ' ':
      e.preventDefault();
      togglePause();
      break;
  }
});

startBtn.addEventListener('click', startGame);
pauseBtn.addEventListener('click', togglePause);

// Initial draw
init();
