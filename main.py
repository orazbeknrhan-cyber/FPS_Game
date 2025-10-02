import pygame, random, sys, math

# ---------- SETTINGS ----------
WIDTH, HEIGHT = 800, 600
FPS = 60
TARGET_RADIUS = 30
BOMB_RADIUS = 25
MAX_TARGETS = 3
INITIAL_SPEED = 2
SPEED_INCREMENT = 0.5
TIME_LIMIT = 30
MAX_HP = 3

# COLORS
WHITE = (255,255,255)
RED = (220,20,60)
GRAY = (100,100,100)
BLACK = (0,0,0)
YELLOW = (255,215,0)
GREEN = (34,139,34)

# ---------- INIT ----------
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ШағырБро — Domalaq Game with Sound")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None,36)

# ---------- LOAD SOUNDS ----------
shoot_sfx = pygame.mixer.Sound("shoot.wav")
hit_sfx = pygame.mixer.Sound("hit.wav")
bomb_sfx = pygame.mixer.Sound("bomb.wav")

# ---------- GAME STATE ----------
score = 0
targets = []
bombs = []
speed = INITIAL_SPEED
hp = MAX_HP
start_ticks = pygame.time.get_ticks()
game_over = False

# ---------- FUNCTIONS ----------
def spawn_target():
    x = random.randint(TARGET_RADIUS, WIDTH-TARGET_RADIUS)
    y = random.randint(TARGET_RADIUS, HEIGHT-TARGET_RADIUS)
    angle = random.uniform(0, 2*math.pi)
    vx = math.cos(angle)*speed
    vy = math.sin(angle)*speed
    targets.append({'pos':pygame.Vector2(x,y), 'vel':pygame.Vector2(vx,vy)})

def spawn_bomb():
    x = random.randint(BOMB_RADIUS, WIDTH-BOMB_RADIUS)
    y = random.randint(BOMB_RADIUS, HEIGHT-BOMB_RADIUS)
    angle = random.uniform(0, 2*math.pi)
    vx = math.cos(angle)*speed
    vy = math.sin(angle)*speed
    bombs.append({'pos':pygame.Vector2(x,y), 'vel':pygame.Vector2(vx,vy)})

def reset_game():
    global score, speed, hp, targets, bombs, start_ticks, game_over
    score = 0
    speed = INITIAL_SPEED
    hp = MAX_HP
    targets.clear()
    bombs.clear()
    for _ in range(MAX_TARGETS):
        spawn_target()
    spawn_bomb()
    start_ticks = pygame.time.get_ticks()
    game_over = False

reset_game()

# ---------- MAIN LOOP ----------
running = True
while running:
    dt = clock.tick(FPS)/1000
    screen.fill(BLACK)
    seconds = TIME_LIMIT - (pygame.time.get_ticks()-start_ticks)//1000

    # EVENTS
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx,my = event.pos
            if not game_over:
                shoot_sfx.play()
                for t in targets[:]:
                    if (t['pos'] - pygame.Vector2(mx,my)).length() <= TARGET_RADIUS:
                        score += 1
                        speed += SPEED_INCREMENT
                        targets.remove(t)
                        spawn_target()
                        hit_sfx.play()
                        break
                for b in bombs[:]:
                    if (b['pos'] - pygame.Vector2(mx,my)).length() <= BOMB_RADIUS:
                        hp -= 1
                        bombs.remove(b)
                        spawn_bomb()
                        bomb_sfx.play()
                        if hp <=0:
                            game_over = True
            else:
                reset_game()

    # UPDATE
    if not game_over:
        for t in targets:
            t['pos'] += t['vel']
            if t['pos'].x - TARGET_RADIUS < 0 or t['pos'].x + TARGET_RADIUS > WIDTH:
                t['vel'].x *= -1
            if t['pos'].y - TARGET_RADIUS < 0 or t['pos'].y + TARGET_RADIUS > HEIGHT:
                t['vel'].y *= -1
        for b in bombs:
            b['pos'] += b['vel']
            if b['pos'].x - BOMB_RADIUS < 0 or b['pos'].x + BOMB_RADIUS > WIDTH:
                b['vel'].x *= -1
            if b['pos'].y - BOMB_RADIUS < 0 or b['pos'].y + BOMB_RADIUS > HEIGHT:
                b['vel'].y *= -1
        if seconds <=0:
            game_over = True

    # DRAW
    for t in targets:
        pygame.draw.circle(screen, RED, (int(t['pos'].x), int(t['pos'].y)), TARGET_RADIUS)
    for b in bombs:
        pygame.draw.circle(screen, GRAY, (int(b['pos'].x), int(b['pos'].y)), BOMB_RADIUS)

    pygame.draw.rect(screen, GREEN, (10,10,hp*40,30))
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text,(10,50))
    timer_text = font.render(f"Time: {max(seconds,0)}", True, YELLOW)
    screen.blit(timer_text,(WIDTH-150,10))

    if game_over:
        over_text = font.render("GAME OVER! Click to restart", True, WHITE)
        screen.blit(over_text,(WIDTH//2 - 200, HEIGHT//2 - 20))

    pygame.display.flip()
