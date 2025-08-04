import pygame
import sys

# Setup
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SketchTales")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 28)
current_level = 1
# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Starting position of Luna
luna_x = 100
luna_y = 300
luna_speed = 5

# Load assets
opening_bg = pygame.transform.scale(pygame.image.load("assets/startscreen.png"), (800, 600))
gameover_bg = pygame.transform.scale(pygame.image.load("assets/gameover.png"), (800, 600))
bedroom_bg = pygame.transform.scale(pygame.image.load("assets/bedroom.png"), (800, 600))
whereami_bg = pygame.transform.scale(pygame.image.load("assets/whereami.png"), (800, 600))
directions_bg = pygame.transform.scale(pygame.image.load("assets/directions.png"), (800, 600))
bedroomfinding_bg = pygame.transform.scale(pygame.image.load("assets/where.png"), (800, 600))
bedroomtmrw_bg = pygame.transform.scale(pygame.image.load("assets/tmrw.png"), (800, 600))
bedroomdream_bg = pygame.transform.scale(pygame.image.load("assets/dream.png"), (800, 600))
bedroomwake_bg = pygame.transform.scale(pygame.image.load("assets/afterup.png"), (800, 600))
ending_bg = pygame.transform.scale(pygame.image.load("assets/end.png"), (800, 600))
luna_idle = pygame.transform.scale(pygame.image.load("assets/mc.png"), (100, 100)).convert_alpha()
luna_right = pygame.transform.scale(pygame.image.load("assets/luna_right.png"), (100, 100)).convert_alpha()
luna_left = pygame.transform.scale(pygame.image.load("assets/luna_left.png"), (100, 100)).convert_alpha()
luna_jump_right = pygame.image.load("assets/luna_jump_right.png").convert_alpha()
luna_jump_left = pygame.image.load("assets/luna_jump_left.png").convert_alpha()

luna_image = luna_idle
bg_stage1 = pygame.image.load("assets/obs1.png")
bg_stage2 = pygame.image.load("assets/obs2.png")
bg_stage3 = pygame.image.load("assets/obs3.png")
portal_img = pygame.transform.scale(pygame.image.load("assets/portal.png"), (60, 60))
portal_rect = portal_img.get_rect(topleft=(600, 200))  # placeholder

# Platform class to support moving platforms
class Platform:
    def __init__(self, rect, moving=False, move_range=0, speed=0, direction=1):
        self.rect = rect
        self.moving = moving
        self.move_range = move_range
        self.speed = speed
        self.direction = direction
        self.start_x = rect.x
        self.start_y = rect.y

    def update(self):
        if self.moving:
            self.rect.x += self.speed * self.direction
            if abs(self.rect.x - self.start_x) > self.move_range:
                self.direction *= -1

# Game state
game_state = "intro"  # options: intro, level1, outro, end

# Luna
luna_rect = luna_idle.get_rect(topleft=(100, 450))
luna_y_velocity = 0
on_ground = False

# Camera
camera_offset_x = 0

def draw_text(lines, y_start):
    for i, line in enumerate(lines):
        text_surface = font.render(line, True, (0, 0, 0))
        screen.blit(text_surface, (50, y_start + i * 40))

def handle_movement(keys):
    global luna_y_velocity, on_ground, luna_image

    if keys[pygame.K_LEFT]:
        luna_rect.x -= luna_speed
        luna_image = luna_left
    elif keys[pygame.K_RIGHT]:
        luna_rect.x += luna_speed
        luna_image = luna_right
    else:
        luna_image = luna_idle

    if keys[pygame.K_SPACE] and on_ground:
        luna_y_velocity = -15
        on_ground = False

def apply_gravity():
    global luna_y_velocity, on_ground
    luna_y_velocity += 1
    luna_rect.y += luna_y_velocity

    on_ground = False
    standing_platform = None
    for plat in platforms:
        plat_rect = plat.rect if isinstance(plat, Platform) else plat
        if luna_rect.colliderect(plat_rect) and luna_y_velocity > 0:
            luna_rect.bottom = plat_rect.top
            luna_y_velocity = 0
            on_ground = True
            if isinstance(plat, Platform):
                standing_platform = plat
            break
    return standing_platform

