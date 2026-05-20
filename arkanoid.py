import math
import random
import sys

import pygame

PLAYFIELD_W = 480
PLAYFIELD_H = 600
SIDEBAR_W = 220
MARGIN = 24

WIDTH = MARGIN + PLAYFIELD_W + MARGIN + SIDEBAR_W + MARGIN
HEIGHT = MARGIN + PLAYFIELD_H + MARGIN

PLAYFIELD_X = MARGIN
PLAYFIELD_Y = MARGIN
SIDEBAR_X = MARGIN + PLAYFIELD_W + MARGIN

BG_TOP = (16, 18, 34)
BG_BOTTOM = (6, 6, 14)
PLAYFIELD_BG = (12, 12, 22)
PANEL_BG = (26, 28, 44)
PANEL_BORDER = (70, 72, 105)
TEXT_PRIMARY = (240, 242, 250)
TEXT_DIM = (150, 154, 180)
TEXT_ACCENT = (140, 180, 250)
GLOW = (90, 130, 230)

BRICK_COLORS = [
    (240, 95, 110),
    (245, 165, 85),
    (245, 215, 90),
    (110, 220, 130),
    (95, 130, 240),
]
BRICK_POINTS = [50, 40, 30, 20, 10]

BRICK_COLS = 10
BRICK_ROWS = 5
BRICK_W = 42
BRICK_H = 18
BRICK_GAP = 4
BRICKS_TOTAL_W = BRICK_COLS * (BRICK_W + BRICK_GAP) - BRICK_GAP
BRICK_OFFSET_X = (PLAYFIELD_W - BRICKS_TOTAL_W) // 2
BRICK_OFFSET_Y = 70

PADDLE_W = 92
PADDLE_H = 12
PADDLE_SPEED = 7.5
PADDLE_Y_OFFSET = 36

BALL_R = 7
BALL_BASE_SPEED = 5.2
MAX_BOUNCE_ANGLE = math.radians(70)


def lighten(color, amount):
    return tuple(min(255, c + amount) for c in color)


def darken(color, amount):
    return tuple(max(0, c - amount) for c in color)


