#!/home/hamza/github/spining-wheel/.venv/bin/python3

import pygame
import math
import random

# --------------------
# WHEEL CONFIG
# --------------------
SECTIONS = [
    ("Apple", (255, 100, 100)),
    ("Banana", (255, 255, 100)),
    ("Orange", (255, 165, 0)),
    ("Grape", (180, 100, 255)),
    ("Mango", (255, 220, 100)),
    ("Pear", (100, 255, 100))
]

WIDTH, HEIGHT = 800, 600
RADIUS = 250

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Spinning Wheel")

font = pygame.font.SysFont(None, 28)
clock = pygame.time.Clock()


def draw_wheel(surface, center, radius, sections):
    num = len(sections)
    angle_step = 360 / num

    for i, (label, color) in enumerate(sections):
        start = i * angle_step
        end = (i + 1) * angle_step

        points = [center]

        for deg in range(int(start), int(end) + 1):
            rad = math.radians(deg)
            x = center[0] + radius * math.cos(rad)
            y = center[1] + radius * math.sin(rad)
            points.append((x, y))

        pygame.draw.polygon(surface, color, points)
        pygame.draw.polygon(surface, (0, 0, 0), points, 2)

        mid = math.radians((start + end) / 2)
        tx = center[0] + radius * 0.6 * math.cos(mid)
        ty = center[1] + radius * 0.6 * math.sin(mid)

        text = font.render(label, True, (0, 0, 0))
        rect = text.get_rect(center=(tx, ty))
        surface.blit(text, rect)


def get_winner(angle, sections):
    # Normalize angle (0–360)
    angle = angle % 360

    num = len(sections)
    angle_step = 360 / num

    # Adjust because rotation direction + pointer at top
    adjusted = (360 - angle + angle_step / 2) % 360

    index = int(adjusted // angle_step)
    return sections[index][0]


# --------------------
# STATE
# --------------------
angle = 0
velocity = 0
friction = 0.985
spinning = False

center = (WIDTH // 2, HEIGHT // 2)

running = True
while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                # give random spin strength
                velocity = random.uniform(15, 25)
                spinning = True

    # --------------------
    # UPDATE SPIN
    # --------------------
    if spinning:
        angle += velocity
        velocity *= friction

        if velocity < 0.05:
            velocity = 0
            spinning = False

            winner = get_winner(angle, SECTIONS)
            print("Winner:", winner)

    # --------------------
    # DRAW
    # --------------------
    screen.fill((240, 240, 240))

    # wheel surface (simple direct draw here)
    draw_wheel(screen, center, RADIUS, SECTIONS)

    # rotate effect (visual illusion via angle shift)
    rotated = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    draw_wheel(rotated, center, RADIUS, SECTIONS)

    rotated = pygame.transform.rotate(rotated, angle)
    rect = rotated.get_rect(center=center)
    screen.blit(rotated, rect.topleft)

    # pointer (top fixed arrow)
    pygame.draw.polygon(screen, (0, 0, 0), [
        (WIDTH//2, HEIGHT//2 - RADIUS - 20),
        (WIDTH//2 - 15, HEIGHT//2 - RADIUS - 50),
        (WIDTH//2 + 15, HEIGHT//2 - RADIUS - 50),
    ])

    pygame.display.flip()
    clock.tick(60)

pygame.quit()