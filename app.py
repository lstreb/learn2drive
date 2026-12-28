"""Pygame window, modes, panels and chart."""

import math

import pygame

from config import WIDTH, HEIGHT, FPS, TITLE, BLACK, WHITE, ROAD_WIDTH
from track import Track
from car import Car
from sensors import read_sensors, draw_sensors
from progress import make_checkpoints, draw_checkpoints, LapTracker
from ui import Button, ButtonBar, make_panel_fonts, draw_panel

def fmt(value, pattern):
    """Format a number for the panel, or a dash if there is no value yet.

    Example: fmt(21.34, "{:.1f}s") -> "21.3s", fmt(None, "{:.1f}s") -> "—"
    """
    return "—" if value is None else pattern.format(value)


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
    panel_fonts = make_panel_fonts()

    mode_buttons = {key: Button(label, ui_font) for key, label in MODES}
    reset_button = Button("Reset", ui_font, outlined=True)
    top_bar = ButtonBar(20, 20, [list(mode_buttons.values()), [reset_button]],
                        title="Learn2Drive", title_font=title_font)

    small = {"height": 32, "padding": 10}
    options_y = top_bar.rect.bottom + 8

    draw_button = Button("Draw", ui_font, **small)
    erase_button = Button("Erase", ui_font, **small)
    clear_button = Button("Clear", ui_font, outlined=True, **small)
    slot_buttons = {n: Button(f"Track {n}", ui_font, **small) for n in (1, 2, 3)}
    save_button = Button("Save", ui_font, outlined=True, **small)
    load_button = Button("Load", ui_font, outlined=True, **small)
    edit_bar = ButtonBar(20, options_y, [[draw_button, erase_button, clear_button],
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
    car = Car()
    tracker = LapTracker([])
    car_placed = False
    start_pos = None
    start_angle = 0
    placing = False

    mode = "edit"
    tool = "draw"
    slot = 1
    eval_slot = 2
    training = False
    evaluating = False
    drawing = False
    show_checkpoints = False

    train_stats = {"episode": 0, "reward": 0.0, "avg_reward": None,
                   "success": None, "best_lap": None, "epsilon": 1.0,
                   "avg_history": []}
    eval_stats = {"laps": 0, "success": None, "last_lap": None, "best_lap": None,
                  "lap_times": []}
    message = "Draw a track: drag on the grass in one stroke, ending where you started"

    def current_options_bar():
        """The second bar for the current mode, or None if the mode has no options."""
        if mode == "edit":
            return edit_bar
        if mode == "train":
            return train_bar_running if training else train_bar_idle
        if mode == "evaluate":
            return eval_bar_running if evaluating else eval_bar_idle
        return None

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                options_bar = current_options_bar()

                if top_bar.contains(event.pos):
                    clicked = top_bar.button_at(event.pos)
                    if clicked is reset_button:
                        if car_placed:
                            car.reset(start_pos[0], start_pos[1], start_angle)
                            tracker.reset(start_pos, start_angle)
                            message = ""
                        else:
                            message = "Place the car first"
                    else:
                        for key, button in mode_buttons.items():
                            if clicked is button and key != mode:
                                if mode == "edit":
                                    tracker = LapTracker(make_checkpoints(track.path))
                                    if car_placed:
                                        tracker.reset(start_pos, start_angle)
                                mode = key
                                training = False
                                evaluating = False
                                message = ""

                elif options_bar is not None and options_bar.contains(event.pos):
                    clicked = options_bar.button_at(event.pos)
                    if clicked is draw_button:
                        tool = "draw"
                    elif clicked is erase_button:
                        tool = "erase"
                    elif clicked is clear_button:
                        track.clear()
                        car_placed = False
                        message = "Cleared"
                    elif clicked is save_button:
                        track.save(f"track{slot}")
                        message = f"Saved track{slot}"
                    elif clicked is load_button:
                        if track.load(f"track{slot}"):
                            car_placed = False
                            message = f"Loaded track{slot}. Now place the car."
                        else:
                            message = f"track{slot} not found"
                    elif clicked is start_train_button:
                        if track.is_empty():
                            message = "Draw a track first"
                        elif not car_placed:
                            message = "Place the car first"
                        else:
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
                    elif track.is_empty():
                        message = "Draw a track first"
                    else:
                        message = "Place the car on the road"

                elif mode == "edit":
                    drawing = True
                    track.paint(event.pos, erase=(tool == "erase"))

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if placing:
                    placing = False
                    car_placed = True
                    car.reset(start_pos[0], start_pos[1], start_angle)
                    tracker = LapTracker(make_checkpoints(track.path))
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

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_k:
                show_checkpoints = not show_checkpoints

        driving = car_placed and ((mode == "train" and training) or (mode == "evaluate" and evaluating))
        if driving and car.speed > 0:
            direction = 0
            car.change_direction(direction)
            car.update()

            if car.is_crashed(track):
                car.speed = 0
                message = "Crash"
            else:
                progress = tracker.update(car)
                if progress == "checkpoint":
                    message = f"CP {tracker.passed}/{len(tracker.checkpoints)}"
                elif progress == "lap":
                    message = f"Lap {tracker.laps}: {tracker.last_lap:.1f}s (best {tracker.best_lap:.1f}s)"
                elif progress == "backwards":
                    message = "Wrong way"

        track.draw(screen)
        if show_checkpoints:
            draw_checkpoints(screen, tracker.checkpoints, tracker.next_index)

        distances = []
        if car_placed and not placing:
            distances, ends = read_sensors(car, track)
            draw_start_line(screen, start_pos, start_angle)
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

        if mode == "evaluate":
            status = "Evaluating" if evaluating else "Paused"
            metrics = [
                ("Track", f"T{eval_slot}"),
                ("Laps", str(eval_stats["laps"])),
                ("Success", fmt(eval_stats["success"], "{:.0f}%")),
                ("Last lap", fmt(eval_stats["last_lap"], "{:.1f}s")),
                ("Best lap", fmt(eval_stats["best_lap"], "{:.1f}s")),
                ("ε", "0.00"),
            ]
            lap_times = eval_stats["lap_times"][-40:]
            chart = {"title": "Lap time per run (s)", "values": lap_times,
                     "first": "run 1", "last": f"run {len(lap_times)}"}
            draw_panel(screen, panel_fonts, "Evaluation · ε = 0", status, evaluating, metrics,
                       dark=True, chart=chart)
        else:
            if mode == "train":
                status = "Training" if training else "Paused"
            else:
                status = "Idle"
            metrics = [
                ("Episode", str(train_stats["episode"])),
                ("Reward", f"{train_stats['reward']:.1f}"),
                ("Avg 50", fmt(train_stats["avg_reward"], "{:.1f}")),
                ("Success", fmt(train_stats["success"], "{:.0f}%")),
                ("Best lap", fmt(train_stats["best_lap"], "{:.1f}s")),
                ("ε", f"{train_stats['epsilon']:.2f}"),
            ]
            history = train_stats["avg_history"][-200:]
            first_episode = train_stats["episode"] - len(history) + 1
            chart = {"title": "Avg reward", "values": history,
                     "first": f"ep {first_episode}", "last": f"ep {train_stats['episode']}"}
            draw_panel(screen, panel_fonts, "Training", status, training, metrics, chart=chart)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()