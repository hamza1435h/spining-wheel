#!/home/hamza/github/spining-wheel/.venv/bin/python3

import pygame
import math
import random

# --------------------
# WHEEL CONFIG
# --------------------
SECTIONS1 = []
a = 0
while True:
    if a == 0:
        x = input('pass your item: ')
        a = 1
    else:
        x = input('pass your next item: ')
    if x == '':
        break
    SECTIONS1.append(x)
    
l = 1
SECTIONS = []
for i, label in enumerate(SECTIONS1):
    if l == 1:
        l += 1
        color = (255, 0, 0)
        SECTIONS.append((label, color))
    elif l == 2:
        l += 1
        color = (255, 255, 0)
        SECTIONS.append((label, color))
    elif l == 3:
        l += 1
        color = (0, 255, 0)
        SECTIONS.append((label, color))
    elif l == 4:
        l += 1
        color = (0, 0, 255)
        SECTIONS.append((label, color))
        l = 1

WIDTH, HEIGHT = 800, 600
RADIUS = 250

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Spinning Wheel")

font = pygame.font.SysFont("Arial", 24, bold=True)
# A slightly larger font for the winner display panel
winner_font = pygame.font.SysFont("Arial", 28, bold=True) 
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
        pygame.draw.polygon(surface, (255, 255, 255), points, 2)

        mid = math.radians((start + end) / 2)
        tx = center[0] + radius * 0.6 * math.cos(mid)
        ty = center[1] + radius * 0.6 * math.sin(mid)

        # CHANGED: Text color changed from white (255, 255, 255) to black (0, 0, 0)
        text = font.render(label, True, (0, 0, 0))
        rect = text.get_rect(center=(tx, ty))
        surface.blit(text, rect)


def get_winner_index(angle, sections):
    """Helper function to calculate the current slice index at 3 o'clock."""
    angle = angle % 360
    num = len(sections)
    angle_step = 360 / num
    return int(angle // angle_step)


# --------------------
# STATE
# --------------------
angle = 0
velocity = 0
friction = 0.995
spinning = False
winner_text = ""  # Variable to store the winning result string

center = (WIDTH // 2, HEIGHT // 2)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not spinning:
                velocity = random.uniform(15, 25)
                spinning = True
                winner_text = ""  # Clear previous result when a new spin starts

    # --------------------
    # UPDATE SPIN
    # --------------------
    if spinning:
        angle += velocity
        velocity *= friction

        if velocity < 0.05:
            velocity = 0
            spinning = False
            winner_idx = get_winner_index(angle, SECTIONS)
            winner_text = SECTIONS[winner_idx][0]  # Store result to show on window

    # --------------------
    # DRAWING
    # --------------------
    screen.fill((240, 240, 240))

    # Create a transparent surface for smooth rotation rendering
    rotated = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    draw_wheel(rotated, center, RADIUS, SECTIONS)

    rotated = pygame.transform.rotate(rotated, angle)
    rect = rotated.get_rect(center=center)
    screen.blit(rotated, rect.topleft)
    
    # 1. Figure out which color is currently at the 3 o'clock position
    current_idx = get_winner_index(angle, SECTIONS)
    pointer_color = SECTIONS[current_idx][1]

    # 2. Draw the dynamic pointer with a clean dark border so it pops
    pointer_points = [
        (WIDTH // 2 + RADIUS - 10, HEIGHT // 2),       # Tip pointing left
        (WIDTH // 2 + RADIUS + 20, HEIGHT // 2 - 15),  # Top-right
        (WIDTH // 2 + RADIUS + 20, HEIGHT // 2 + 15),  # Bottom-right
    ]
    
    # Fill triangle with the active slice color
    pygame.draw.polygon(screen, pointer_color, pointer_points)
    # Give it a crisp border like Wheel of Names does
    pygame.draw.polygon(screen, (60, 60, 60), pointer_points, 2)

    # 3. NEW: Display Winner Result UI on the Left
    if winner_text:
        # Background box for the result
        box_rect = pygame.Rect(20, 20, 220, 60)
        pygame.draw.rect(screen, (255, 255, 255), box_rect, border_radius=8)
        pygame.draw.rect(screen, (200, 200, 200), box_rect, width=2, border_radius=8)
        
        # Render the text inside the box
        display_surface = winner_font.render(f"Winner: {winner_text}", True, (40, 40, 40))
        display_rect = display_surface.get_rect(center=box_rect.center)
        screen.blit(display_surface, display_rect)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()