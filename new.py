import pygame
import math
import random

pygame.init()

SCREEN_WIDTH = 480
SCREEN_HEIGHT = 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

BLACK = (0, 0, 0)
RED = (255, 50, 50)
FOLDER_YELLOW = (255, 220, 100)
FOLDER_DARK = (200, 170, 60)

class Ball:
    def __init__(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        self.r = 50
        self.pulse = 0
    
    def draw(self, s):
        self.pulse += 0.05
        pr = self.r + math.sin(self.pulse) * 5
        pygame.draw.circle(s, RED, (int(self.x), int(self.y)), int(pr))
        pygame.draw.circle(s, (255, 100, 100), 
                          (int(self.x-10), int(self.y-10)), int(pr*0.4))
    
    def get_rect(self):
        return pygame.Rect(self.x-self.r, self.y-self.r, self.r*2, self.r*2)

class Folder:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.w = 80
        self.h = 60
        self.drag = False
        self.off_x = 0
        self.off_y = 0
        self.used = False
    
    def draw(self, s):
        pygame.draw.rect(s, FOLDER_YELLOW, (self.x, self.y+10, self.w, self.h-10))
        pygame.draw.rect(s, FOLDER_DARK, (self.x, self.y, self.w-20, 20))
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)
    
    def handle(self, e):
        if self.used:
            return False
        if e.type == pygame.MOUSEBUTTONDOWN:
            if self.get_rect().collidepoint(e.pos):
                self.drag = True
                self.off_x = self.x - e.pos[0]
                self.off_y = self.y - e.pos[1]
        elif e.type == pygame.MOUSEBUTTONUP:
            self.drag = False
        elif e.type == pygame.MOUSEMOTION and self.drag:
            self.x = e.pos[0] + self.off_x
            self.y = e.pos[1] + self.off_y
            self.x = max(0, min(SCREEN_WIDTH-self.w, self.x))
            self.y = max(0, min(SCREEN_HEIGHT-self.h, self.y))
        return self.drag
class Shape:
    def __init__(self, x, y, glitch=0):
        self.x = x
        self.y = y
        self.type = random.choice(['circle', 'square', 'triangle'])
        self.size = random.randint(15, 35)
        self.color = random.choice([
            (255, 100, 100), (100, 255, 100), (100, 100, 255),
            (255, 255, 100), (255, 100, 255), (100, 255, 255)
        ])
        # Velocidade consistente - não muda durante a vida
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(4, 7)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = 180
        self.glitch = glitch
        self.rot = random.randint(0, 360)
        self.rot_spd = random.uniform(-6, 6)
    
    def update(self):
        # Movimento linear constante - sem travamento
        self.x += self.vx
        self.y += self.vy
        self.life -= 2
        self.rot += self.rot_spd
    
    def off_screen(self):
        # Remove quando sair bem longe da tela
        return (self.x < -150 or self.x > SCREEN_WIDTH + 150 or
                self.y < -150 or self.y > SCREEN_HEIGHT + 150)
    
    def dead(self):
        return self.life <= 0 or self.off_screen()
    
    def draw(self, s):
        if self.life <= 0:
            return
        a = min(255, self.life)
        if self.glitch == 0:
            self._perfect(s, a)
        else:
            self._glitch(s, a)
    
    def _perfect(self, s, a):
        # Surface pequeno ao redor da forma - mais eficiente
        sz = self.size + 10
        surf = pygame.Surface((sz*2, sz*2), pygame.SRCALPHA)
        cx, cy = sz, sz
        
        if self.type == 'circle':
            pygame.draw.circle(surf, (*self.color, a), (cx, cy), self.size)
        elif self.type == 'square':
            r = pygame.Rect(cx-self.size, cy-self.size, self.size*2, self.size*2)
            pygame.draw.rect(surf, (*self.color, a), r)
        elif self.type == 'triangle':
            pts = [(cx, cy-self.size), (cx-self.size, cy+self.size), (cx+self.size, cy+self.size)]
            pygame.draw.polygon(surf, (*self.color, a), pts)
        
        s.blit(surf, (int(self.x-sz), int(self.y-sz)))
    def _glitch(self, s, a):
        # Glitch mais simples - 1 forma principal + 2 fantasmas
        sz = self.size + 20
        surf = pygame.Surface((sz*2, sz*2), pygame.SRCALPHA)
        
        for i in range(min(self.glitch + 1, 3)):
            offset = random.randint(-self.glitch*5, self.glitch*5) if i > 0 else 0
            gc = self.color if i == 0 else (
                min(255, self.color[0] + random.randint(-40, 40)),
                min(255, self.color[1] + random.randint(-40, 40)),
                min(255, self.color[2] + random.randint(-40, 40))
            )
            ca = a if i == 0 else a // 2
            
            cx = sz + offset
            cy = sz + offset
            
            if self.type == 'circle':
                pts = []
                for ang in range(0, 360, 40):
                    rad = math.radians(ang + self.rot)
                    r = self.size * (1.0 if i == 0 else random.uniform(0.8, 1.2))
                    pts.append((cx + math.cos(rad)*r, cy + math.sin(rad)*r))
                pygame.draw.polygon(surf, (*gc, ca), pts)
            elif self.type == 'square':
                d = 0 if i == 0 else self.glitch * 3
                pts = [(cx-self.size+d, cy-self.size+d), (cx+self.size-d, cy-self.size-d),
                       (cx+self.size-d, cy+self.size-d), (cx-self.size+d, cy+self.size+d)]
                pygame.draw.polygon(surf, (*gc, ca), pts)
            elif self.type == 'triangle':
                d = 0 if i == 0 else self.glitch * 5
                pts = [(cx+d, cy-self.size+d), (cx-self.size-d, cy+self.size-d), (cx+self.size-d, cy+self.size-d)]
                pygame.draw.polygon(surf, (*gc, ca), pts)
        
        s.blit(surf, (int(self.x-sz), int(self.y-sz)))

def main():
    clock = pygame.time.Clock()
    ball = Ball()
    folders = []
    shapes = []
    count = 0
    threshold = 10
    
    def spawn():
        x = random.choice([20, SCREEN_WIDTH-100])
        y = random.randint(100, SCREEN_HEIGHT-100)
        folders.append(Folder(x, y))
    
    spawn()
    running = True
    
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            for f in folders:
                if not f.used:
                    f.handle(e)
        
        screen.fill(BLACK)
        
        # Colisão
        for f in folders[:]:
            if not f.used and f.get_rect().colliderect(ball.get_rect()):
                f.used = True
                f.drag = False
                count += 1
                glitch = 0 if count < threshold else (count - threshold) // 3 + 1
                # Só 3 formas por vez - máximo 9 na tela
                for _ in range(3):
                    ang = random.uniform(0, 2*math.pi)
                    shapes.append(Shape(ball.x + math.cos(ang)*55,
                                       ball.y + math.sin(ang)*55, glitch))
        
        # Remove pasta e spawna nova
        for f in folders[:]:
            if f.used:
                folders.remove(f)
                spawn()
        
        # Atualiza formas
        for sh in shapes[:]:
            sh.update()
            if sh.dead():
                shapes.remove(sh)
        
        # Desenha tudo
        for sh in shapes:
            sh.draw(screen)
        ball.draw(screen)
        for f in folders:
            f.draw(screen)
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()

if __name__ == "__main__":
    main()
