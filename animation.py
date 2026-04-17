import pygame
import random
import math

pygame.init()

WIDTH, HEIGHT = 1000, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Automatic Braking System Simulation")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 22)

# Colors
SKY = (180, 220, 255)
ROAD = (50, 50, 50)
LANE = (240, 240, 240)
CAR_COLOR = (30, 144, 255)
WHEEL = (20, 20, 20)
BRAKE_LIGHT = (255, 0, 0)
OBSTACLE_COLOR = (200, 50, 50)
SENSOR_COLOR = (0, 255, 0)
CAMERA_COLOR = (255, 165, 0)

# Car
car_x = 120
car_y = HEIGHT // 2 + 40
car_w, car_h = 90, 40
speed = 6
max_speed = 6
acceleration = 0.05
braking = False

# Sensor settings
SAFE_DISTANCE = 180

# Obstacle
def spawn_obstacle():
    return {
        "x": random.randint(600, 900),
        "y": HEIGHT // 2 + 30,
        "w": 40,
        "h": 60
    }

obstacle = spawn_obstacle()

def draw_road():
    screen.fill(SKY)
    pygame.draw.rect(screen, ROAD, (0, HEIGHT//2, WIDTH, HEIGHT//2))
    for i in range(0, WIDTH, 60):
        pygame.draw.rect(screen, LANE, (i, HEIGHT//2 + 70, 40, 6))

def draw_car(x, y, braking):
    pygame.draw.rect(screen, CAR_COLOR, (x, y, car_w, car_h), border_radius=8)
    pygame.draw.circle(screen, WHEEL, (x + 20, y + car_h), 10)
    pygame.draw.circle(screen, WHEEL, (x + car_w - 20, y + car_h), 10)
    if braking:
        pygame.draw.rect(screen, BRAKE_LIGHT, (x - 8, y + 8, 8, 10))
        pygame.draw.rect(screen, BRAKE_LIGHT, (x - 8, y + car_h - 18, 8, 10))

def draw_obstacle(obs):
    pygame.draw.rect(screen, OBSTACLE_COLOR, (obs["x"], obs["y"], obs["w"], obs["h"]))

def draw_sensor_zone():
    pygame.draw.line(screen, SENSOR_COLOR,
                     (car_x + car_w, car_y + car_h//2),
                     (car_x + car_w + SAFE_DISTANCE, car_y + car_h//2), 3)

def draw_camera_zone():
    points = [
        (car_x + car_w, car_y + car_h//2),
        (car_x + car_w + SAFE_DISTANCE, car_y),
        (car_x + car_w + SAFE_DISTANCE, car_y + car_h + 20)
    ]
    pygame.draw.polygon(screen, CAMERA_COLOR, points, 2)

running = True
while running:
    clock.tick(60)
    draw_road()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Distance calculation
    distance = obstacle["x"] - (car_x + car_w)
    object_detected = distance > 0

    # Braking logic
    if object_detected and distance < SAFE_DISTANCE:
        braking = True
    else:
        braking = False

    # Smooth speed control
    if braking:
        speed -= 0.15
        if speed < 0:
            speed = 0
    else:
        speed += acceleration
        if speed > max_speed:
            speed = max_speed

    car_x += speed

    # Respawn obstacle after stop
    if speed == 0 and distance < 10:
        pygame.time.delay(1200)
        car_x = 120
        speed = max_speed
        obstacle = spawn_obstacle()

    draw_sensor_zone()
    draw_camera_zone()
    draw_car(car_x, car_y, braking)
    draw_obstacle(obstacle)

    # Info text
    status = "BRAKING" if braking else "MOVING"
    texts = [
        f"Speed: {round(speed,2)}",
        f"Distance: {max(0, int(distance))}",
        f"Vision Detection: {object_detected}",
        f"Status: {status}"
    ]

    for i, t in enumerate(texts):
        screen.blit(font.render(t, True, (0,0,0)), (20, 20 + i*28))

    pygame.display.update()

pygame.quit()
