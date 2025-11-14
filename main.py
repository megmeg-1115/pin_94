import pygame
import sys
import math
import random

pygame.init()

# 画面
SCREEN_WIDTH = 500
SCREEN_HEIGHT = 650
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Pinball-like Game")

CLOCK = pygame.time.Clock()

# 色
DARK_BLUE = (10, 10, 40)
PURPLE = (60, 20, 80)
GOLD = (240, 200, 60)
WHITE = (240, 240, 240)
CYAN = (140, 220, 255)
PINK = (255, 170, 220)
ORANGE = (255, 190, 120)
RED = (255, 80, 80)
FRAME_COLOR = (220, 190, 120)

# フォント
FONT_SMALL = pygame.font.SysFont(None, 22)
FONT_MED = pygame.font.SysFont(None, 28)
FONT_LARGE = pygame.font.SysFont(None, 46)

# 物理
GRAVITY = 0.20
BOUNCE_WALL = 0.98
BOUNCE_BUMPER = 1.05
BOUNCE_PADDLE = 1.10
MAX_SPEED = 14


class Ball:
    def __init__(self):
        self.radius = 13
        self.reset()

    def reset(self):
        self.x = SCREEN_WIDTH // 2 + random.randint(-30, 30)
        self.y = 170
        self.vx = random.choice([-3.0, -2.5, 2.5, 3.0])
        self.vy = -2.4

    def update(self):
        self.vy += GRAVITY

        speed = math.hypot(self.vx, self.vy)
        if speed > MAX_SPEED:
            s = MAX_SPEED / speed
            self.vx *= s
            self.vy *= s

        self.x += self.vx
        self.y += self.vy

        if self.x - self.radius < 40:
            self.x = 40 + self.radius
            self.vx = -self.vx * BOUNCE_WALL
        if self.x + self.radius > SCREEN_WIDTH - 40:
            self.x = SCREEN_WIDTH - 40 - self.radius
            self.vx = -self.vx * BOUNCE_WALL
        if self.y - self.radius < 80:
            self.y = 80 + self.radius
            self.vy = -self.vy * BOUNCE_WALL

    def draw(self, surface):
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, CYAN,
                           (int(self.x - 3), int(self.y - 3)),
                           max(2, self.radius // 3))


class Bumper:
    def __init__(self, x, y, radius, score_value, color):
        self.x = x
        self.y = y
        self.radius = radius
        self.score_value = score_value
        self.color = color
        self.glow_timer = 0

    def collide(self, ball):
        dx = ball.x - self.x
        dy = ball.y - self.y
        dist = math.hypot(dx, dy)
        if dist < self.radius + ball.radius:
            if dist != 0:
                overlap = (self.radius + ball.radius) - dist
                nx = dx / dist
                ny = dy / dist
                ball.x += nx * overlap
                ball.y += ny * overlap

                vdot = ball.vx * nx + ball.vy * ny
                ball.vx -= 2 * vdot * nx
                ball.vy -= 2 * vdot * ny

            ball.vx *= BOUNCE_BUMPER
            ball.vy *= BOUNCE_BUMPER
            self.glow_timer = 8
            return self.score_value
        return 0

    def update(self):
        if self.glow_timer > 0:
            self.glow_timer -= 1

    def draw(self, surface):
        if self.glow_timer > 0:
            pygame.draw.circle(surface, WHITE, (self.x, self.y), self.radius + 8)
        pygame.draw.circle(surface, self.color, (self.x, self.y), self.radius)
        pygame.draw.circle(surface, WHITE, (self.x, self.y), self.radius // 2)


class Spinner:
    def __init__(self, x, y, radius, score_value):
        self.x = x
        self.y = y
        self.radius = radius
        self.score_value = score_value
        self.angle = 0
        self.glow = 0

    def collide(self, ball):
        dx = ball.x - self.x
        dy = ball.y - self.y
        dist = math.hypot(dx, dy)
        if dist < self.radius + ball.radius:
            nx = math.cos(self.angle)
            ny = math.sin(self.angle)
            vdot = ball.vx * nx + ball.vy * ny
            ball.vx -= 2 * vdot * nx
            ball.vy -= 2 * vdot * ny

            ball.vx *= 1.08
            ball.vy *= 1.08

            self.glow = 8
            return self.score_value
        return 0

    def update(self):
        self.angle += 0.06
        if self.glow > 0:
            self.glow -= 1

    def draw(self, surface):
        col = CYAN if self.glow == 0 else WHITE
        pygame.draw.circle(surface, col, (self.x, self.y), self.radius, 3)

        length = self.radius * 1.5
        x1 = self.x + math.cos(self.angle) * length/2
        y1 = self.y + math.sin(self.angle) * length/2
        x2 = self.x - math.cos(self.angle) * length/2
        y2 = self.y - math.sin(self.angle) * length/2
        pygame.draw.line(surface, PINK, (x1,y1), (x2,y2), 4)


class Paddle:
    def __init__(self):
        self.width = 150
        self.height = 20
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT - 120
        self.speed = 7

    @property
    def rect(self):
        return pygame.Rect(int(self.x - self.width/2),
                           int(self.y - self.height/2),
                           self.width, self.height)

    def update(self, keys):
        if keys[pygame.K_LEFT]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT]:
            self.x += self.speed

        L = 40 + self.width/2
        R = SCREEN_WIDTH - 40 - self.width/2
        self.x = max(L, min(R, self.x))

    def collide(self, ball):
        r = self.rect
        if r.collidepoint(ball.x, ball.y + ball.radius) and ball.vy > 0:
            offset = (ball.x - self.x) / (self.width/2)
            ball.vx += offset * 3.5
            ball.vy = -abs(ball.vy) * BOUNCE_PADDLE
            ball.vy -= 0.8
            return True
        return False

    def draw(self, surface):
        pygame.draw.rect(surface, GOLD, self.rect, border_radius=12)
        inner = self.rect.inflate(-12, -6)
        pygame.draw.rect(surface, ORANGE, inner, border_radius=10)


def draw_background(surface):
    for y in range(SCREEN_HEIGHT):
        t = y / SCREEN_HEIGHT
        r = int(DARK_BLUE[0]*(1-t) + PURPLE[0]*t)
        g = int(DARK_BLUE[1]*(1-t) + PURPLE[1]*t)
        b = int(DARK_BLUE[2]*(1-t) + PURPLE[2]*t)
        pygame.draw.line(surface, (r,g,b), (0,y), (SCREEN_WIDTH,y))

    frame_rect = pygame.Rect(30,70,SCREEN_WIDTH-60,SCREEN_HEIGHT-120)
    pygame.draw.rect(surface, FRAME_COLOR, frame_rect, 6, border_radius=20)


def main():
    ball = Ball()
    paddle = Paddle()

    bumpers = [
        Bumper(150,210,24,30,CYAN),
        Bumper(350,210,24,30,PINK),
        Bumper(150,300,20,20,ORANGE),
        Bumper(350,300,20,20,ORANGE),
        Bumper(250,255,28,40,RED),
        Bumper(110,360,18,15,CYAN),
        Bumper(390,360,18,15,PINK),
        Bumper(200,410,20,20,ORANGE),
        Bumper(300,410,20,20,ORANGE),
    ]

    spinners = [
        Spinner(180,470,26,25),
        Spinner(320,520,26,25),
    ]

    score = 0
    best_score = 0   # ←ベストスコア保持
    balls_left = 2
    game_over = False
    waiting_launch = True

    while True:
        CLOCK.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    score = 0
                    balls_left = 2
                    game_over = False
                    waiting_launch = True
                    ball.reset()

                if event.key == pygame.K_SPACE and not game_over:
                    waiting_launch = False

        keys = pygame.key.get_pressed()

        if not game_over:
            paddle.update(keys)

            if not waiting_launch:
                ball.update()

            for b in bumpers:
                score += b.collide(ball)
                b.update()

            for s in spinners:
                score += s.collide(ball)
                s.update()

            if not waiting_launch:
                paddle.collide(ball)

            # 下に落ちたら
            if not waiting_launch and ball.y - ball.radius > SCREEN_HEIGHT - 60:
                balls_left -= 1

                if score > best_score:
                    best_score = score    # ★ベスト更新

                if balls_left > 0:
                    ball.reset()
                    waiting_launch = True
                else:
                    game_over = True

        draw_background(SCREEN)

        for b in bumpers:
            b.draw(SCREEN)
        for s in spinners:
            s.draw(SCREEN)

        paddle.draw(SCREEN)
        ball.draw(SCREEN)

        # スコア類
        SCREEN.blit(FONT_MED.render(f"SCORE: {score}", True, WHITE), (40, 80))
        SCREEN.blit(FONT_MED.render(f"BALLS: {balls_left}", True, WHITE),
                    (SCREEN_WIDTH - 140, 80))

        # ★ベストスコア表示
        SCREEN.blit(FONT_SMALL.render(f"BEST: {best_score}", True, WHITE),
                    (SCREEN_WIDTH//2 - 40, 82))

        if waiting_launch and not game_over:
            msg = FONT_SMALL.render("Press SPACE to launch", True, WHITE)
            SCREEN.blit(msg, (SCREEN_WIDTH//2 - msg.get_width()//2, 110))

        if game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0,0,0,150))
            SCREEN.blit(overlay, (0,0))

            msg = FONT_LARGE.render("GAME OVER", True, WHITE)
            SCREEN.blit(msg,
                (SCREEN_WIDTH//2 - msg.get_width()//2,
                 SCREEN_HEIGHT//2 - msg.get_height()))

            msg2 = FONT_SMALL.render("Press R to retry", True, WHITE)
            SCREEN.blit(msg2,
                (SCREEN_WIDTH//2 - msg2.get_width()//2,
                 SCREEN_HEIGHT//2 + 10))

        pygame.display.flip()


if __name__ == "__main__":
    main()
