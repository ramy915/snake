#!/usr/bin/env python3
"""Terminal Snake — a single-file game using only the standard library.

Controls: arrow keys or WASD to move, P to pause, Q to quit.
Run:      python3 snake.py
"""
import curses
import random

SPEED_START_MS = 120  # lower is faster
SPEED_MIN_MS = 50

DIRS = {
    curses.KEY_UP: (-1, 0), ord("w"): (-1, 0),
    curses.KEY_DOWN: (1, 0), ord("s"): (1, 0),
    curses.KEY_LEFT: (0, -1), ord("a"): (0, -1),
    curses.KEY_RIGHT: (0, 1), ord("d"): (0, 1),
}


def place_food(snake, h, w):
    free = [(y, x) for y in range(1, h - 1) for x in range(1, w - 1) if (y, x) not in snake]
    return random.choice(free) if free else None


def play(scr):
    curses.curs_set(0)
    scr.keypad(True)
    h, w = scr.getmaxyx()
    if h < 10 or w < 20:
        raise SystemExit("Terminal too small: need at least 20x10.")

    cy, cx = h // 2, w // 2
    snake = [(cy, cx), (cy, cx - 1), (cy, cx - 2)]
    direction = (0, 1)
    food = place_food(snake, h, w)
    score, speed, paused = 0, SPEED_START_MS, False

    while True:
        scr.erase()
        scr.border()
        scr.addstr(0, 2, f" Score: {score} ")
        if food:
            scr.addch(food[0], food[1], "*")
        for i, (y, x) in enumerate(snake):
            scr.addch(y, x, "@" if i == 0 else "o")
        if paused:
            scr.addstr(h // 2, max(1, w // 2 - 4), " PAUSED ")
        scr.refresh()

        scr.timeout(speed)
        key = scr.getch()
        if key in (ord("q"), ord("Q")):
            return score
        if key in (ord("p"), ord("P")):
            paused = not paused
        if paused:
            continue
        new_dir = DIRS.get(key)
        # Ignore reversing straight into yourself.
        if new_dir and (new_dir[0] != -direction[0] or new_dir[1] != -direction[1]):
            direction = new_dir

        head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
        hit_wall = head[0] in (0, h - 1) or head[1] in (0, w - 1)
        if hit_wall or head in snake[:-1]:
            return score

        snake.insert(0, head)
        if head == food:
            score += 1
            speed = max(SPEED_MIN_MS, speed - 3)
            food = place_food(snake, h, w)
            if food is None:  # filled the board
                return score
        else:
            snake.pop()


def main():
    best = 0
    while True:
        score = curses.wrapper(play)
        best = max(best, score)
        print(f"Game over! Score: {score}  Best: {best}")
        if input("Play again? [y/N] ").strip().lower() != "y":
            break


if __name__ == "__main__":
    main()
