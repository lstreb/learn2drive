"""Pygame window, modes, panels and chart."""

import pygame

from config import WIDTH, HEIGHT, FPS, TITLE, BLACK, WHITE
from track import Track
from car import Car

def draw_info_box(screen, font, tool, slot, message):
    """Small white box at the bottom left with the tool, slot and last message."""
    text = f"Tool: {tool}   Slot: track{slot}   {message}"
    label = font.render(text, True, BLACK)

    text_pos = (30, HEIGHT - 44)
    box = label.get_rect(topleft=text_pos).inflate(20, 12)

    pygame.draw.rect(screen, WHITE, box, border_radius=6)
    pygame.draw.rect(screen, BLACK, box, width=1, border_radius=6)
    screen.blit(label, text_pos)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 15)

    track = Track()
    track.load("track1")                     # NOVO: começa com a pista 1
    car = Car()
    car.reset(800, 127, 180)

    drawing = False
    tool = "draw"
    slot = 1
    message = ""

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                drawing = True
                track.paint(event.pos, erase=(tool == "erase"))

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                x, y = event.pos
                print(event.pos, "road" if track.is_road(x, y) else "grass")

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                drawing = False
                track.end_stroke()

            elif event.type == pygame.MOUSEMOTION and drawing:
                track.paint(event.pos, erase=(tool == "erase"))

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_d:
                    tool = "draw"
                elif event.key == pygame.K_e:
                    tool = "erase"
                elif event.key == pygame.K_c:
                    track.clear()
                    message = "Cleared"
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):   # NOVO: escolher o slot
                    slot = event.key - pygame.K_0
                elif event.key == pygame.K_s:
                    track.save(f"track{slot}")
                    message = f"Saved track{slot}"
                elif event.key == pygame.K_l:                             # NOVO: carregar
                    if track.load(f"track{slot}"):
                        message = f"Loaded track{slot}"
                    else:
                        message = f"track{slot} not found"
                                                   # NOVO: bloco inteiro
        keys = pygame.key.get_pressed()
        direction = 0
        if keys[pygame.K_LEFT]:
            direction = -1
        elif keys[pygame.K_RIGHT]:
            direction = 1
        car.change_direction(direction)
        car.update()

        track.draw(screen)
        car.draw(screen)
        draw_info_box(screen, font, tool, slot, message)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()