import random

import pygame

import settings as cfg
from game.entities import Paddle, Ball, Bonus
from game.level import load_level


def _bounce_off_rect(ball: Ball, rect: pygame.Rect) -> None:
    """ Checks if the Ball collides with the given rect and bounces it. """

    # Calculate ball's overlaps and find the smallest one
    overlap_left = ball.rect.right - rect.left
    overlap_right = rect.right - ball.rect.left
    overlap_top = ball.rect.bottom - rect.top
    overlap_bottom = rect.bottom - ball.rect.top

    min_overlap = min(overlap_bottom, overlap_left, overlap_right, overlap_top)

    # Calculate the Ball's final velocities
    if min_overlap == overlap_top and ball.vy > 0:
        ball.rect.bottom = rect.top
        ball.vy *= -1
    elif min_overlap == overlap_bottom and ball.vy < 0:
        ball.rect.top = rect.bottom
        ball.vy *= -1
    elif min_overlap == overlap_left and ball.vx > 0:
        ball.rect.right = rect.left
        ball.vx *= -1
    elif min_overlap == overlap_right and ball.vx < 0:
        ball.rect.left = rect.right
        ball.vx *= -1


def _handle_ball_vs_bricks(ball: Ball, bricks: list, bonuses: list) -> int:
    """ Handles Ball vs Bricks collisions, scoring, and Bonus spawning. """

    scored = 0
    for brick in bricks[:]:
        if not ball.rect.colliderect(brick.rect):
            continue
        _bounce_off_rect(ball, brick.rect)
        if brick.hp == -1:
            continue
        brick.hit()

        if brick.hp <= 0:
            bricks.remove(brick)
            scored += 10

            # Chance to drop a random power-up where the Brick was
            if random.random() < cfg.BONUS_PROBABILITY:
                kind = random.choice(cfg.BONUS_TYPES)
                bonuses.append(Bonus(brick.rect.centerx, brick.rect.centery, kind))
    return scored


def _handle_ball_vs_paddle(ball: Ball, paddle: Paddle) -> None:
    """ Handles Ball bounce over the Paddle. """
    _bounce_off_rect(ball, paddle.rect)
    offset = (ball.rect.centerx - paddle.rect.centerx) / (paddle.rect.width / 2)
    max_vx = cfg.MAX_BALL_SPEED_X
    ball.vx = max(-max_vx, min(max_vx, offset * max_vx))



# Task Logic Bonus applying
def apply_bonus(kind: str, paddle: Paddle, balls: list, state: dict) -> None:
    """ Applies the effect of a Bonus caught by the Paddle.

    kind:   one of cfg.BONUS_TYPES
    paddle: the player's Paddle
    balls:  the list of Balls currently in play (may gain/lose entries)
    state:  mutable dict of run-level state, e.g. {"lives": int, "score": int}
    """

    if kind == "extend":
        paddle.resize(cfg.PADDLE_RESIZE_STEP)

    elif kind == "shrink":
        paddle.resize(-cfg.PADDLE_RESIZE_STEP)

    elif kind == "speed_up":
        for ball in balls:
            ball.vx = max(-cfg.BALL_MAX_SPEED, min(cfg.BALL_MAX_SPEED, ball.vx * cfg.BALL_SPEED_STEP))
            ball.vy = max(-cfg.BALL_MAX_SPEED, min(cfg.BALL_MAX_SPEED, ball.vy * cfg.BALL_SPEED_STEP))

    elif kind == "speed_down":
        for ball in balls:
            new_vx = ball.vx / cfg.BALL_SPEED_STEP
            new_vy = ball.vy / cfg.BALL_SPEED_STEP
            sign_vx = 1 if new_vx >= 0 else -1
            sign_vy = 1 if new_vy >= 0 else -1
            ball.vx = sign_vx * max(cfg.BALL_MIN_SPEED, abs(new_vx))
            ball.vy = sign_vy * max(cfg.BALL_MIN_SPEED, abs(new_vy))

    elif kind == "multiball":
        if balls:
            src = balls[0]
            clone = Ball(src.rect.centerx, src.rect.centery)
            clone.vx = -src.vx if src.vx != 0 else cfg.BALL_SPEED_X
            clone.vy = src.vy
            balls.append(clone)

    elif kind == "laser":
        paddle.laser = True

    elif kind == "extra_life":
        state["lives"] = state.get("lives", 3) + 1


def run(screen: pygame.Surface, clock: pygame.time.Clock, level: int) -> None:
    """ Runs the main gameplay loop for a given level. """

    paddle = Paddle()
    bricks, rows, cols = load_level(level)
    balls = [Ball(cfg.WIDTH // 2, cfg.HEIGHT // 2)]
    bonuses: list[Bonus] = []
    state = {"lives": 3, "score": 0}

    running = True
    while running:
        # Main Loop
        screen.fill(cfg.BLACK)

        # Update Section
        keys = pygame.key.get_pressed()
        paddle.move(keys)

        for ball in balls[:]:
            state["score"] += _handle_ball_vs_bricks(ball, bricks, bonuses)

            if ball.rect.colliderect(paddle.rect) and ball.vy > 0:
                _handle_ball_vs_paddle(ball, paddle)

            ball.update()

            # Ball fell past the Paddle
            if ball.rect.top > cfg.HEIGHT:
                balls.remove(ball)

        # Update falling Bonuses, catch or drop them
        for bonus in bonuses[:]:
            bonus.update()
            if bonus.rect.colliderect(paddle.rect):
                apply_bonus(bonus.kind, paddle, balls, state)
                bonuses.remove(bonus)
            elif bonus.rect.top > cfg.HEIGHT:
                bonuses.remove(bonus)

        # Lose a life if every Ball has fallen off-screen
        if not balls:
            state["lives"] -= 1
            if state["lives"] <= 0:
                running = False
            else:
                balls = [Ball(cfg.WIDTH // 2, cfg.HEIGHT // 2)]

        # Draw Section
        for brick in bricks:
            brick.draw(screen)

        for bonus in bonuses:
            bonus.draw(screen)

        paddle.draw(screen)
        for ball in balls:
            ball.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        pygame.display.flip()
        clock.tick(cfg.FPS)