def draw_background(surface):
    for y in range(HEIGHT):
        t = y / max(1, HEIGHT - 1)
        r = int(BG_TOP[0] * (1 - t) + BG_BOTTOM[0] * t)
        g = int(BG_TOP[1] * (1 - t) + BG_BOTTOM[1] * t)
        b = int(BG_TOP[2] * (1 - t) + BG_BOTTOM[2] * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


def draw_playfield_frame(surface):
    rect = pygame.Rect(PLAYFIELD_X, PLAYFIELD_Y, PLAYFIELD_W, PLAYFIELD_H)
    pygame.draw.rect(surface, PLAYFIELD_BG, rect, border_radius=4)
    glow = pygame.Rect(PLAYFIELD_X - 4, PLAYFIELD_Y - 4,
                       PLAYFIELD_W + 8, PLAYFIELD_H + 8)
    pygame.draw.rect(surface, GLOW, glow, 1, border_radius=6)
    pygame.draw.rect(surface, PANEL_BORDER, rect, 2, border_radius=4)


def draw_panel(surface, x, y, w, h, title=None, title_font=None):
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(surface, PANEL_BG, rect, border_radius=10)
    pygame.draw.rect(surface, PANEL_BORDER, rect, 2, border_radius=10)
    if title and title_font:
        label = title_font.render(title, True, TEXT_DIM)
        surface.blit(label, (x + 14, y + 10))
        underline_y = y + 10 + label.get_height() + 4
        pygame.draw.line(surface, PANEL_BORDER,
                         (x + 14, underline_y), (x + w - 14, underline_y), 1)


def draw_brick(surface, color, rect):
    bevel = 3
    pygame.draw.rect(surface, color, rect)
    top_light = lighten(color, 75)
    side_dark = darken(color, 70)
    pygame.draw.polygon(surface, top_light, [
        (rect.left, rect.top), (rect.right, rect.top),
        (rect.right - bevel, rect.top + bevel),
        (rect.left + bevel, rect.top + bevel),
    ])
    pygame.draw.polygon(surface, lighten(color, 35), [
        (rect.left, rect.top), (rect.left + bevel, rect.top + bevel),
        (rect.left + bevel, rect.bottom - bevel),
        (rect.left, rect.bottom),
    ])
    pygame.draw.polygon(surface, side_dark, [
        (rect.right, rect.top), (rect.right, rect.bottom),
        (rect.right - bevel, rect.bottom - bevel),
        (rect.right - bevel, rect.top + bevel),
    ])
    pygame.draw.polygon(surface, darken(color, 90), [
        (rect.left, rect.bottom), (rect.right, rect.bottom),
        (rect.right - bevel, rect.bottom - bevel),
        (rect.left + bevel, rect.bottom - bevel),
    ])
    pygame.draw.rect(surface, darken(color, 130), rect, 1)


def draw_paddle(surface, x, y, w, h):
    base = (210, 225, 250)
    glow_surf = pygame.Surface((w + 12, h + 12), pygame.SRCALPHA)
    pygame.draw.rect(glow_surf, (130, 170, 255, 60),
                     glow_surf.get_rect(), border_radius=8)
    surface.blit(glow_surf, (x - 6, y - 6))
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(surface, base, rect, border_radius=5)
    highlight = pygame.Rect(x + 4, y + 2, w - 8, h // 2 - 1)
    pygame.draw.rect(surface, lighten(base, 30), highlight, border_radius=3)
    pygame.draw.rect(surface, darken(base, 90), rect, 1, border_radius=5)


def draw_ball(surface, x, y, r):
    glow = pygame.Surface((r * 6, r * 6), pygame.SRCALPHA)
    pygame.draw.circle(glow, (180, 210, 255, 35), (r * 3, r * 3), r * 3)
    pygame.draw.circle(glow, (200, 220, 255, 70), (r * 3, r * 3), int(r * 1.8))
    surface.blit(glow, (x - r * 3, y - r * 3))
    pygame.draw.circle(surface, (240, 245, 255), (x, y), r)
    pygame.draw.circle(surface, (255, 255, 255), (x - r // 3, y - r // 3),
                       max(1, r // 3))


def draw_overlay_text(surface, fonts, big, small_text=None):
    overlay = pygame.Surface((PLAYFIELD_W, PLAYFIELD_H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    surface.blit(overlay, (PLAYFIELD_X, PLAYFIELD_Y))
    big_surf = fonts["title"].render(big, True, TEXT_PRIMARY)
    big_rect = big_surf.get_rect(
        center=(PLAYFIELD_X + PLAYFIELD_W // 2,
                PLAYFIELD_Y + PLAYFIELD_H // 2 - (14 if small_text else 0))
    )
    glow_surf = fonts["title"].render(big, True, GLOW)
    surface.blit(glow_surf, (big_rect.x + 2, big_rect.y + 2))
    surface.blit(big_surf, big_rect)
    if small_text:
        sm = fonts["small"].render(small_text, True, TEXT_ACCENT)
        sm_rect = sm.get_rect(center=(PLAYFIELD_X + PLAYFIELD_W // 2,
                                      big_rect.bottom + 18))
        surface.blit(sm, sm_rect)


def draw_sidebar(surface, fonts, score, lives, level, bricks_left):
    title_font = fonts["title"]
    label_font = fonts["label"]
    value_font = fonts["value"]
    small_font = fonts["small"]

    title = title_font.render("ARKANOID", True, TEXT_PRIMARY)
    title_rect = title.get_rect()
    title_rect.topleft = (SIDEBAR_X + (SIDEBAR_W - title_rect.width) // 2,
                          MARGIN + 4)
    glow_surf = title_font.render("ARKANOID", True, GLOW)
    surface.blit(glow_surf, (title_rect.x + 2, title_rect.y + 2))
    surface.blit(title, title_rect)
    sub = small_font.render("PYGAME EDITION", True, TEXT_ACCENT)
    sub_rect = sub.get_rect(center=(SIDEBAR_X + SIDEBAR_W // 2,
                                    title_rect.bottom + 8))
    surface.blit(sub, sub_rect)

    stats_y = MARGIN + 72
    stats_h = 170
    draw_panel(surface, SIDEBAR_X, stats_y, SIDEBAR_W, stats_h,
               title="STATS", title_font=label_font)

    surface.blit(small_font.render("SCORE", True, TEXT_DIM),
                 (SIDEBAR_X + 16, stats_y + 42))
    surface.blit(value_font.render(f"{score:,}", True, TEXT_PRIMARY),
                 (SIDEBAR_X + 16, stats_y + 58))

    surface.blit(small_font.render("LIVES", True, TEXT_DIM),
                 (SIDEBAR_X + 16, stats_y + 102))
    surface.blit(label_font.render("♥ " * lives if lives > 0 else "—",
                                   True, (240, 110, 130)),
                 (SIDEBAR_X + 16, stats_y + 118))

    lvl_label = small_font.render("LEVEL", True, TEXT_DIM)
    lvl_lbl_x = SIDEBAR_X + SIDEBAR_W - 16 - lvl_label.get_width()
    surface.blit(lvl_label, (lvl_lbl_x, stats_y + 102))
    lvl_val = label_font.render(f"{level}", True, TEXT_ACCENT)
    lvl_val_x = SIDEBAR_X + SIDEBAR_W - 16 - lvl_val.get_width()
    surface.blit(lvl_val, (lvl_val_x, stats_y + 118))

    surface.blit(small_font.render("BRICKS LEFT", True, TEXT_DIM),
                 (SIDEBAR_X + 16, stats_y + 144))
    surface.blit(small_font.render(f"{bricks_left}", True, TEXT_PRIMARY),
                 (SIDEBAR_X + 110, stats_y + 144))

    ctrl_y = stats_y + stats_h + 14
    ctrl_h = HEIGHT - ctrl_y - MARGIN
    draw_panel(surface, SIDEBAR_X, ctrl_y, SIDEBAR_W, ctrl_h,
               title="CONTROLS", title_font=label_font)
    controls = [
        ("← →", "move"),
        ("A / D", "move"),
        ("Space", "launch ball"),
        ("P", "pause"),
        ("R", "restart"),
        ("Esc", "quit"),
    ]
    cy = ctrl_y + 42
    for key, action in controls:
        surface.blit(small_font.render(key, True, TEXT_ACCENT),
                     (SIDEBAR_X + 18, cy))
        surface.blit(small_font.render(action, True, TEXT_PRIMARY),
                     (SIDEBAR_X + 100, cy))
        cy += 22


def load_fonts():
    candidates = ["menlo", "consolas", "couriernew", "monospace"]
    mono = None
    for name in candidates:
        path = pygame.font.match_font(name)
        if path:
            mono = path
            break
    return {
        "title": pygame.font.Font(mono, 28) if mono else pygame.font.SysFont(None, 34),
        "label": pygame.font.Font(mono, 18) if mono else pygame.font.SysFont(None, 22),
        "value": pygame.font.Font(mono, 24) if mono else pygame.font.SysFont(None, 28),
        "small": pygame.font.Font(mono, 14) if mono else pygame.font.SysFont(None, 18),
    }


def new_bricks():
    bricks = []
    for row in range(BRICK_ROWS):
        for col in range(BRICK_COLS):
            x = PLAYFIELD_X + BRICK_OFFSET_X + col * (BRICK_W + BRICK_GAP)
            y = PLAYFIELD_Y + BRICK_OFFSET_Y + row * (BRICK_H + BRICK_GAP)
            bricks.append({
                "rect": pygame.Rect(x, y, BRICK_W, BRICK_H),
                "row": row,
                "alive": True,
            })
    return bricks


def paddle_rect(paddle_x):
    paddle_y = PLAYFIELD_Y + PLAYFIELD_H - PADDLE_Y_OFFSET - PADDLE_H
    return pygame.Rect(int(paddle_x), paddle_y, PADDLE_W, PADDLE_H)


def attach_ball(state):
    rect = paddle_rect(state["paddle_x"])
    state["ball_x"] = rect.centerx
    state["ball_y"] = rect.top - BALL_R - 2
    state["ball_vx"] = 0.0
    state["ball_vy"] = 0.0
    state["launched"] = False


def launch_ball(state):
    angle = random.uniform(math.radians(-120), math.radians(-60))
    speed = BALL_BASE_SPEED * state["speed_mult"]
    state["ball_vx"] = speed * math.cos(angle)
    state["ball_vy"] = speed * math.sin(angle)
    state["launched"] = True


def reset_state(level=1, score=0, lives=3):
    state = {
        "paddle_x": float(PLAYFIELD_X + PLAYFIELD_W / 2 - PADDLE_W / 2),
        "ball_x": 0.0,
        "ball_y": 0.0,
        "ball_vx": 0.0,
        "ball_vy": 0.0,
        "launched": False,
        "bricks": new_bricks(),
        "score": score,
        "lives": lives,
        "level": level,
        "speed_mult": 1.0 + 0.12 * (level - 1),
        "game_over": False,
        "won": False,
        "paused": False,
    }
    attach_ball(state)
    return state


def step_ball(state):
    sub_steps = 4
    step_vx = state["ball_vx"] / sub_steps
    step_vy = state["ball_vy"] / sub_steps

    for _ in range(sub_steps):
        state["ball_x"] += step_vx
        state["ball_y"] += step_vy

        if state["ball_x"] - BALL_R < PLAYFIELD_X:
            state["ball_x"] = PLAYFIELD_X + BALL_R
            state["ball_vx"] = abs(state["ball_vx"])
            step_vx = state["ball_vx"] / sub_steps
        elif state["ball_x"] + BALL_R > PLAYFIELD_X + PLAYFIELD_W:
            state["ball_x"] = PLAYFIELD_X + PLAYFIELD_W - BALL_R
            state["ball_vx"] = -abs(state["ball_vx"])
            step_vx = state["ball_vx"] / sub_steps

        if state["ball_y"] - BALL_R < PLAYFIELD_Y:
            state["ball_y"] = PLAYFIELD_Y + BALL_R
            state["ball_vy"] = abs(state["ball_vy"])
            step_vy = state["ball_vy"] / sub_steps

        if state["ball_y"] - BALL_R > PLAYFIELD_Y + PLAYFIELD_H:
            state["lives"] -= 1
            if state["lives"] <= 0:
                state["game_over"] = True
            else:
                attach_ball(state)
            return

        prect = paddle_rect(state["paddle_x"])
        ball_rect = pygame.Rect(
            int(state["ball_x"] - BALL_R), int(state["ball_y"] - BALL_R),
            BALL_R * 2, BALL_R * 2,
        )
        if ball_rect.colliderect(prect) and state["ball_vy"] > 0:
            rel = (state["ball_x"] - prect.centerx) / (PADDLE_W / 2)
            rel = max(-1.0, min(1.0, rel))
            angle = rel * MAX_BOUNCE_ANGLE
            speed = math.hypot(state["ball_vx"], state["ball_vy"])
            state["ball_vx"] = speed * math.sin(angle)
            state["ball_vy"] = -speed * math.cos(angle)
            state["ball_y"] = prect.top - BALL_R - 1
            step_vx = state["ball_vx"] / sub_steps
            step_vy = state["ball_vy"] / sub_steps
            continue

        ball_rect = pygame.Rect(
            int(state["ball_x"] - BALL_R), int(state["ball_y"] - BALL_R),
            BALL_R * 2, BALL_R * 2,
        )
        for brick in state["bricks"]:
            if not brick["alive"]:
                continue
            if not ball_rect.colliderect(brick["rect"]):
                continue
            prev_x = state["ball_x"] - step_vx
            prev_y = state["ball_y"] - step_vy
            was_outside_x = (prev_x + BALL_R <= brick["rect"].left
                             or prev_x - BALL_R >= brick["rect"].right)
            was_outside_y = (prev_y + BALL_R <= brick["rect"].top
                             or prev_y - BALL_R >= brick["rect"].bottom)
            if was_outside_y and not was_outside_x:
                state["ball_vy"] = -state["ball_vy"]
                step_vy = state["ball_vy"] / sub_steps
            elif was_outside_x and not was_outside_y:
                state["ball_vx"] = -state["ball_vx"]
                step_vx = state["ball_vx"] / sub_steps
            else:
                state["ball_vx"] = -state["ball_vx"]
                state["ball_vy"] = -state["ball_vy"]
                step_vx = state["ball_vx"] / sub_steps
                step_vy = state["ball_vy"] / sub_steps
            brick["alive"] = False
            state["score"] += BRICK_POINTS[brick["row"]] * state["level"]
            break

        if not any(b["alive"] for b in state["bricks"]):
            state["won"] = True
            return


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Arkanoid")
    clock = pygame.time.Clock()
    fonts = load_fonts()

    bg = pygame.Surface((WIDTH, HEIGHT))
    draw_background(bg)

    state = reset_state()

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_r:
                    state = reset_state()
                    continue
                if state["game_over"]:
                    if event.key == pygame.K_RETURN:
                        state = reset_state()
                    continue
                if state["won"]:
                    if event.key == pygame.K_RETURN:
                        state = reset_state(
                            level=state["level"] + 1,
                            score=state["score"],
                            lives=state["lives"],
                        )
                    continue
                if event.key == pygame.K_p:
                    state["paused"] = not state["paused"]
                    continue
                if state["paused"]:
                    continue
                if event.key == pygame.K_SPACE and not state["launched"]:
                    launch_ball(state)

        if not (state["paused"] or state["game_over"] or state["won"]):
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                state["paddle_x"] -= PADDLE_SPEED
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                state["paddle_x"] += PADDLE_SPEED
            state["paddle_x"] = max(
                PLAYFIELD_X,
                min(PLAYFIELD_X + PLAYFIELD_W - PADDLE_W, state["paddle_x"]),
            )

            if not state["launched"]:
                rect = paddle_rect(state["paddle_x"])
                state["ball_x"] = rect.centerx
                state["ball_y"] = rect.top - BALL_R - 2
            else:
                step_ball(state)

        screen.blit(bg, (0, 0))
        draw_playfield_frame(screen)

        for brick in state["bricks"]:
            if brick["alive"]:
                draw_brick(screen, BRICK_COLORS[brick["row"]], brick["rect"])

        prect = paddle_rect(state["paddle_x"])
        draw_paddle(screen, prect.x, prect.y, prect.width, prect.height)
        draw_ball(screen, int(state["ball_x"]), int(state["ball_y"]), BALL_R)

        bricks_left = sum(1 for b in state["bricks"] if b["alive"])
        draw_sidebar(screen, fonts, state["score"], state["lives"],
                     state["level"], bricks_left)

        if state["paused"] and not state["game_over"] and not state["won"]:
            draw_overlay_text(screen, fonts, "PAUSED", "Press P to resume")
        elif state["game_over"]:
            draw_overlay_text(screen, fonts, "GAME OVER",
                              "Press Enter to restart")
        elif state["won"]:
            draw_overlay_text(screen, fonts, "LEVEL CLEAR!",
                              "Press Enter for next level")
        elif not state["launched"]:
            hint = fonts["small"].render(
                "Press SPACE to launch", True, TEXT_ACCENT)
            hint_rect = hint.get_rect(
                center=(PLAYFIELD_X + PLAYFIELD_W // 2,
                        PLAYFIELD_Y + PLAYFIELD_H - PADDLE_Y_OFFSET - 60))
            screen.blit(hint, hint_rect)

        pygame.display.flip()


if __name__ == "__main__":
    main()
