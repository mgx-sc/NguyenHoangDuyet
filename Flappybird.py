import pygame
import sys
import random

# --- Khởi tạo ---
pygame.init()

WIDTH, HEIGHT = 400, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird")

clock = pygame.time.Clock()
FPS = 60

# --- Load ảnh ---
bg_img = pygame.image.load("background.png")
bg_img = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))

ground_img = pygame.image.load("ground.png")
ground_img = pygame.transform.scale(ground_img, (WIDTH, 100))

bird_img = pygame.image.load("bird.png")
bird_img = pygame.transform.scale(bird_img, (50, 35))

pipe_img = pygame.image.load("pipe.png")
pipe_img = pygame.transform.scale(pipe_img, (70, 400))

# --- Font chữ ---
font = pygame.font.SysFont("Arial", 40)
small_font = pygame.font.SysFont("Arial", 25)

# --- Hằng số ---
GRAVITY = 0.5
JUMP_FORCE = -9
GROUND_Y = HEIGHT - 100
PIPE_SPEED = 3
PIPE_GAP = 160
PIPE_INTERVAL = 1500

pygame.time.set_timer(pygame.USEREVENT, PIPE_INTERVAL)

# --- Hàm reset game ---
def reset_game():
    return {
        "bird_x": 80,
        "bird_y": HEIGHT // 2,
        "bird_vel": 0,
        "pipes": [],
        "score": 0,
        "state": "start"  # "start" | "playing" | "gameover"
    }

# --- Hàm tạo ống ---
def create_pipe():
    gap_y = random.randint(150, GROUND_Y - 150)
    return {"x": WIDTH, "gap_y": gap_y, "passed": False}

# --- Hàm kiểm tra va chạm ---
def check_collision(bird_x, bird_y, pipes):
    bird_rect = pygame.Rect(bird_x + 5, bird_y + 5, 40, 25)

    for pipe in pipes:
        top_rect = pygame.Rect(pipe["x"], pipe["gap_y"] - PIPE_GAP // 2 - 400, 70, 400)
        bot_rect = pygame.Rect(pipe["x"], pipe["gap_y"] + PIPE_GAP // 2, 70, 400)
        if bird_rect.colliderect(top_rect) or bird_rect.colliderect(bot_rect):
            return True

    if bird_y >= GROUND_Y - 35 or bird_y <= 0:
        return True

    return False

# --- Hàm vẽ màn hình bắt đầu ---
def draw_start():
    screen.blit(bg_img, (0, 0))
    screen.blit(ground_img, (0, GROUND_Y))
    screen.blit(bird_img, (80, HEIGHT // 2))

    # Hộp tiêu đề
    pygame.draw.rect(screen, (0, 0, 0, 180), (50, 180, 300, 120), border_radius=15)

    title = font.render("FLAPPY BIRD", True, (255, 220, 0))
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))

    hint = small_font.render("Nhan SPACE de bat dau", True, (255, 255, 255))
    screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 255))

# --- Hàm vẽ màn hình game over ---
def draw_game_over(score, best_score):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 120))
    screen.blit(overlay, (0, 0))

    pygame.draw.rect(screen, (50, 50, 50), (60, 180, 280, 200), border_radius=15)
    pygame.draw.rect(screen, (255, 255, 255), (60, 180, 280, 200), width=2, border_radius=15)

    gameover_text = font.render("GAME OVER", True, (255, 50, 50))
    screen.blit(gameover_text, (WIDTH // 2 - gameover_text.get_width() // 2, 195))

    score_text = small_font.render(f"Diem: {score}", True, (255, 255, 255))
    screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 255))

    best_text = small_font.render(f"Cao nhat: {best_score}", True, (255, 220, 0))
    screen.blit(best_text, (WIDTH // 2 - best_text.get_width() // 2, 290))

    restart_text = small_font.render("Nhan R de choi lai", True, (200, 200, 200))
    screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, 335))

# --- Hàm vẽ điểm số khi đang chơi ---
def draw_score(score):
    score_text = font.render(str(score), True, (255, 255, 255))
    # Viền chữ cho dễ đọc
    shadow = font.render(str(score), True, (0, 0, 0))
    screen.blit(shadow, (WIDTH // 2 - shadow.get_width() // 2 + 2, 22))
    screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 20))

# --- Khởi động ---
game = reset_game()
best_score = 0

# --- Vòng lặp game ---
while True:
    # 1. Xử lý sự kiện
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            # Màn hình start → bắt đầu chơi
            if event.key == pygame.K_SPACE and game["state"] == "start":
                game["state"] = "playing"

            # Đang chơi → nhảy
            elif event.key == pygame.K_SPACE and game["state"] == "playing":
                game["bird_vel"] = JUMP_FORCE

            # Game over → chơi lại
            elif event.key == pygame.K_r and game["state"] == "gameover":
                game = reset_game()
                game["state"] = "playing"

        # Sinh ống mới (chỉ khi đang chơi)
        if event.type == pygame.USEREVENT and game["state"] == "playing":
            game["pipes"].append(create_pipe())

    # 2. Cập nhật logic (chỉ khi đang chơi)
    if game["state"] == "playing":
        # Cập nhật chim
        game["bird_vel"] += GRAVITY
        game["bird_y"] += game["bird_vel"]

        # Cập nhật ống
        for pipe in game["pipes"]:
            pipe["x"] -= PIPE_SPEED

            # Tính điểm khi vượt qua ống
            if not pipe["passed"] and pipe["x"] + 70 < game["bird_x"]:
                pipe["passed"] = True
                game["score"] += 1

        # Xóa ống ra khỏi màn hình
        game["pipes"] = [p for p in game["pipes"] if p["x"] > -70]

        # Kiểm tra va chạm
        if check_collision(game["bird_x"], game["bird_y"], game["pipes"]):
            if game["score"] > best_score:
                best_score = game["score"]
            game["state"] = "gameover"

    # 3. Vẽ màn hình
    if game["state"] == "start":
        draw_start()
    else:
        screen.blit(bg_img, (0, 0))

        for pipe in game["pipes"]:
            top_pipe = pygame.transform.flip(pipe_img, False, True)
            screen.blit(top_pipe, (pipe["x"], pipe["gap_y"] - PIPE_GAP // 2 - 400))
            screen.blit(pipe_img, (pipe["x"], pipe["gap_y"] + PIPE_GAP // 2))

        screen.blit(ground_img, (0, GROUND_Y))
        screen.blit(bird_img, (game["bird_x"], int(game["bird_y"])))

        if game["state"] == "playing":
            draw_score(game["score"])

        if game["state"] == "gameover":
            draw_game_over(game["score"], best_score)

    pygame.display.flip()
    clock.tick(FPS)