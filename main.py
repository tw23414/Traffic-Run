import pygame
import random
import asyncio
import json
import platform
import sys

SUPABASE_URL = "https://rwbnwmzocfomedhcoicf.supabase.co"
SUPABASE_KEY = "sb_publishable_Isl9WHtxwISNGjtfVXIxow_utIDp6Lq"

pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((400, 600))
pygame.display.set_caption("Traffic Run")

clock = pygame.time.Clock()

#assets
car_crash = pygame.mixer.Sound("assets/car_crash.ogg")
pygame.mixer.music.load("assets/car_driving.ogg")
pygame.mixer.music.set_volume(0.4)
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
traffic_speed = 4

FETCH_BRIDGE = """
window.TrafficRun = window.TrafficRun || {};

window.TrafficRun.request = function * (method, url, key, body) {
    let result = null;

    const options = {
        method: method,
        headers: {
            "apikey": key,
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json"
        }
    };

    if (body) {
        options.body = body;
    }

    fetch(url, options)
        .then(async response => {
            result = JSON.stringify({
                status: response.status,
                body: await response.text()
            });
        })
        .catch(error => {
            result = JSON.stringify({
                status: 0,
                body: String(error)
            });
        });

    while (result === null) {
        yield;
    }

    yield result;
};
"""

USERNAME_BRIDGE = """
window.TrafficRun = window.TrafficRun || {};

window.TrafficRun.setupUsername = function() {
    if (window.TrafficRun.usernameInput) return;

    const canvas = document.querySelector("canvas");
    if (!canvas) {
        setTimeout(window.TrafficRun.setupUsername, 250);
        return;
    }

    const input = document.createElement("input");
    input.type = "text";
    input.maxLength = 16;
    input.autocomplete = "off";
    input.spellcheck = false;

    input.style.position = "fixed";
    input.style.zIndex = "9999";
    input.style.fontSize = "16px";
    input.style.background = "white";
    input.style.color = "black";
    input.style.caretColor = "black";
    input.style.border = "2px solid red";
    input.style.outline = "none";
    input.style.padding = "0";

    function position() {
        const r = canvas.getBoundingClientRect();
        input.style.left = (r.left + r.width * 70 / 400) + "px";
        input.style.top = (r.top + r.height * 440 / 600) + "px";
        input.style.width = (r.width * 260 / 400) + "px";
        input.style.height = (r.height * 45 / 600) + "px";
    }

    position();
    window.addEventListener("resize", position);
    document.body.appendChild(input);

    input.addEventListener("input", function() {
            console.log("Username:", input.value);
    });

    window.TrafficRun.usernameInput = input;
    window.TrafficRun.usernameEnter = false;

    input.addEventListener("keydown", function(event) {
        if (event.key === "Enter") {
            window.TrafficRun.usernameEnter = true;
            input.blur();
        }
    });
};

window.TrafficRun.getUsername = function() {
    return window.TrafficRun.usernameInput
        ? window.TrafficRun.usernameInput.value : "";
};
"""

if sys.platform == "emscripten":
    platform.window.eval(FETCH_BRIDGE)
    platform.window.eval(USERNAME_BRIDGE)
    platform.window.eval("""
if ('ontouchstart' in window || navigator.maxTouchPoints > 0) {
    window.TrafficRun.setupUsername();
}
""")

#platform.window.eval(FETCH_BRIDGE)

async def supabase_request(method, url, body=None):
    generator = platform.window.TrafficRun.request(
        method, url, SUPABASE_KEY,
        json.dumps(body) if body is not None else None
    )

    result = await platform.jsiter(generator)
    return json.loads(str(result))

async def get_leaderboard():
    url = (
        SUPABASE_URL
        + "/rest/v1/leaderboard"
        + "?select=username,score"
        + "&order=score.desc"
        + "&limit=3"
    )

    result = await supabase_request("GET", url)
    print("LEADERBOARD RESULT:", result)

    if result["status"] == 200:
        return json.loads(result["body"])

    print("Leaderboard failed:", result)
    return []


async def submit_score(username, score):
    url = SUPABASE_URL + "/rest/v1/rpc/submit_score"

    data = {
        "p_username": username,
        "p_score": score
    }

    result = await supabase_request("POST", url, data)
    print("SUPABASE RESULT:", result)

    if result["status"] not in (200, 201, 204):
        print("Score submission failed:", result)
    else:
        print("Score submitted!")


