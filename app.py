"""Pygame window, modes, panels and chart."""

import pygame

from config import WIDTH, HEIGHT, FPS, TITLE
from track import Track

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    track = Track()

    drawing = False
    tool = "draw"
    slot = 1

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
                elif event.key == pygame.K_s:                             # NEW: save
                    track.save(f"track{slot}")
                    print(f"Saved track{slot}")

        track.draw(screen)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()