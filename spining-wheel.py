#!/home/hamza/github/spining-wheel/.venv/bin/python3

import pygame
import math
import random
import os

# Initialize pygame components early
pygame.init()
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.mixer.init()  

info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
RADIUS = min(WIDTH, HEIGHT) // 2.5  

screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("Spinning Wheel")

font = pygame.font.SysFont("Arial", 24, bold=True)
input_font = pygame.font.SysFont("Arial", 20)  
winner_font = pygame.font.SysFont("Arial", 28, bold=True) 
delete_font = pygame.font.SysFont("Arial", 16, bold=True) # Font for context menu
clock = pygame.time.Clock()

# --- FIXED AUDIO FILE LOADER FOR JUPYTER NOTEBOOKS ---
try:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    SCRIPT_DIR = os.getcwd()

SOUND_FILE = os.path.join(SCRIPT_DIR, "clapping.mp3")
clapping_sound = None

if os.path.exists(SOUND_FILE):
    try:
        clapping_sound = pygame.mixer.Sound(SOUND_FILE)
    except Exception as e:
        print(f"Error loading audio: {e}")


def get_sections_with_colors(labels_list):
    sections = []
    colors = [
    (255, 0, 0),      # Red
    (255, 127, 0),    # Orange
    (255, 255, 0),    # Yellow
    (0, 255, 0),      # Green
    (0, 0, 255),      # Blue
    (75, 0, 130),     # Indigo
    (148, 0, 211)     # Violet
    ]
    for i, label in enumerate(labels_list):
        color = colors[i % len(colors)]
        sections.append((label, color))
    return sections

def draw_wheel(surface, center, radius, sections):
    num = len(sections)
    if num == 0:
        pygame.draw.circle(surface, (200, 200, 200), center, int(radius))
        pygame.draw.circle(surface, (150, 150, 150), center, int(radius), 2)
        return
        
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

        text = font.render(label, True, (0, 0, 0))
        rect = text.get_rect(center=(tx, ty))
        surface.blit(text, rect)