def draw_level():
    global camera_offset_x
    camera_offset_x = luna_rect.centerx - WIDTH // 2

    screen.blit(background_surface, (-camera_offset_x, 0))
    for plat in platforms:
        # Update moving platforms
        if isinstance(plat, Platform):
            plat.update()
            # Draw platforms white for level1, black for level2 & 3
            color = WHITE if current_level == 1 else BLACK
            pygame.draw.rect(screen, color, pygame.Rect(plat.rect.x - camera_offset_x, plat.rect.y, plat.rect.width, plat.rect.height))
        else:
            color = WHITE if current_level == 1 else BLACK
            pygame.draw.rect(screen, color, pygame.Rect(plat.x - camera_offset_x, plat.y, plat.width, plat.height))
    screen.blit(portal_img, (portal_rect.x - camera_offset_x, portal_rect.y))
    screen.blit(luna_image, (luna_rect.x - camera_offset_x, luna_rect.y))

def reset_for_level1():
    luna_rect.x = 100
    luna_rect.y = 450
    global luna_y_velocity
    luna_y_velocity = 0

def show_end_screen():
    screen.fill((30, 30, 60))
    draw_text([
        "Luna blinked awake in her bedroom.",
        "\"What an odd dream...\" she whispered.",
        "",
        "Thanks for playing SketchTales!",
        "Press R to replay or Q to quit."
    ], 150)

def reset_for_level(level_name):
    global luna_rect, luna_y_velocity, platforms, background_surface, portal_rect, current_level
    luna_y_velocity = 0
    if level_name == "level1":
        current_level = 1
        luna_rect.topleft = (100, 450)
        platforms = load_platforms(1)
        background_surface = bg_stage1.copy()
        # Portal just past last platform:
        last_plat = platforms[-1].rect
        portal_rect.topleft = (last_plat.right + 30, last_plat.top - portal_rect.height + 10)
    elif level_name == "level2":
        current_level = 2
        luna_rect.topleft = (100, 450)
        platforms = load_platforms(2)
        background_surface = bg_stage2.copy()
        last_plat = platforms[-1].rect
        portal_rect.topleft = (last_plat.right + 30, last_plat.top - portal_rect.height + 10)
    elif level_name == "level3":
        current_level = 3
        luna_rect.topleft = (100, 450)
        platforms = load_platforms(3)
        background_surface = bg_stage3.copy()
        last_plat = platforms[-1].rect
        portal_rect.topleft = (last_plat.right + 30, last_plat.top - portal_rect.height + 10)

def load_platforms(level):
    if level == 1:
        return [
            Platform(pygame.Rect(100, 520, 160, 20)),
            Platform(pygame.Rect(300, 460, 160, 20)),
            Platform(pygame.Rect(500, 500, 160, 20)),
            Platform(pygame.Rect(700, 440, 160, 20)),
            Platform(pygame.Rect(900, 480, 160, 20)),
            Platform(pygame.Rect(1100, 450, 160, 20)),
            Platform(pygame.Rect(1300, 470, 160, 20)),
            Platform(pygame.Rect(1500, 430, 160, 20)),
            Platform(pygame.Rect(1700, 490, 160, 20)),
            Platform(pygame.Rect(1900, 460, 160, 20)),
        ]

    elif level == 2:
        return [
            Platform(pygame.Rect(100, 520, 160, 20), moving=True, move_range=100, speed=2),
            Platform(pygame.Rect(300, 450, 160, 20)),
            Platform(pygame.Rect(500, 490, 160, 20), moving=True, move_range=80, speed=2),
            Platform(pygame.Rect(700, 420, 160, 20)),
            Platform(pygame.Rect(900, 470, 160, 20), moving=True, move_range=110, speed=3),
            Platform(pygame.Rect(1100, 440, 160, 20)),
            Platform(pygame.Rect(1300, 500, 160, 20), moving=True, move_range=100, speed=2),
            Platform(pygame.Rect(1500, 430, 160, 20)),
            Platform(pygame.Rect(1700, 480, 160, 20), moving=True, move_range=130, speed=3),
            Platform(pygame.Rect(1900, 420, 160, 20)),
            Platform(pygame.Rect(2100, 460, 160, 20), moving=True, move_range=100, speed=2),
        ]

    elif level == 3:
        return [
            Platform(pygame.Rect(100, 500, 160, 20), moving=True, move_range=120, speed=3),
            Platform(pygame.Rect(300, 400, 160, 20)),
            Platform(pygame.Rect(500, 520, 160, 20), moving=True, move_range=90, speed=2),
            Platform(pygame.Rect(700, 430, 160, 20)),
            Platform(pygame.Rect(900, 470, 160, 20), moving=True, move_range=140, speed=3),
            Platform(pygame.Rect(1100, 410, 160, 20)),
            Platform(pygame.Rect(1300, 490, 160, 20), moving=True, move_range=110, speed=2),
            Platform(pygame.Rect(1500, 440, 160, 20)),
            Platform(pygame.Rect(1700, 500, 160, 20), moving=True, move_range=100, speed=3),
            Platform(pygame.Rect(1900, 400, 160, 20)),
            Platform(pygame.Rect(2100, 480, 160, 20), moving=True, move_range=140, speed=2),
            Platform(pygame.Rect(2300, 420, 160, 20)),
        ]

    else:
        return []




