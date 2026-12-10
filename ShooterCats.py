from pygame import *
from random import *

import sys, os

def resource_path(relative_path):
    try:
        base = sys._MEIPASS  # carpeta temporal cuando corre como .exe
    except AttributeError:
        base = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(base, relative_path)

# Hace que todos los image.load() busquen en la ruta correcta
_load_original = image.load
image.load = lambda path: _load_original(resource_path(path))

# Inicialización
font.init()
font_text = font.SysFont('Arial', 36)

# Configuración
win_width = 700
win_height = 500
window = display.set_mode((win_width, win_height))
display.set_caption("Maxwell: Skin Toggle System")

goal = 100
# Imágenes
img_back = "galaxy.png"
img_bullet = "Whiskas.png"
img_hero = "GatoMaxwell.png"
img_enemy = "QUEONDACHAVALES.png"
img_los = "Moricion.jpg"
img_win = "Victory.png"

class GameSprite(sprite.Sprite):
    def __init__(self, player_image, player_x, player_y, size_x, size_y, player_speed):
        super().__init__()
        self.image = transform.scale(image.load(player_image), (size_x, size_y))
        self.speed = player_speed
        self.rect = self.image.get_rect()
        self.rect.x = player_x
        self.rect.y = player_y

    def reset(self):
        window.blit(self.image, (self.rect.x, self.rect.y))

class Player(GameSprite):
    def __init__(self, player_image, player_x, player_y, size_x, size_y, player_speed):
        super().__init__(player_image, player_x, player_y, size_x, size_y, player_speed)
        # VARIABLE NUEVA: Para saber qué skin tiene (False = Maxwell, True = Papitas)
        self.is_papita = False 

    def update(self):
        keys = key.get_pressed()
        if keys[K_LEFT] and self.rect.x > 5:
            self.rect.x -= self.speed
        if keys[K_RIGHT] and self.rect.x < win_width - 80:
            self.rect.x += self.speed 

    def fire_normal(self):
        b = Bullet(img_bullet, self.rect.centerx - 15, self.rect.top, 30, 40, -15)
        bullets.add(b)

class Enemy(GameSprite):
    def update(self):
        self.rect.y += self.speed
        global lost
        if self.rect.y > win_height:
            self.rect.x = randint(80, win_width - 80)
            self.rect.y = 0
            lost += 1

class Bullet(GameSprite):
    def update(self):
        self.rect.y += self.speed
        if self.rect.y < -400: 
            self.kill()

class PowerUp(GameSprite):
    def __init__(self, player_image, player_x, player_y, size_x, size_y, player_speed, tipo):
        super().__init__(player_image, player_x, player_y, size_x, size_y, player_speed)
        self.tipo = tipo
    def update(self):
        self.rect.y += self.speed
        if self.rect.y > win_height: self.kill()

# --- INSTANCIAS ---
background = transform.scale(image.load(img_back), (win_width, win_height))
# Ahora el jugador se crea con la clase Player que tiene la variable is_papita
ship = Player(img_hero, win_width//2, win_height - 100, 80, 100, 10)
monsters = sprite.Group()
for i in range(5):
    m = Enemy(img_enemy, randint(80, win_width - 80), -40, 80, 50, randint(1, 3))
    monsters.add(m)

bullets = sprite.Group()
powerups = sprite.Group()

score = 0
lost = 0
last_spawn_score = -1
finish = False
run = True

while run:
    for e in event.get():
        if e.type == QUIT: run = False
        elif e.type == KEYDOWN:
            if e.key == K_SPACE and not finish:
                ship.fire_normal()

            if e.key == K_r and finish == True:
                ship.kill()
                ship = Player(img_hero, win_width//2, win_height - 100, 80, 100, 10)
                for l in bullets:
                    l.kill()
                for j in monsters:
                    j.kill()
                for k in powerups:
                    k.kill()
                for i in range(5):
                    m = Enemy(img_enemy, randint(80, win_width - 80), -40, 80, 50, randint(1, 3))
                    monsters.add(m)
                finish = False
                score = 0
                lost = 0
                last_spawn_score = -1
                


    if not finish:
        window.blit(background, (0,0))
        
        # Marcadores
        window.blit(font_text.render("Puntos: " + str(score), True, (255, 255, 255)), (10, 10))
        window.blit(font_text.render("Fallos: " + str(lost), True, (255, 255, 255)), (10, 45))

        ship.update()
        monsters.update()
        bullets.update()
        powerups.update()

        ship.reset()
        monsters.draw(window)
        bullets.draw(window)
        powerups.draw(window)

        # Generar PowerUps
        if score > 0 and score % 10 == 0 and last_spawn_score != score:
            last_spawn_score = score
            prob = randint(1, 3)
            if prob == 1: 
                p = PowerUp('Papitas.png', randint(50, 650), -50, 60, 60, 4, 'skin')
            elif prob == 2: 
                p = PowerUp('OIIA.png', randint(50, 650), -50, 60, 60, 4, 'super_bala')
            else: 
                p = PowerUp('Happy.png', randint(50, 650), -50, 60, 60, 4, 'hilera')
            powerups.add(p)

        # --- LÓGICA DE PODERES ---
        hits = sprite.spritecollide(ship, powerups, True)
        for p in hits:
            if p.tipo == 'skin':
                # INTERRUPTOR: Si es papita, vuelve a ser Maxwell. Si no, se vuelve papita.
                if ship.is_papita:
                    ship.image = transform.scale(image.load(img_hero), (80, 100))
                    ship.is_papita = False
                else:
                    ship.image = transform.scale(image.load('BUENAS.png'), (80, 100))
                    ship.is_papita = True
            
            elif p.tipo == 'super_bala':
                s_bullet = Bullet(img_bullet, ship.rect.centerx - 150, ship.rect.top - 300, 300, 350, -20)
                bullets.add(s_bullet)
            
            elif p.tipo == 'hilera':
                for x in range(0, win_width, 70):
                    h_bullet = Bullet(img_bullet, x, ship.rect.top, 30, 40, -15)
                    bullets.add(h_bullet)

        # Colisiones balas
        collides = sprite.groupcollide(monsters, bullets, True, True)
        for c in collides:
            score += 1
            monsters.add(Enemy(img_enemy, randint(80, win_width-80), -40, 80, 50, randint(1, 4)))

        if sprite.spritecollide(ship, monsters, False) or lost >= 10:
            finish = True
            window.blit(transform.scale(image.load(img_los), (win_width, win_height)), (0, 0))
            window.blit(font_text.render("Reinicia con la tecla: R" , True, (255, 255, 255)), (10, 10))
        
        if score >= goal:
            finish = True
            img = image.load(img_win)
            window.fill((255, 255, 255))
            window.blit(transform.scale(img, (win_width, win_height)), (0, 0))

        display.update()
    time.delay(30)