async def main():
    username = ""
    menu = True
    show_leaderboard = False
    leaderboard_button = pygame.Rect(100, 430, 200, 50)
    back_button = pygame.Rect(100, 450, 200, 50)
    if sys.platform != "emscripten":
        pygame.key.start_text_input()
        
    global alive, alive_timer, spawn_timer

    running = True
    
    leaderboard = await get_leaderboard()

    while running:
        if menu and sys.platform == "emscripten" and platform.window.TrafficRun.usernameInput:
            username = str(platform.window.TrafficRun.getUsername())

            if platform.window.TrafficRun.usernameEnter:
                if username.strip():
                    menu = False
                    pygame.key.stop_text_input()

                platform.window.TrafficRun.usernameEnter = False
                
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if menu:
                if event.type == pygame.TEXTINPUT:
                    if len(username) < 16:
                        username += event.text

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE:
                        username = username[:-1]

                    if event.key == pygame.K_RETURN and username.strip():
                        menu = False
                        pygame.key.stop_text_input()



            if event.type == pygame.MOUSEBUTTONDOWN:
                if show_leaderboard:
                    if back_button.collidepoint(event.pos):
                        show_leaderboard = False

                elif not alive and not menu:
                    if leaderboard_button.collidepoint(event.pos):
                        leaderboard = await get_leaderboard()
                        show_leaderboard = True

                    elif restart_but.collidepoint(event.pos):
                        player.x = 175
                        player.y = 500
                        traffic.clear()
                        alive = True
                        alive_timer = 0
                        spawn_timer = 0
                        pygame.mixer.music.play(-1)

                    elif quit_but.collidepoint(event.pos):
                        running = False

        if alive and not menu:
            alive_timer += 1
            traffic_speed = 4 + (alive_timer // 600) * 0.5
            #trafic:
            spawn_timer += 1

            spawn_interval = max(12, 37 - (alive_timer //600) * 3)

            if spawn_timer >= spawn_interval:
                x = random.choice(lanes)
                colour = random.choice(list(car_images.keys()))
                car = {
                    "rect": pygame.Rect(x, -100, 45, 55),
                    "colour": colour
                    }
                traffic.append(car)
                spawn_timer = 0

            for car in traffic:
                car["rect"].y += traffic_speed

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

                    score = alive_timer // 60

                    if score > 0:
                        await submit_score(username, score)

                    break
            
        screen.fill((50, 50, 60))
        # MAIN MENU
        if menu:
            screen.fill((25, 25, 35))

            title_font = pygame.font.SysFont(None, 55)
            font = pygame.font.SysFont(None, 30)
            score_font = pygame.font.SysFont(None, 28)

            screen.blit(title_font.render("TRAFFIC RUN", True, "white"), (65, 50))
            screen.blit(title_font.render("TOP 3", True, "yellow"), (135, 140))

            if leaderboard:
                for i, entry in enumerate(leaderboard):
                    score_text = score_font.render(
                        f"{i + 1}. {entry['username']} - {entry['score']}s",
                        True, "white"
                    )
                    screen.blit(score_text, (70, 190 + i * 45))
            else:
                screen.blit(score_font.render("No scores yet", True, "white"), (125, 200))

            screen.blit(font.render("Enter your username:", True, "white"), (85, 400))
            pygame.draw.rect(screen, "white", (70, 440, 260, 45), 2)
            screen.blit(font.render(username + "|", True, "white"), (80, 450))
            screen.blit(font.render("Press ENTER to play", True, "lightgray"), (105, 510))


        # GAME
        elif alive:
            screen.fill((50, 50, 60))

            pygame.draw.rect(screen, "darkgreen", bushl)
            pygame.draw.rect(screen, "darkgreen", bushr)
            pygame.draw.rect(screen, "yellow", line1)
            pygame.draw.rect(screen, "yellow", line2)
            pygame.draw.rect(screen, "yellow", line3)

            for car in traffic:
                screen.blit(car_images[car["colour"]], car["rect"])

            screen.blit(player_car, player)

            pygame.draw.rect(screen, "gray", up_but)
            pygame.draw.rect(screen, "gray", down_but)
            pygame.draw.rect(screen, "gray", left_but)
            pygame.draw.rect(screen, "gray", right_but)

            font = pygame.font.SysFont(None, 40)
            screen.blit(font.render("^", True, "white"), (192, 510))
            screen.blit(font.render("v", True, "white"), (192, 555))
            screen.blit(font.render("<", True, "white"), (142, 555))
            screen.blit(font.render(">", True, "white"), (242, 555))

            sfont = pygame.font.SysFont(None, 30)
            screen.blit(sfont.render(f"Time: {alive_timer // 60}", True, "white"), (290, 10))


        # GAME OVER
        elif not show_leaderboard:

            pygame.mixer.music.stop()

            dfont = pygame.font.SysFont(None, 60)
            screen.blit(dfont.render("GAME OVER", True, "white"), (80, 150))

            pygame.draw.rect(screen, "blue", restart_but)
            pygame.draw.rect(screen, "blue", quit_but)
            pygame.draw.rect(screen, "blue", leaderboard_button)

            font = pygame.font.SysFont(None, 28)
            screen.blit(font.render("RESTART", True, "white"), (150, 215))
            screen.blit(font.render("QUIT", True, "white"), (175, 265))
            screen.blit(font.render("LEADERBOARD", True, "white"), (125, 445))


        # LEADERBOARD
        if show_leaderboard:
            screen.fill((25, 25, 35))

            title = pygame.font.SysFont(None, 45)
            font = pygame.font.SysFont(None, 28)

            screen.blit(title.render("LEADERBOARD", True, "yellow"), (75, 100))

            for i, entry in enumerate(leaderboard):
                text = font.render(
                    f"{i + 1}. {entry['username']} - {entry['score']}s",
                    True, "white"
                )
                screen.blit(text, (70, 200 + i * 50))

            pygame.draw.rect(screen, "blue", back_button)
            screen.blit(font.render("BACK", True, "white"), (165, 465))

        pygame.display.flip()

        fps = clock.get_fps()
        print("FPS:", fps)
        clock.tick(60)
        await asyncio.sleep(0)

    pygame.quit()

asyncio.run(main())
