import pygame
import math
import os

pygame.init()
WIDTH, HEIGHT = 960, 640
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("DEADCALL — Prototype 0.4")
clock = pygame.time.Clock()

ASSETS_DIR = r"C:\Users\Общий\OneDrive\Рабочий стол\assets.weapon"

def load_img(filename, size=(64, 64)):
    path = os.path.join(ASSETS_DIR, filename)
    try:
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, size)
    except FileNotFoundError:
        print("Файл не найден:", path)
        surf = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surf, (220, 60, 80), (0, 0, size[0], size[1]))
        return surf

ROOM_RECT = pygame.Rect(128, 64, 704, 512)
TILE_SIZE = 512

floor_tile = load_img("floor.png", (TILE_SIZE, TILE_SIZE))
room_floor = pygame.Surface((ROOM_RECT.width, ROOM_RECT.height))
for x in range(0, ROOM_RECT.width, TILE_SIZE):
    for y in range(0, ROOM_RECT.height, TILE_SIZE):
        room_floor.blit(floor_tile, (x, y))

player_sprites = {
    None: [load_img("player.png")],
    "katane": [
        load_img("player_katane.png"),
        load_img("player_katane_blood1.png"),
        load_img("player_katane_blood2.png")
    ],
    "knife": [
        load_img("player_knife.png"),
        load_img("player_knife_blood1.png"),
        load_img("player_knife_blood2.png")
    ],
    "machete": [
        load_img("player_machete.png"),
        load_img("player_machete_blood1.png"),
        load_img("player_machete_blood2.png")
    ],
    "pistol": [load_img("player_pistol.png")],
    "UZI": [load_img("player_UZI.png")],
    "TNT": [load_img("player_TNT.png")]
}

weapon_ground_imgs = {
    "katane": load_img("katane.png", (48, 48)),
    "knife": load_img("knife.png", (48, 48)),
    "machete": load_img("machete.png", (48, 48)),
    "pistol": load_img("pistol.png", (48, 48)),
    "UZI": load_img("UZI.png", (48, 48)),
    "TNT": load_img("TNT.png", (48, 48))
}

enemy_imgs = {
    "pistol": load_img("Kultist_pistol.png"),
    "UZI": load_img("Kultist_UZI.png"),
    "katane": load_img("Kultist_katane.png"),
    "machete": load_img("Kultist_machete.png")
}

def spawn_enemies():
    return [
        {"type": "pistol", "x": 220, "y": 150, "angle": 0},
        {"type": "UZI", "x": 740, "y": 150, "angle": 180},
        {"type": "katane", "x": 220, "y": 490, "angle": 0},
        {"type": "machete", "x": 740, "y": 490, "angle": 180}
    ]

enemies = spawn_enemies()
bullets = []
slash_timer = 0
slash_pos = (0, 0)

ground_weapons = [
    {"type": "katane", "x": 340, "y": 280, "kills": 0},
    {"type": "pistol", "x": 620, "y": 230, "kills": 0},
    {"type": "UZI", "x": 620, "y": 410, "kills": 0},
    {"type": "machete", "x": 340, "y": 420, "kills": 0},
    {"type": "knife", "x": 480, "y": 180, "kills": 0}
]

current_weapon = None
weapon_kills = 0

player_x, player_y = WIDTH // 2, HEIGHT // 2
BASE_SPEED = 7
DASH_SPEED = 15
dash_timer = 0
dash_cooldown = 0

