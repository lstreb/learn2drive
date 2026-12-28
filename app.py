"""Pygame window, modes, panels and chart."""

import math

import pygame

from config import WIDTH, HEIGHT, FPS, TITLE, BLACK, WHITE, ROAD_WIDTH
from track import Track
from car import Car
from sensors import read_sensors, draw_sensors
from progress import make_checkpoints, draw_checkpoints, LapTracker
from ui import Button, ButtonBar

MODES = [
    ("edit", "Edit Track"),
    ("car", "Place Car"),
    ("train", "Train"),
    ("evaluate", "Evaluate"),
]


def draw_info_box(screen, font, tool, slot, message, distances, tracker=None):
    """White box at the bottom left: tools and sensors on top, lap progress below."""
    sensors_text = " ".join(str(round(d)) for d in distances)
    lines = [f"Tool: {tool}   Slot: track{slot}   Sensors: {sensors_text}   {message}"]

    if tracker is not None:
        total = len(tracker.checkpoints)
        lap_time = tracker.frames / FPS
        best = f"{tracker.best_lap:.1f}s" if tracker.best_lap is not None else "—"
        lines.append(f"CP {tracker.passed}/{total}   Laps {tracker.laps}   Time {lap_time:.1f}s   Best {best}")

    labels = [font.render(line, True, BLACK) for line in lines]
    height = sum(label.get_height() for label in labels)
    width = max(label.get_width() for label in labels)
    top = HEIGHT - 30 - height

    box = pygame.Rect(30, top, width, height).inflate(20, 12)
    pygame.draw.rect(screen, WHITE, box, border_radius=6)
    pygame.draw.rect(screen, BLACK, box, width=1, border_radius=6)

    y = top
    for label in labels:
        screen.blit(label, (30, y))
        y += label.get_height()