# Game loop
running = True
while running:
    screen.fill((0, 0, 0))
    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if luna_rect.top > HEIGHT:
        last_level = game_state
        game_state = "game_over"

    elif game_state == "game_over":
        screen.blit(gameover_bg, (0, 0))
        if keys[pygame.K_r]:
            reset_for_level(last_level)
            game_state = last_level
        elif keys[pygame.K_q]:
            running = False

    if game_state == "intro":
        screen.blit(opening_bg, (0, 0))
        if keys[pygame.K_RETURN]:
            game_state = "intro2"
    elif game_state == "intro2":
        screen.blit(bedroomfinding_bg, (0, 0))
        if keys[pygame.K_SPACE]:
            game_state = "intro3"
    elif game_state == "intro3":
        screen.blit(bedroomtmrw_bg, (0, 0))
        if keys[pygame.K_RETURN]:
            game_state = "intro4"
    elif game_state == "intro4":
        screen.blit(bedroomdream_bg, (0, 0))
        if keys[pygame.K_SPACE]:
            reset_for_level1()
            game_state = "whereami"
    elif game_state == "whereami":
        screen.blit(whereami_bg, (0, 0))
        if keys[pygame.K_RETURN]:
            reset_for_level1()
            game_state = "directions"
    elif game_state == "directions":
        screen.blit(directions_bg, (0, 0))
        if keys[pygame.K_SPACE]:
            reset_for_level("level1")
            game_state = "level1"

    elif game_state == "level1":
        handle_movement(keys)
        standing_platform = apply_gravity()
        # Move Luna with moving platform
        if standing_platform and standing_platform.moving:
            luna_rect.x += standing_platform.speed * standing_platform.direction
        draw_level()
        if luna_rect.colliderect(portal_rect):
            reset_for_level("level2")
            game_state = "level2"
    elif game_state == "level2":
        handle_movement(keys)
        standing_platform = apply_gravity()
        if standing_platform and standing_platform.moving:
            luna_rect.x += standing_platform.speed * standing_platform.direction
        draw_level()
        if luna_rect.colliderect(portal_rect):
            reset_for_level("level3")
            game_state = "level3"
    elif game_state == "level3":
        handle_movement(keys)
        standing_platform = apply_gravity()
        if standing_platform and standing_platform.moving:
            luna_rect.x += standing_platform.speed * standing_platform.direction
        draw_level()
        if luna_rect.colliderect(portal_rect):
            game_state = "bedroomwake"
    
    elif game_state == "bedroomwake":
        screen.blit(bedroomwake_bg,(0,0))
        if keys[pygame.K_SPACE]:
            game_state = "outro"

    elif game_state == "outro":
        screen.blit(ending_bg, (0, 0))
        if keys[pygame.K_q]:
            running = False
        if keys[pygame.K_RETURN]:
            reset_for_level("level1")
            game_state = "intro2"

    pygame.display.update()
    clock.tick(60)

pygame.quit()
sys.exit()