running = True
while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                enemies = spawn_enemies()
                bullets.clear()

            if event.key == pygame.K_SPACE and dash_cooldown == 0:
                dash_timer = 8
                dash_cooldown = 90

            if event.key == pygame.K_e:
                player_hitbox = pygame.Rect(player_x - 32, player_y - 32, 64, 64)
                for item in ground_weapons:
                    item_rect = pygame.Rect(item["x"] - 24, item["y"] - 24, 48, 48)
                    if player_hitbox.colliderect(item_rect):
                        if current_weapon is not None:
                            ground_weapons.append({
                                "type": current_weapon,
                                "x": player_x,
                                "y": player_y,
                                "kills": weapon_kills
                            })
                        current_weapon = item["type"]
                        weapon_kills = item["kills"]
                        ground_weapons.remove(item)
                        break

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 3 and current_weapon is not None:
                ground_weapons.append({
                    "type": current_weapon,
                    "x": player_x,
                    "y": player_y,
                    "kills": weapon_kills
                })
                current_weapon = None
                weapon_kills = 0

            if event.button == 1:
                mx, my = pygame.mouse.get_pos()
                rad = math.atan2(my - player_y, mx - player_x)

                if current_weapon in ["pistol", "UZI"]:
                    bullets.append({
                        "x": player_x + math.cos(rad) * 30,
                        "y": player_y + math.sin(rad) * 30,
                        "vx": math.cos(rad) * 18,
                        "vy": math.sin(rad) * 18
                    })
                else:
                    reach = 55 if current_weapon in ["katane", "machete"] else 42
                    hit_x = player_x + math.cos(rad) * reach
                    hit_y = player_y + math.sin(rad) * reach
                    slash_pos = (int(hit_x), int(hit_y))
                    slash_timer = 6
                    attack_rect = pygame.Rect(hit_x - 30, hit_y - 30, 60, 60)

                    for enemy in enemies[:]:
                        enemy_rect = pygame.Rect(enemy["x"] - 24, enemy["y"] - 24, 48, 48)
                        if attack_rect.colliderect(enemy_rect):
                            enemies.remove(enemy)
                            if current_weapon in ["katane", "knife", "machete"]:
                                weapon_kills += 1

    if dash_timer > 0:
        current_speed = DASH_SPEED
        dash_timer -= 1
    else:
        current_speed = BASE_SPEED

    if dash_cooldown > 0:
        dash_cooldown -= 1

    if slash_timer > 0:
        slash_timer -= 1

    keys = pygame.key.get_pressed()
    dx, dy = 0, 0
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        dx -= 1
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        dx += 1
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        dy -= 1
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        dy += 1

    if dx != 0 and dy != 0:
        dx *= 0.7071
        dy *= 0.7071

    old_x, old_y = player_x, player_y
    player_x = max(ROOM_RECT.left + 24, min(ROOM_RECT.right - 24, player_x + dx * current_speed))
    player_y = max(ROOM_RECT.top + 24, min(ROOM_RECT.bottom - 24, player_y + dy * current_speed))

    move_x = player_x - old_x
    move_y = player_y - old_y

    if move_x != 0 or move_y != 0:
        mx, my = pygame.mouse.get_pos()
        new_mx = max(0, min(WIDTH - 1, mx + move_x))
        new_my = max(0, min(HEIGHT - 1, my + move_y))
        pygame.mouse.set_pos((new_mx, new_my))

    for b in bullets[:]:
        b["x"] += b["vx"]
        b["y"] += b["vy"]
        if not ROOM_RECT.collidepoint(b["x"], b["y"]):
            bullets.remove(b)
            continue
        b_rect = pygame.Rect(b["x"] - 4, b["y"] - 4, 8, 8)
        for enemy in enemies[:]:
            enemy_rect = pygame.Rect(enemy["x"] - 24, enemy["y"] - 24, 48, 48)
            if b_rect.colliderect(enemy_rect):
                enemies.remove(enemy)
                if b in bullets:
                    bullets.remove(b)
                break

    mouse_x, mouse_y = pygame.mouse.get_pos()
    rel_x, rel_y = mouse_x - player_x, mouse_y - player_y
    angle = -math.degrees(math.atan2(rel_y, rel_x))

    sprite_list = player_sprites[current_weapon]
    blood_stage = min(weapon_kills, len(sprite_list) - 1)
    active_sprite = sprite_list[blood_stage]

    rotated_player = pygame.transform.rotate(active_sprite, angle)
    player_rect = rotated_player.get_rect(center=(player_x, player_y))

    screen.fill((12, 10, 18))
    screen.blit(room_floor, ROOM_RECT.topleft)
    pygame.draw.rect(screen, (255, 40, 110), ROOM_RECT, 6)

    for item in ground_weapons:
        img = weapon_ground_imgs[item["type"]]
        rect = img.get_rect(center=(item["x"], item["y"]))
        screen.blit(img, rect.topleft)

    for enemy in enemies:
        e_img = pygame.transform.rotate(enemy_imgs[enemy["type"]], enemy["angle"])
        e_rect = e_img.get_rect(center=(enemy["x"], enemy["y"]))
        screen.blit(e_img, e_rect.topleft)

    for b in bullets:
        pygame.draw.circle(screen, (255, 240, 120), (int(b["x"]), int(b["y"])), 5)

    if slash_timer > 0:
        pygame.draw.circle(screen, (255, 255, 255), slash_pos, 26, 3)

    screen.blit(rotated_player, player_rect.topleft)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