def draw_start_line(screen, start_pos, start_angle):
    """White line across the road at the start position."""
    angle = math.radians(start_angle)
    side_x = -math.sin(angle) * ROAD_WIDTH / 2
    side_y = math.cos(angle) * ROAD_WIDTH / 2
    line_start = (start_pos[0] + side_x, start_pos[1] + side_y)
    line_end = (start_pos[0] - side_x, start_pos[1] - side_y)
    pygame.draw.line(screen, WHITE, line_start, line_end, 6)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 15)
    ui_font = pygame.font.SysFont("arial", 13)
    title_font = pygame.font.SysFont("arial", 13, bold=True)

    mode_buttons = {key: Button(label, ui_font) for key, label in MODES}
    reset_button = Button("Reset", ui_font, outlined=True)
    top_bar = ButtonBar(20, 20, [list(mode_buttons.values()), [reset_button]],
                        title="Learn2Drive", title_font=title_font)

    # Second bar: the options of the current mode, just under the top bar.
    small = {"height": 32, "padding": 10}
    options_y = top_bar.rect.bottom + 8

    draw_button = Button("Draw", ui_font, **small)
    erase_button = Button("Erase", ui_font, **small)
    slot_buttons = {n: Button(f"Track {n}", ui_font, **small) for n in (1, 2, 3)}
    save_button = Button("Save", ui_font, outlined=True, **small)
    load_button = Button("Load", ui_font, outlined=True, **small)
    edit_bar = ButtonBar(20, options_y, [[draw_button, erase_button],
                                         list(slot_buttons.values()),
                                         [save_button, load_button]])

    start_train_button = Button("Start training", ui_font, outlined=True, **small)
    pause_train_button = Button("Pause training", ui_font, outlined=True, **small)
    train_bar_idle = ButtonBar(20, options_y, [[start_train_button]])
    train_bar_running = ButtonBar(20, options_y, [[pause_train_button]])

    eval_slot_buttons = {n: Button(f"Track {n}", ui_font, **small) for n in (1, 2, 3)}
    run_eval_button = Button("Run evaluation", ui_font, outlined=True, **small)
    stop_eval_button = Button("Stop", ui_font, outlined=True, **small)
    eval_bar_idle = ButtonBar(20, options_y, [list(eval_slot_buttons.values()), [run_eval_button]])
    eval_bar_running = ButtonBar(20, options_y, [list(eval_slot_buttons.values()), [stop_eval_button]])

    track = Track()
    track.load("track1")
    checkpoints = make_checkpoints(track.path)
    show_checkpoints = True
    car = Car()
    tracker = LapTracker(checkpoints)

    drawing = False
    mode = "edit"
    tool = "draw"
    slot = 1
    training = False
    evaluating = False
    eval_slot = 2

    def current_options_bar():
        """The second bar for the current mode, or None if the mode has no options."""
        if mode == "edit":
            return edit_bar
        if mode == "train":
            return train_bar_running if training else train_bar_idle
        if mode == "evaluate":
            return eval_bar_running if evaluating else eval_bar_idle
        return None
    message = ""

    start_pos = (730, 215)
    start_angle = 180
    placing = False

    car.reset(start_pos[0], start_pos[1], start_angle)
    tracker.reset(start_pos, start_angle)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if top_bar.contains(event.pos):
                    clicked = top_bar.button_at(event.pos)
                    if clicked is reset_button:
                        car.reset(start_pos[0], start_pos[1], start_angle)
                        tracker.reset(start_pos, start_angle)
                        message = ""
                    else:
                        for key, button in mode_buttons.items():
                            if clicked is button:
                                mode = key
                                training = False
                                evaluating = False
                                message = ""
                elif current_options_bar() is not None and current_options_bar().contains(event.pos):
                    clicked = current_options_bar().button_at(event.pos)
                    if clicked is draw_button:
                        tool = "draw"
                    elif clicked is erase_button:
                        tool = "erase"
                    elif clicked is save_button:
                        track.save(f"track{slot}")
                        message = f"Saved track{slot}"
                    elif clicked is load_button:
                        if track.load(f"track{slot}"):
                            checkpoints = make_checkpoints(track.path)
                            tracker = LapTracker(checkpoints)
                            tracker.reset(start_pos, start_angle)
                            message = f"Loaded track{slot}"
                        else:
                            message = f"track{slot} not found"
                    elif clicked is start_train_button:
                        training = True
                        message = "Training is added in the next phase"
                    elif clicked is pause_train_button:
                        training = False
                        message = ""
                    elif clicked is run_eval_button:
                        evaluating = True
                        message = "Evaluation is added in a later phase"
                    elif clicked is stop_eval_button:
                        evaluating = False
                        message = ""
                    for n, button in slot_buttons.items():
                        if clicked is button:
                            slot = n
                    for n, button in eval_slot_buttons.items():
                        if clicked is button:
                            eval_slot = n
                elif mode == "car":
                    if track.is_road(*event.pos):
                        start_pos = event.pos
                        placing = True
                        message = "Drag to set the direction"
                    else:
                        message = "Place the car on the road"
                elif mode == "edit":
                    drawing = True
                    track.paint(event.pos, erase=(tool == "erase"))

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                x, y = event.pos
                print(event.pos, "road" if track.is_road(x, y) else "grass")

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if placing:
                    placing = False
                    car.reset(start_pos[0], start_pos[1], start_angle)
                    tracker.reset(start_pos, start_angle)
                    message = "Car placed"
                drawing = False
                track.end_stroke()

            elif event.type == pygame.MOUSEMOTION:
                if placing:
                    dx = event.pos[0] - start_pos[0]
                    dy = event.pos[1] - start_pos[1]
                    if dx != 0 or dy != 0:
                        start_angle = math.degrees(math.atan2(dy, dx)) % 360
                elif drawing:
                    track.paint(event.pos, erase=(tool == "erase"))

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_d:
                    mode = "edit"
                    tool = "draw"
                elif event.key == pygame.K_e:
                    mode = "edit"
                    tool = "erase"
                elif event.key == pygame.K_p:
                    mode = "car"
                elif event.key == pygame.K_r:
                    car.reset(start_pos[0], start_pos[1], start_angle)
                    tracker.reset(start_pos, start_angle)
                    message = ""
                elif event.key == pygame.K_k:
                    show_checkpoints = not show_checkpoints
                elif event.key == pygame.K_c:
                    track.clear()
                    message = "Cleared"
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    slot = event.key - pygame.K_0
                elif event.key == pygame.K_s:
                    track.save(f"track{slot}")
                    message = f"Saved track{slot}"
                elif event.key == pygame.K_l:
                    if track.load(f"track{slot}"):
                        checkpoints = make_checkpoints(track.path)
                        tracker = LapTracker(checkpoints)
                        tracker.reset(start_pos, start_angle)
                        message = f"Loaded track{slot}"
                    else:
                        message = f"track{slot} not found"

        keys = pygame.key.get_pressed()
        direction = 0
        if keys[pygame.K_LEFT]:
            direction = -1
        elif keys[pygame.K_RIGHT]:
            direction = 1

        if not placing:
            car.change_direction(direction)
            car.update()

            if car.is_crashed(track):
                car.speed = 0
                message = "Crash"
            else:
                event = tracker.update(car)
                if event == "checkpoint":
                    message = f"CP {tracker.passed}/{len(tracker.checkpoints)}"
                elif event == "lap":
                    message = f"Lap {tracker.laps}: {tracker.last_lap:.1f}s (best {tracker.best_lap:.1f}s)"
                elif event == "backwards":
                    message = "Wrong way"

        distances, ends = read_sensors(car, track)

        track.draw(screen)
        draw_start_line(screen, start_pos, start_angle)
        if show_checkpoints:
            draw_checkpoints(screen, tracker.checkpoints, tracker.next_index)
        draw_sensors(screen, car, distances, ends)
        car.draw(screen)

        if placing:
            angle = math.radians(start_angle)
            end = (start_pos[0] + 40 * math.cos(angle), start_pos[1] + 40 * math.sin(angle))
            pygame.draw.line(screen, BLACK, start_pos, end, 3)
            pygame.draw.circle(screen, BLACK, start_pos, 5)

        shown_tool = tool if mode == "edit" else mode
        draw_info_box(screen, font, shown_tool, slot, message, distances, tracker)

        for key, button in mode_buttons.items():
            button.active = (key == mode)
        top_bar.draw(screen)

        draw_button.active = (tool == "draw")
        erase_button.active = (tool == "erase")
        for n, button in slot_buttons.items():
            button.active = (n == slot)
        for n, button in eval_slot_buttons.items():
            button.active = (n == eval_slot)
        options_bar = current_options_bar()
        if options_bar is not None:
            options_bar.draw(screen)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()