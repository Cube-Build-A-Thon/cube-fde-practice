// ---------- Settings ----------

const GRID_SIZE = 20;      // squares per side
const START_DELAY = 150;   // milliseconds between moves at the start
const MIN_DELAY = 70;      // the fastest the snake can go
const BEST_KEY = "snake-best-score";

const DIRECTIONS = {
  ArrowUp: { x: 0, y: -1 },
  ArrowDown: { x: 0, y: 1 },
  ArrowLeft: { x: -1, y: 0 },
  ArrowRight: { x: 1, y: 0 },
};

// ---------- Parts of the page ----------

const canvas = document.getElementById("canvas");
const pen = canvas.getContext("2d");
const scoreText = document.getElementById("score");
const bestText = document.getElementById("best");
const messageText = document.getElementById("message");
const warningText = document.getElementById("warning");

// ---------- What the game remembers ----------

let snake;           // list of squares, head first
let direction;       // the way the snake last moved
let nextDirection;   // the way it will move next
let food;
let score;
let best = loadBest();
let state;           // "ready", "playing", "paused", "over" or "won"
let timer;

// ---------- Starting ----------

function resetGame() {
  const middle = GRID_SIZE / 2;
  snake = [
    { x: middle, y: middle },
    { x: middle - 1, y: middle },
    { x: middle - 2, y: middle },
  ];
  direction = DIRECTIONS.ArrowRight;
  nextDirection = direction;
  score = 0;
  food = placeFood();
}

function startGame() {
  resetGame();
  state = "playing";
  draw();
  scheduleMove();
}

// ---------- Keyboard ----------

function handleKey(event) {
  // Leave browser shortcuts such as Ctrl+R alone.
  if (event.ctrlKey || event.metaKey || event.altKey) return;

  const newDirection = DIRECTIONS[event.key];
  if (newDirection) {
    event.preventDefault(); // stop the arrow keys from scrolling the page
    if (state === "ready") {
      state = "playing";
      scheduleMove();
    }
    // Compare with the last real move, not the last key. Otherwise two quick
    // keys (up, then left) could turn the snake back into itself.
    if (state === "playing" && !isOpposite(newDirection, direction)) {
      nextDirection = newDirection;
    }
  } else if (event.repeat) {
    return; // holding P down must not switch pause on and off
  } else if (event.key.toLowerCase() === "p") {
    togglePause();
  } else if (event.key.toLowerCase() === "r") {
    if (state === "over" || state === "won") startGame();
  }
  draw();
}

function isOpposite(a, b) {
  return a.x + b.x === 0 && a.y + b.y === 0;
}

function togglePause() {
  if (state === "playing") {
    state = "paused";
    clearTimeout(timer);
  } else if (state === "paused") {
    state = "playing";
    scheduleMove();
  }
}

// ---------- Moving ----------

function scheduleMove() {
  clearTimeout(timer); // never have two timers running
  timer = setTimeout(function () {
    moveSnake();
    if (state === "playing") scheduleMove();
  }, getDelay());
}

function getDelay() {
  const level = Math.floor(score / 50);
  return Math.max(MIN_DELAY, START_DELAY - 10 * level);
}

function moveSnake() {
  direction = nextDirection;
  const head = { x: snake[0].x + direction.x, y: snake[0].y + direction.y };

  if (hitsWall(head) || hitsSnake(head)) {
    state = "over";
    draw();
    return;
  }

  snake.unshift(head); // add the new head
  if (sameSquare(head, food)) {
    // Keeping the tail is what makes the snake one block longer.
    score += 10;
    if (score > best) {
      best = score;
      saveBest();
    }
    food = placeFood();
    if (food === null) state = "won";
  } else {
    snake.pop(); // remove the tail, so the length stays the same
  }
  draw();
}

function sameSquare(a, b) {
  return a.x === b.x && a.y === b.y;
}

function hitsWall(square) {
  return square.x < 0 || square.y < 0 || square.x >= GRID_SIZE || square.y >= GRID_SIZE;
}

function hitsSnake(square) {
  // Skip the tail: it moves away in the same step, so its square is free.
  const body = snake.slice(0, -1);
  return body.some((part) => sameSquare(part, square));
}

// ---------- Food ----------

// Returns a random empty square, or null when the snake fills the grid.
function placeFood() {
  const empty = [];
  for (let x = 0; x < GRID_SIZE; x++) {
    for (let y = 0; y < GRID_SIZE; y++) {
      const square = { x: x, y: y };
      if (!snake.some((part) => sameSquare(part, square))) empty.push(square);
    }
  }
  if (empty.length === 0) return null;
  return empty[Math.floor(Math.random() * empty.length)];
}

// ---------- Best score ----------

function loadBest() {
  try {
    const saved = Number(localStorage.getItem(BEST_KEY));
    return Number.isInteger(saved) && saved > 0 ? saved : 0;
  } catch (error) {
    showSaveWarning();
    return 0;
  }
}

function saveBest() {
  try {
    localStorage.setItem(BEST_KEY, String(best));
  } catch (error) {
    showSaveWarning();
  }
}

function showSaveWarning() {
  warningText.textContent = "Your browser is blocking saved data, so the best score cannot be saved.";
}

// ---------- Drawing ----------

function draw() {
  pen.clearRect(0, 0, canvas.width, canvas.height);
  if (food) drawSquare(food, "#ff6b5e");
  snake.forEach((part, index) => drawSquare(part, index === 0 ? "#d4f06a" : "#58b873"));

  scoreText.textContent = score;
  bestText.textContent = best;
  messageText.textContent = getMessage();
}

function drawSquare(square, colour) {
  const size = canvas.width / GRID_SIZE;
  pen.fillStyle = colour;
  pen.fillRect(square.x * size + 1, square.y * size + 1, size - 2, size - 2);
}

function getMessage() {
  if (state === "ready") return "Press an arrow key to start";
  if (state === "paused") return "Paused\nPress P to continue";
  if (state === "over") return "Game over\nFinal score: " + score + "\nPress R to play again";
  if (state === "won") return "You win!\nFinal score: " + score + "\nPress R to play again";
  return "";
}

// ---------- Run ----------

document.addEventListener("keydown", handleKey);
resetGame();
state = "ready";
draw();