def get_winner_index(angle, sections):
    angle = angle % 360
    num = len(sections)
    if num == 0: return 0
    angle_step = 360 / num
    return int(angle // angle_step)

# --------------------
# STATE & CONFIG
# --------------------
angle = 0
velocity = 1
friction = 0.985
spinning = False
winner_text = ""  

center = (WIDTH // 2, HEIGHT // 2)

box_rect = pygame.Rect(20, 20, 240, 60)
button_rect = pygame.Rect(20, 100, 240, 50)
input_rect = pygame.Rect(20, 170, 240, 45)  
exit_rect = pygame.Rect(WIDTH - 120, 20, 100, 40)

SECTIONS1 = []  
SECTIONS = []   
user_text = ""  
input_active = False  

# NEW: Delete Context Menu States
delete_menu_active = False
delete_menu_rect = None
delete_target_idx = None

running = True
while running:
    mouse_pos = pygame.mouse.get_pos()  
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            
            if input_active and not spinning:
                if event.key == pygame.K_RETURN:
                    if user_text.strip() != "":
                        SECTIONS1.append(user_text.strip())
                        SECTIONS = get_sections_with_colors(SECTIONS1)
                        user_text = ""  
                elif event.key == pygame.K_BACKSPACE:
                    user_text = user_text[:-1]
                else:
                    if len(user_text) < 18 and event.unicode.isprintable():
                        user_text += event.unicode

        if event.type == pygame.MOUSEBUTTONDOWN:
            # --- LEFT CLICK HANDLERS ---
            if event.button == 1:  
                # Check if we clicked the popup delete menu button first
                if delete_menu_active and delete_menu_rect.collidepoint(event.pos):
                    if delete_target_idx is not None and delete_target_idx < len(SECTIONS1):
                        SECTIONS1.pop(delete_target_idx)
                        SECTIONS = get_sections_with_colors(SECTIONS1)
                        winner_text = "" # Reset banner text
                    delete_menu_active = False
                else:
                    # Clicking anywhere else closes the popup delete button safely
                    delete_menu_active = False

                if input_rect.collidepoint(event.pos):
                    input_active = True
                else:
                    input_active = False

                if button_rect.collidepoint(event.pos) and not spinning and len(SECTIONS) > 0:
                    velocity = random.uniform(15, 25)
                    spinning = True
                    winner_text = ""  
                    if clapping_sound:
                        clapping_sound.stop()
                
                if exit_rect.collidepoint(event.pos):
                    running = False

            # --- NEW: RIGHT CLICK HANDLERS ---
            elif event.button == 3 and not spinning and len(SECTIONS) > 0:
                # Calculate distance from the center point of the wheel
                dx = event.pos[0] - center[0]
                dy = event.pos[1] - center[1]
                distance = math.sqrt(dx**2 + dy**2)

                # Did the click hit inside the wheel zone bounds?
                if distance <= RADIUS:
                    # Calculate mouse cursor angle in degrees
                    click_angle_rad = math.atan2(dy, dx)
                    click_angle_deg = math.degrees(click_angle_rad) % 360
                    
                    # Convert cursor position to matched wheel index map
                    target_idx = get_winner_index(click_angle_deg + angle, SECTIONS)
                    
                    # Set up context menu position and dimensions
                    delete_menu_active = True
                    delete_target_idx = target_idx
                    delete_menu_rect = pygame.Rect(event.pos[0], event.pos[1], 110, 32)

    if spinning:
        angle += velocity
        velocity *= friction

        if velocity < 0.05:
            velocity = 0
            spinning = False
            winner_idx = get_winner_index(angle, SECTIONS)
            if len(SECTIONS) > 0:
                winner_text = SECTIONS[winner_idx][0]  
                if clapping_sound:
                    clapping_sound.play()

    screen.fill((240, 240, 240))

    rotated = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    draw_wheel(rotated, center, RADIUS, SECTIONS)

    rotated = pygame.transform.rotate(rotated, angle)
    rect = rotated.get_rect(center=center)
    screen.blit(rotated, rect.topleft)
    
    if len(SECTIONS) > 0:
        current_idx = get_winner_index(angle, SECTIONS)
        pointer_color = SECTIONS[current_idx][1]
    else:
        pointer_color = (150, 150, 150)

    pointer_points = [
        (WIDTH // 2 + RADIUS - 10, HEIGHT // 2),       
        (WIDTH // 2 + RADIUS + 20, HEIGHT // 2 - 15),  
        (WIDTH // 2 + RADIUS + 20, HEIGHT // 2 + 15),  
    ]
    pygame.draw.polygon(screen, pointer_color, pointer_points)
    pygame.draw.polygon(screen, (60, 60, 60), pointer_points, 2)

    if winner_text:
        pygame.draw.rect(screen, (255, 255, 255), box_rect, border_radius=8)
        pygame.draw.rect(screen, (200, 200, 200), box_rect, width=2, border_radius=8)
        display_surface = winner_font.render(f"Winner: {winner_text}", True, (40, 40, 40))
        display_rect = display_surface.get_rect(center=box_rect.center)
        screen.blit(display_surface, display_rect)

    if spinning or len(SECTIONS) == 0:
        button_color = (180, 180, 180)  
    elif button_rect.collidepoint(mouse_pos):
        button_color = (41, 128, 185)   
    else:
        button_color = (52, 152, 219)   

    pygame.draw.rect(screen, button_color, button_rect, border_radius=8)
    btn_text_surface = font.render("SPIN", True, (255, 255, 255))
    btn_text_rect = btn_text_surface.get_rect(center=button_rect.center)
    screen.blit(btn_text_surface, btn_text_rect)

    box_border_color = (41, 128, 185) if input_active else (180, 180, 180)
    pygame.draw.rect(screen, (255, 255, 255), input_rect, border_radius=6)
    pygame.draw.rect(screen, box_border_color, input_rect, width=2, border_radius=6)

    if user_text == "" and not input_active:
        text_surface = input_font.render("Click here to add item...", True, (160, 160, 160))
    else:
        cursor = "|" if (pygame.time.get_ticks() // 400) % 2 == 0 and input_active else ""
        text_surface = input_font.render(user_text + cursor, True, (30, 30, 30))
    
    text_rect = text_surface.get_rect(midleft=(input_rect.x + 12, input_rect.centery))
    screen.blit(text_surface, text_rect)

    if exit_rect.collidepoint(mouse_pos):
        exit_color = (192, 57, 43)   
    else:
        exit_color = (231, 76, 60)   
        
    pygame.draw.rect(screen, exit_color, exit_rect, border_radius=8)
    exit_text_surface = font.render("EXIT", True, (255, 255, 255))
    exit_text_rect = exit_text_surface.get_rect(center=exit_rect.center)
    screen.blit(exit_text_surface, exit_text_rect)

    # NEW: Render the floating pop-up Delete Button right over the clicked slice
    if delete_menu_active and delete_menu_rect is not None:
        # Subtle hover glow context highlights
        del_bg = (242, 38, 19) if delete_menu_rect.collidepoint(mouse_pos) else (210, 43, 43)
        pygame.draw.rect(screen, del_bg, delete_menu_rect, border_radius=4)
        pygame.draw.rect(screen, (255, 255, 255), delete_menu_rect, width=1, border_radius=4)
        
        # Display slice name context label to make it feel exactly like Wheel of Names
        target_name = SECTIONS1[delete_target_idx]
        # Truncate text context length safely so context string fits nicely in button
        if len(target_name) > 6: target_name = target_name[:5] + ".."
            
        del_surface = delete_font.render(f"Delete '{target_name}'", True, (255, 255, 255))
        del_rect = del_surface.get_rect(center=delete_menu_rect.center)
        screen.blit(del_surface, del_rect)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()