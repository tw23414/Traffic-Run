import pygame
import random
import asyncio

pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((400, 600))
pygame.display.set_caption("Traffic Run")

clock = pygame.time.Clock()

#assets
car_crash = pygame.mixer.Sound("assets/car_crash.ogg")
pygame.mixer.music.load("assets/car_driving.ogg")
pygame.mixer.music.set_volume(0.2)
pygame.mixer.music.play(-1)
player_car = pygame.image.load("assets/player-car.png").convert_alpha()
car_images = {
    "yellow": pygame.image.load("assets/yellow-enemy-car.png").convert_alpha(),
    "green": pygame.image.load("assets/green-enemy-car.png").convert_alpha(),
    "blue": pygame.image.load("assets/blue-enemy-car.png").convert_alpha()
}

#buttons:
restart_but = pygame.Rect(120, 205, 165, 40)
quit_but = pygame.Rect(120, 255, 165, 40)

#mobile buttons
up_but = pygame.Rect(180, 500, 40, 40)
down_but = pygame.Rect(180, 550, 40, 40)
left_but = pygame.Rect(130, 550, 40, 40)
right_but = pygame.Rect(230, 550, 40, 40)

#player:
player = pygame.Rect(175, 500, 40, 50)
alive = True
alive_timer = 0
win = False

#bushes:
bushl = pygame.Rect(0, 0, 50, 600)
bushr = pygame.Rect(350, 0, 50, 600)

#road lanes/lines:
line1 = pygame.Rect(120, 0, 2, 600)
line2 = pygame.Rect(200, 0, 2, 600)
line3 = pygame.Rect(280, 0, 2, 600)
lanes = [62, 137, 212, 287]

traffic = []
spawn_timer = 0

async def main():
    global alive, win, alive_timer, spawn_timer

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_but.collidepoint(event.pos):
                    player.x = 175
                    player.y = 500
                    traffic.clear()
                    alive = True
                    win = False
                    alive_timer = 0
                    spawn_timer = 0
                    pygame.mixer.music.set_volume(0.2)
                    pygame.mixer.music.play(-1)

                if quit_but.collidepoint(event.pos):
                    running = False


        if alive and not win:
            alive_timer += 1
            #trafic:
            spawn_timer += 1

            if spawn_timer == 37:
                x = random.choice(lanes)
                colour = random.choice(list(car_images.keys()))
                car = {
                    "rect": pygame.Rect(x, -100, 45, 55),
                    "colour": colour
                    }
                traffic.append(car)
                spawn_timer = 0

            for car in traffic:
                car["rect"].y += 4

            #movement:
            keys = pygame.key.get_pressed()

            if keys[pygame.K_w]:
                player.y -= 4.5

            if keys[pygame.K_s]:
                player.y += 4.5

            if keys[pygame.K_d]:
                player.x += 4.5

            if keys[pygame.K_a]:
                player.x -= 4.5

            mouse = pygame.mouse.get_pressed()
            touch = pygame.mouse.get_pos()

            if mouse[0]:
                if up_but.collidepoint(touch):
                    player.y -= 4.5
                if down_but.collidepoint(touch):
                    player.y += 4.5
                if left_but.collidepoint(touch):
                    player.x -= 4.5
                if right_but.collidepoint(touch):
                    player.x += 4.5


            #collisions:
            if player.colliderect(bushl):
                player.x = 50

            if player.colliderect(bushr):
                player.x = 300

            if (player.y >= 540):
                player.y = 540

            if (player.y <= 0):
                player.y = 0

            for car in traffic:
                if player.colliderect(car["rect"]):
                    alive = False
                    car_crash.play()

            if alive_timer == 7200:
                win = True
            
        screen.fill((50, 50, 60))
        #drawing game
        pygame.draw.rect(screen, "darkgreen", bushl)
        pygame.draw.rect(screen, "darkgreen", bushr)
        pygame.draw.rect(screen, "yellow", line1)
        pygame.draw.rect(screen, "yellow", line2)
        pygame.draw.rect(screen, "yellow", line3)
        
        for car in traffic:
            screen.blit(car_images[car["colour"]], car["rect"])
            
        screen.blit(player_car, player)
        
        if not alive:
            pygame.mixer.music.stop()
            
            dfont = pygame.font.SysFont(None, 60)
            dtext = dfont.render("GAME OVER", True, "white")
            screen.blit(dtext, (80, 150))
            
            rfont = pygame.font.SysFont(None, 40)
            rtext = rfont.render("RESTART", True, "white")
            screen.blit(rtext, (140, 215))

            qfont = pygame.font.SysFont(None, 40)
            qtext = qfont.render("QUIT", True, "white")
            screen.blit(qtext, (165, 265))

        if win:
            pygame.mixer.music.stop()
            
            wfont = pygame.font.SysFont(None, 60)
            wtext = wfont.render("YOU WIN!", True, "white")
            screen.blit(wtext, (100, 150))

            rfont = pygame.font.SysFont(None, 40)
            rtext = rfont.render("RESTART", True, "white")
            screen.blit(rtext, (140, 215))

            qfont = pygame.font.SysFont(None, 40)
            qtext = qfont.render("QUIT", True, "white")
            screen.blit(qtext, (165, 265))

        #draw mobile controls
        pygame.draw.rect(screen, "gray", up_but)
        pygame.draw.rect(screen, "gray", down_but)
        pygame.draw.rect(screen, "gray", left_but)
        pygame.draw.rect(screen, "gray", right_but)

        font = pygame.font.SysFont(None, 40)

        screen.blit(font.render("^", True, "white"), (192.5, 510))
        screen.blit(font.render("v", True, "white"), (192.5, 555))
        screen.blit(font.render("<", True, "white"), (142.5, 555))
        screen.blit(font.render(">", True, "white"), (242.5, 555))

        pygame.display.flip()

        clock.tick(60)
        await asyncio.sleep(0)

    pygame.quit()

asyncio.run(main())
