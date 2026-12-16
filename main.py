import pygame
from math import cos, sin, radians
from random import random


class Button:
    def __init__(self, x, y, width, height, text, color, txt_font):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.text_surface = txt_font.render(text, True, (0, 0, 0))
        self.text_rect = self.text_surface.get_rect(center=self.rect.center)

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=8)
        surface.blit(self.text_surface, self.text_rect)

    def clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False


class Segment:
    def __init__(self, center, r, option_string, angle_range, color):
        self.cx, self.cy = center
        self.r = r
        self.option_string = option_string
        self.angle_range = angle_range
        self.color = color

    def draw(self, surface, angle_off, txt_font):
        start, end = self.angle_range
        start += angle_off
        end += angle_off

        points = [(self.cx, self.cy), (self.cx + self.r * cos(radians(start)), self.cy + self.r * sin(radians(start)))]

        step = 1
        for a in range(int(start), int(end), step):
            rad = radians(a)
            x = self.cx + self.r * cos(rad)
            y = self.cy + self.r * sin(rad)
            points.append((x, y))

        points.append((self.cx + self.r * cos(radians(end)), self.cy + self.r * sin(radians(end))))
        pygame.draw.polygon(surface, self.color, points)
        pygame.draw.polygon(surface, (0, 0, 0), points, width=4)

        option_txt = txt_font.render(self.option_string, True, (0, 0, 0))
        option_rot = pygame.transform.rotate(option_txt, -(start + end)/2)
        option_rect = option_rot.get_rect(center=(self.cx + self.r/3 * cos(radians((start + end)/2)), self.cy + self.r/3 * sin(radians((start + end)/2))))
        surface.blit(option_rot, option_rect)


white = (255, 255, 255)
gray = (100, 100, 100)
black = (0, 0, 0)
red = (255, 0, 0)
green = (0, 255, 0)
blue = (0, 0, 255)

pygame.init()

width = 720
height = 720

screen = pygame.display.set_mode((width, height))
clock = pygame.time.Clock()
pygame.display.set_caption("Wheel spinner")
running = True

font = pygame.font.Font('freesansbold.ttf', 32)
title = font.render("Wheel spinner", True, black, gray)
title_rect = title.get_rect()
title_rect.center = (width // 2, 100 // 2)

option_font = pygame.font.Font('freesansbold.ttf', 16)

spin_button = Button(width // 2 - 50, 650, 100, 50, "Spin", (200, 200, 200), option_font)
spinning = False
angle = 0
v_angle = 0
d_angle = -0.1

angle = 0

with open("options.txt") as file:
    options = [line.strip() for line in file]
colors = [red, green, blue]
num_segments = len(options)
wheel = [Segment((width // 2, height // 2), 250, options[i], (360/num_segments * i, 360/num_segments * (i+1)), colors[i % 3]) for i in range(num_segments)]
winner = ""
show_winner = False
wait = 0

dismiss_button = Button(width // 2 - 50, height // 2 + 140, 100, 50, "OK", (200, 200, 200), option_font)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if spin_button.clicked(event) and not spinning:
            v_angle = 8.436 * (2 + random())
            spinning = True

        if dismiss_button.clicked(event) and show_winner:
            spinning = False
            show_winner = False
            winner = ""

    screen.fill(gray)
    screen.blit(title, title_rect)

    if spinning:
        if v_angle > 0:
            angle += v_angle
            v_angle += d_angle
        elif not winner:
            for seg in wheel:
                check_angle = ((seg.angle_range[0] + angle) % 360, (seg.angle_range[1] + angle) % 360)
                if check_angle[0] - check_angle[1] > 0:
                    winner = seg.option_string
                    wait = 30
        elif wait > 0:
            wait -= 1
        else:
            show_winner = True

    spin_button.draw(screen)

    for seg in wheel:
        seg.draw(screen, angle, option_font)

    tri_points = [(width // 2 + 260, (height - 75) // 2 + 60), (width // 2 + 260, (height - 75) // 2 + 40),
                  (width // 2 + 240, (height - 75) // 2 + 50)]
    pygame.draw.polygon(screen, (0, 0, 0), tri_points)

    if show_winner:
        winner_display = pygame.Rect(width // 2 - 200, height // 2 - 200, 400, 400)
        pygame.draw.rect(screen, gray, winner_display)
        pygame.draw.rect(screen, black, winner_display, width=4)

        winner_title = font.render("Winner:", True, black, gray)
        winner_rect = winner_title.get_rect()
        winner_rect.center = (width // 2, height // 2 - 160)
        screen.blit(winner_title, winner_rect)

        option_title = font.render(winner, True, black, gray)
        option_rect = option_title.get_rect()
        option_rect.center = (width // 2, height // 2)
        screen.blit(option_title, option_rect)

        dismiss_button.draw(screen)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()