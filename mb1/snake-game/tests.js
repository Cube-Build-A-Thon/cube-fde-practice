// Open tests.html in a browser to run these tests against the real game.js.

let passed = 0;
let failed = 0;

function check(name, ok) {
  if (ok) passed++;
  else failed++;
  const line = document.createElement("li");
  line.textContent = (ok ? "PASS: " : "FAIL: ") + name;
  line.style.color = ok ? "green" : "red";
  document.getElementById("results").append(line);
}

function press(key, options) {
  document.dispatchEvent(new KeyboardEvent("keydown", { key: key, ...options }));
}

// Starts a game with no timer, so each test makes the moves itself.
function newGame() {
  startGame();
  clearTimeout(timer);
  food = { x: 0, y: 0 }; // out of the way
}

function feed() {
  food = { x: snake[0].x + nextDirection.x, y: snake[0].y + nextDirection.y };
  moveSnake();
}

function wait(ms) {
  return new Promise((done) => setTimeout(done, ms));
}

async function runTests() {
  check("start: waits for an arrow key", state === "ready");
  press("p");
  press("r");
  check("start: P and R do nothing", state === "ready");
  press("ArrowUp");
  check("start: an arrow key starts the game", state === "playing");

  // Rules 1 and 2: every direction, and its opposite
  const turns = [
    ["ArrowRight", "ArrowUp", "ArrowLeft"],
    ["ArrowRight", "ArrowDown", "ArrowLeft"],
    ["ArrowUp", "ArrowLeft", "ArrowDown"],
    ["ArrowDown", "ArrowRight", "ArrowUp"],
  ];
  for (const [moving, turn, opposite] of turns) {
    newGame();
    direction = nextDirection = DIRECTIONS[moving];
    press(opposite);
    check("rule 2: moving " + moving + ", " + opposite + " is ignored", nextDirection === DIRECTIONS[moving]);
    press(turn);
    check("rule 1: moving " + moving + ", " + turn + " turns", nextDirection === DIRECTIONS[turn]);
  }
  newGame();
  press("ArrowUp");
  press("ArrowLeft");
  moveSnake();
  check("rule 2: two quick keys cannot reverse the snake", state === "playing" && direction === DIRECTIONS.ArrowUp);

  // Rule 3
  newGame();
  moveSnake();
  check("rule 3: no food, no growth", snake.length === 3 && score === 0);
  feed();
  check("rule 3: food adds one block and 10 points", snake.length === 4 && score === 10);

  // Rule 4
  newGame();
  let neverOnSnake = true;
  for (let i = 0; i < 1000; i++) {
    if (hitsAnyPart(placeFood())) neverOnSnake = false;
  }
  check("rule 4: food is never on the snake (1000 tries)", neverOnSnake);
  fillGridExceptLastSquare();
  check("rule 4: with one empty square, food goes there", sameSquare(placeFood(), { x: 0, y: GRID_SIZE - 1 }));

  // Rule 5
  const delays = [[0, 150], [40, 150], [50, 140], [100, 130], [150, 120], [400, 70], [3000, 70]];
  for (const [points, delay] of delays) {
    score = points;
    check("rule 5: at " + points + " points the delay is " + delay + " ms", getDelay() === delay);
  }

  // Rule 6
  const walls = [["ArrowUp", 10, 0], ["ArrowDown", 10, 19], ["ArrowLeft", 0, 10], ["ArrowRight", 19, 10]];
  for (const [key, x, y] of walls) {
    newGame();
    score = 30;
    snake = [{ x: x, y: y }];
    food = { x: 5, y: 5 };
    nextDirection = DIRECTIONS[key];
    moveSnake();
    check("rule 6: " + key + " into the wall ends the game and shows the score",
      state === "over" && messageText.textContent.includes("Final score: 30"));
  }
  newGame();
  feed();
  feed(); // 5 blocks long
  for (const key of ["ArrowDown", "ArrowLeft", "ArrowUp"]) {
    press(key);
    moveSnake();
  }
  check("rule 6: hitting its own body ends the game", state === "over");
  newGame();
  feed(); // 4 blocks long, so a tight circle follows the tail
  for (const key of ["ArrowDown", "ArrowLeft", "ArrowUp"]) {
    press(key);
    moveSnake();
  }
  check("edge: the square the tail is leaving is safe", state === "playing");

  // Rule 7
  newGame();
  feed();
  press("r");
  check("rule 7: R during a game does nothing", score === 10 && state === "playing");
  state = "over";
  press("r", { ctrlKey: true });
  press("x");
  check("rule 7: Ctrl+R and other keys do not restart", state === "over");
  press("r");
  check("rule 7: R after game over starts again at 0", state === "playing" && score === 0 && snake.length === 3);

  // Rule 8
  best = 0;
  newGame();
  feed();
  check("rule 8: a new best score is saved", localStorage.getItem(BEST_KEY) === "10" && loadBest() === 10);
  best = 500;
  feed();
  check("rule 8: a lower score does not replace the best", best === 500);
  for (const bad of ["abc", "-5", "1.5", ""]) {
    localStorage.setItem(BEST_KEY, bad);
    check('edge: a saved best score of "' + bad + '" becomes 0', loadBest() === 0);
  }
  localStorage.removeItem(BEST_KEY);
  check("edge: no saved best score becomes 0", loadBest() === 0);

  const realSetItem = Storage.prototype.setItem;
  Storage.prototype.setItem = function () { throw new Error("blocked"); };
  best = 0;
  newGame();
  feed();
  Storage.prototype.setItem = realSetItem;
  check("edge: if saving is blocked, the game goes on with a warning",
    state === "playing" && score === 10 && warningText.textContent !== "");

  // Rule 9, with the real timer
  startGame();
  food = { x: 0, y: 0 };
  await wait(400);
  check("timer: the snake moves by itself", snake[0].x > 10);
  press("p");
  const before = JSON.stringify(snake);
  press("ArrowUp");
  await wait(400);
  check("rule 9: P stops the snake", state === "paused" && JSON.stringify(snake) === before);
  check("edge: arrow keys do nothing while paused", nextDirection === DIRECTIONS.ArrowRight);
  press("p");
  check("rule 9: P continues from the same place", state === "playing" && JSON.stringify(snake) === before);
  await wait(400);
  check("rule 9: the snake moves again", JSON.stringify(snake) !== before);
  clearTimeout(timer);
  press("p", { repeat: true });
  check("edge: holding P down does not flicker", state === "playing");
  state = "over";
  press("p");
  check("edge: P on the game over screen does nothing", state === "over");

  // A full grid
  newGame();
  fillGridExceptLastSquare();
  food = { x: 0, y: GRID_SIZE - 1 };
  moveSnake();
  check("edge: filling the grid wins", state === "won" && messageText.textContent.includes("You win"));
  press("r");
  check("edge: R starts again after a win", state === "playing" && score === 0);
}

function hitsAnyPart(square) {
  return snake.some((part) => sameSquare(part, square));
}

// Winds the snake through the grid, leaving only the bottom-left square empty.
// Its head is just above that square, facing down.
function fillGridExceptLastSquare() {
  snake = [];
  for (let x = 0; x < GRID_SIZE; x++) {
    for (let i = 0; i < GRID_SIZE; i++) {
      const y = x % 2 === 0 ? GRID_SIZE - 1 - i : i;
      if (x !== 0 || y !== GRID_SIZE - 1) snake.push({ x: x, y: y });
    }
  }
  direction = nextDirection = DIRECTIONS.ArrowDown;
}

// Keep the player's real best score safe while the tests change it.
const realBest = localStorage.getItem(BEST_KEY);
runTests()
  .catch((error) => check("the tests stopped early: " + error.message, false))
  .finally(() => {
    clearTimeout(timer);
    if (realBest === null) localStorage.removeItem(BEST_KEY);
    else localStorage.setItem(BEST_KEY, realBest);
    document.getElementById("summary").textContent = passed + " passed, " + failed + " failed";
  });
