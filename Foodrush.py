import pygame
import random

# Initialize Pygame
pygame.init()
# Load sound effect
collect_sound = pygame.mixer.Sound("collect.wav")
sprint_sound = pygame.mixer.Sound("sprint.wav")      
bomb_sound = pygame.mixer.Sound("bomb.wav")
bgm_sound = pygame.mixer.Sound("bgm.wav")
bgm_sound.play(-1)
bgm_sound.set_volume(0.8)

# Game Settings
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
# Load background image
background_img = pygame.image.load("background.png").convert()
background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))
# Load menu icon
menu_icon = pygame.image.load("menu.png").convert_alpha()
menu_icon = pygame.transform.scale(menu_icon, (60, 60))  # Resize to fit nicely
menu_icon_rect = pygame.Rect(10, 10, 50, 50)  # X, Y, width, height
# Load Main Menu image
menu_background_img = pygame.image.load("bg2.jpg").convert()
menu_background_img = pygame.transform.scale(menu_background_img, (WIDTH, HEIGHT))

pygame.display.set_caption("Food Rush")
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 200, 0)
LIGHT_BLUE = (173, 216, 230)
LIGHTSKY_BLUE = (135, 206, 250)  
DEEPSKY_BLUE = (0, 191, 255)    

# Player initialization / settings
player_size = 70
player_pos = [WIDTH // 2, HEIGHT // 2]
player_speed = 6
player_direction = "RIGHT"  # Initial direction
sprint_active = False
sprint_end_time = 0
SPRINT_SPEED = 12
SPRINT_DURATION = 3000
# Load Pac-Man image (character)
pacman_img = pygame.image.load("pacman-left.png").convert_alpha()
pacman_img = pygame.transform.scale(pacman_img, (player_size, player_size))

# Item
item_size = 60
item_lifetime = 2500  # milliseconds
spawn_interval = 1200  # milliseconds
items = []
missed_items = 0
MAX_MISSES = 5
bomb_hits = 0
MAX_BOMBS = 3
# Load Item image
item_images = {
    5: pygame.transform.scale(pygame.image.load("banana.png").convert_alpha(), (item_size, item_size)),
    10: pygame.transform.scale(pygame.image.load("strawberrry.png").convert_alpha(), (item_size, item_size)),
    20: pygame.transform.scale(pygame.image.load("watermelon.png").convert_alpha(), (item_size, item_size)),
}
# Load Bomb image
bomb_img = pygame.transform.scale(pygame.image.load("bomb.png").convert_alpha(), (item_size, item_size))
#Load Sprint image
sprint_img = pygame.transform.scale(pygame.image.load("energy.png").convert_alpha(), (item_size, item_size))

# Fonts
font = pygame.font.SysFont(None, 36)
game_over_font = pygame.font.SysFont(None, 100)

# Score
score = 0
#initially none 
start_time = None
# Function to spawn a new item
def spawn_item(elapsed_seconds):
    x = random.randint(0, WIDTH - item_size)
    y = random.randint(0, HEIGHT - item_size)

    bomb_chance = min(0.5, 0.1 + (elapsed_seconds // 15) * 0.05)
    sprint_chance = min(0.3 , 0.1 + (elapsed_seconds // 30) *0.05)  # 10% chance for sprint boost

    rand = random.random()
    if rand < bomb_chance:
        return {
            "rect": pygame.Rect(x, y, item_size, item_size),
            "spawn_time": pygame.time.get_ticks(),
            "value": -1,
            "image": bomb_img,
            "type": "bomb"
        }
    elif rand < bomb_chance + sprint_chance:
        return {
            "rect": pygame.Rect(x, y, item_size, item_size),
            "spawn_time": pygame.time.get_ticks(),
            "value": 0,
            "image": sprint_img,
            "type": "sprint"
        }

    value = random.choice([5, 10, 20])
    return {
        "rect": pygame.Rect(x, y, item_size, item_size),
        "spawn_time": pygame.time.get_ticks(),
        "value": value,
        "image": item_images[value],
        "type": "fruit"
    }

def draw_button(text, x, y, width, height, color, hover_color, action=None, clicked=False):
    mouse = pygame.mouse.get_pos()
    action_result = None

    if x + width > mouse[0] > x and y + height > mouse[1] > y:
        pygame.draw.rect(screen, hover_color, (x, y, width, height), border_radius=10)
        if clicked and action:
            action_result = action
    else:
        pygame.draw.rect(screen, color, (x, y, width, height), border_radius=10)
    text_surf = font.render(text, True, WHITE)
    text_rect = text_surf.get_rect(center=(x + width // 2, y + height // 2))
    screen.blit(text_surf, text_rect)

    return action_result

def draw_glowing_text(surface, text, font, x, y, text_color, glow_color, intensity=5):
    for offset in range(intensity, 0, -1):
        glow = font.render(text, True, glow_color)
        surface.blit(glow, (x - offset, y))
        surface.blit(glow, (x + offset, y))
        surface.blit(glow, (x, y - offset))
        surface.blit(glow, (x, y + offset))
    # Draw the main text on top
    main_text = font.render(text, True, text_color)
    surface.blit(main_text, (x, y))

# Main game loop
running = True
last_spawn_time = pygame.time.get_ticks()
game_over = False
game_state = "menu"  # Game state variable
instruction_page = 1

while running:
    clicked = False
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONUP:
            clicked = True
    if game_state == "menu":
        screen.blit(menu_background_img, (0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(120)  # adjust visibility
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        title_text = "Food Rush"
        title_x = WIDTH // 2 - game_over_font.size(title_text)[0] // 2
        title_y = 150
        draw_glowing_text(screen, title_text, game_over_font, title_x, title_y, DEEPSKY_BLUE, LIGHTSKY_BLUE, intensity=4)


        # Pass clicked=clicked here
        if draw_button("Start Game", 300, 300, 200, 50, DEEPSKY_BLUE, LIGHTSKY_BLUE, action="start", clicked=clicked) == "start":
            game_state = "playing"
            # Set the initial time
            start_time = pygame.time.get_ticks()
        if draw_button("Instructions", 300, 400, 200, 50, DEEPSKY_BLUE, LIGHTSKY_BLUE, action="instructions", clicked=clicked) == "instructions":
            game_state = "instructions"
        if draw_button("Quit Game", 300, 500, 200, 50, DEEPSKY_BLUE, LIGHTSKY_BLUE, action="quit", clicked=clicked) == "quit":
            running = False


        pygame.display.flip()
        clock.tick(60)
        continue  # Skip rest of the loop

    elif game_state == "instructions":
        screen.blit(menu_background_img, (0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(120)  # adjust visibility
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        title_text = "Instructions"
        title_surface = game_over_font.render(title_text, True, DEEPSKY_BLUE)
        title_rect = title_surface.get_rect(center=(WIDTH // 2, 80))  
        draw_glowing_text(screen, title_text, game_over_font, title_rect.x, title_rect.y, DEEPSKY_BLUE, LIGHTSKY_BLUE, intensity=3)

        if instruction_page == 1:
            # Page 1: Controls
            lines = [
                "• Controls:",
                "- Use LEFT, RIGHT, UP, DOWN arrow keys to move.",
                "- Collect items to score points.",
                "- Avoid bombs. Game ends after 3 hits.",
                "- Sprint boosts your speed temporarily.",
                "",
                "• Tip:",
                "- Faster reaction = more points!"
            ]

            for i, line in enumerate(lines):
                if "Controls:" in line or "Tip:" in line:
                    color = DEEPSKY_BLUE
                else:
                    color = LIGHT_BLUE
                    
                text = font.render(line, True, color)
                screen.blit(text, (100, 140 + i * 40))

            if draw_button("Next ", 600, 520, 150, 50, DEEPSKY_BLUE, LIGHTSKY_BLUE, action="next", clicked=clicked) == "next":
                instruction_page = 2
             
        elif instruction_page == 2:
            # Page 1: Items and score
            screen.blit(font.render("• Fruits:", True, DEEPSKY_BLUE), (100, 120))

            fruit_items = [
                (item_images[5], "+5 points", LIGHT_BLUE),
                (item_images[10], "+10 points", LIGHT_BLUE),
                (item_images[20], "+20 points", LIGHT_BLUE)
            ]
            for i, (icon, label, color) in enumerate(fruit_items):
                y = 160 + i * 60
                screen.blit(icon, (100, y))
                screen.blit(font.render(label, True, color), (180, y + 10))

            screen.blit(font.render("• Hazards & Powerups:", True, DEEPSKY_BLUE), (100, 340))
            hazard_items = [
                (bomb_img, "-10 to -80 points (max 3 hits)", LIGHT_BLUE),
                (sprint_img, "+25 & speed boost", LIGHT_BLUE)
            ]
            for i, (icon, label, color) in enumerate(hazard_items):
                y = 380 + i * 60
                screen.blit(icon, (100, y))
                screen.blit(font.render(label, True, color), (180, y + 10))

            if draw_button("Back", 100, 520, 150, 50, DEEPSKY_BLUE, LIGHTSKY_BLUE, action="back", clicked=clicked) == "back":
                instruction_page = 1
            

        # Common main menu button (top left))
        screen.blit(menu_icon, menu_icon_rect)

        if clicked and menu_icon_rect.collidepoint(pygame.mouse.get_pos()):
            game_state = "menu"
            instruction_page = 1

        pygame.display.flip()
        clock.tick(60)
        continue

    elif game_state == "playing":
        screen.blit(background_img, (0, 0))
        current_time = pygame.time.get_ticks()
        if not game_over:
            # Movement
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] and player_pos[0] > 0:
                player_pos[0] -= player_speed
                player_direction = "LEFT"
            if keys[pygame.K_RIGHT] and player_pos[0] < WIDTH - player_size:
                player_pos[0] += player_speed
                player_direction = "RIGHT"
            if keys[pygame.K_UP] and player_pos[1] > 0:
                player_pos[1] -= player_speed
                player_direction = "UP"
            if keys[pygame.K_DOWN] and player_pos[1] < HEIGHT - player_size:
                player_pos[1] += player_speed
                player_direction = "DOWN"
                
            # Time passed since game started (in seconds)
            elapsed_seconds = (current_time - start_time) // 1000 if start_time is not None else 0
            
            # Handle sprint timeout
            if sprint_active and current_time >= sprint_end_time:
                player_speed = 6
                sprint_active = False

            # Gradually reduce spawn interval every 10 seconds (but never below 400ms)
            spawn_interval = max(400, 1200 - (elapsed_seconds // 10) * 100)

            # Spawn item
            if current_time - last_spawn_time > spawn_interval:
                items.append(spawn_item(elapsed_seconds))
                last_spawn_time = current_time

            # Update items
            for item in items[:]:
                if current_time - item["spawn_time"] > item_lifetime:
                    items.remove(item)
                    if item["type"] == "fruit":
                        missed_items += 1
                        if missed_items >= MAX_MISSES:
                            game_over = True

                else:
                    screen.blit(item["image"], item["rect"])

            bomb_damage = min(80, 10 + (elapsed_seconds // 30) * 10)
        # Check collisions
            player_rect = pygame.Rect(player_pos[0], player_pos[1], player_size, player_size)
            collect_sound.set_volume(15)
            for item in items[:]:
                if player_rect.colliderect(item["rect"]):
                    if item["type"] == "bomb":
                        bomb_sound.set_volume(0.4)
                        bomb_sound.play()
                        bomb_hits += 1
                        score = max(0, score - bomb_damage)
                        if bomb_hits >= MAX_BOMBS:
                            game_over = True
                    elif item["type"] == "sprint":
                        sprint_sound.play()
                        player_speed = SPRINT_SPEED
                        sprint_active = True
                        sprint_end_time = current_time + SPRINT_DURATION
                        score += 25
                    else:
                        collect_sound.play()
                        score += item["value"]
                    items.remove(item)

            # Draw player
            # Rotate Pac-Man image based on direction
            if player_direction == "LEFT":
                rotated_img = pygame.transform.flip(pacman_img, True, False)
            elif player_direction == "UP":
                rotated_img = pygame.transform.rotate(pacman_img, 90)
            elif player_direction == "DOWN":
                rotated_img = pygame.transform.rotate(pacman_img, -90)
            else:  # RIGHT
                rotated_img = pacman_img
            screen.blit(rotated_img, player_pos)

            # Draw score
            score_text = font.render(f"Score: {score}", True, WHITE)
            screen.blit(score_text, (10, 10))
            
            # Draw elapsed time
            time_text = font.render(f"Time: {elapsed_seconds}s", True, WHITE)
            screen.blit(time_text, (200, 10))  
            
            # Draw missed items
            missed_text = font.render(f"Missed: {missed_items}/{MAX_MISSES}", True, RED)
            screen.blit(missed_text, (400, 10))
            
            # Draw bomb hits
            bomb_text = font.render(f"Bombs: {bomb_hits}/{MAX_BOMBS}", True, RED)
            screen.blit(bomb_text, (600, 10))

            # Adjust item lifetime based on score
            if score > 1000:
                item_lifetime = 1000
            elif score > 800:
                item_lifetime = 1200
            elif score > 600:
                item_lifetime = 1500
            elif score > 400:
                item_lifetime = 1800
            elif score > 200:
                item_lifetime = 2000

        else:
            # Display Game Over
            game_over_text = game_over_font.render("GAME OVER", True, RED)
            game_over_rect = game_over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60))
            screen.blit(game_over_text, game_over_rect)

            # Final score and time
            final_score = font.render(f"Final Score: {score}", True, WHITE)
            final_time = font.render(f"Time Played: {elapsed_seconds}s", True, WHITE)

            screen.blit(final_score, final_score.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
            screen.blit(final_time, final_time.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40)))

            # Restart instruction
            restart_text = font.render("Press R to Restart or Q to Quit", True, BLACK)
            screen.blit(restart_text, restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 100)))

            # Handle keys
            keys = pygame.key.get_pressed()
            if keys[pygame.K_r]:
                # Reset game
                player_pos = [WIDTH // 2, HEIGHT // 2]
                items.clear()
                score = 0
                missed_items = 0
                bomb_hits = 0
                start_time = pygame.time.get_ticks()  # Reset start time
                game_over = False
            elif keys[pygame.K_q]:
                running = False

        pygame.display.flip()
        clock.tick(60)

pygame.quit()
