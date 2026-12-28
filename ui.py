"""Interface pieces: buttons, bars, the metrics panel, the chart and the hint box."""

import pygame

from config import WIDTH, BLACK, WHITE, LIGHT_GRAY, MID_GRAY

PANEL_WIDTH = 288
PANEL_MARGIN = 20


class Button:
    """A clickable label. Active buttons are drawn filled black with white text."""

    def __init__(self, label, font, height=36, padding=14, outlined=False):
        self.label = label
        self.font = font
        self.outlined = outlined
        self.active = False

        text_width, _ = font.size(label)
        self.rect = pygame.Rect(0, 0, text_width + 2 * padding, height)

    def draw(self, screen):
        if self.active:
            pygame.draw.rect(screen, BLACK, self.rect, border_radius=5)
            color = WHITE
        else:
            if self.outlined:
                pygame.draw.rect(screen, LIGHT_GRAY, self.rect, width=1, border_radius=5)
            color = BLACK

        text = self.font.render(self.label, True, color)
        screen.blit(text, text.get_rect(center=self.rect.center))

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


class ButtonBar:
    """A white bar with a black border holding groups of buttons, split by thin lines."""

    def __init__(self, x, y, groups, title=None, title_font=None, padding=6, gap=4):
        self.groups = groups
        self.title = title
        self.title_font = title_font
        self.separators = []

        button_height = groups[0][0].rect.height
        top = y + padding
        cursor = x + padding

        if title:
            title_width, title_height = title_font.size(title)
            self.title_pos = (cursor + 8, top + (button_height - title_height) // 2)
            cursor += title_width + 16

        for i, group in enumerate(groups):
            if i > 0 or title:
                self.separators.append((cursor + 4, top + 6, button_height - 12))
                cursor += 9
            for button in group:
                button.rect.topleft = (cursor, top)
                cursor += button.rect.width + gap
            cursor -= gap

        self.rect = pygame.Rect(x, y, cursor + padding - x, button_height + 2 * padding)

    def draw(self, screen):
        pygame.draw.rect(screen, WHITE, self.rect, border_radius=8)
        pygame.draw.rect(screen, BLACK, self.rect, width=1, border_radius=8)

        if self.title:
            screen.blit(self.title_font.render(self.title, True, BLACK), self.title_pos)

        for sx, sy, height in self.separators:
            pygame.draw.line(screen, LIGHT_GRAY, (sx, sy), (sx, sy + height))

        for group in self.groups:
            for button in group:
                button.draw(screen)

    def contains(self, pos):
        """True if pos is anywhere on the bar, buttons or not."""
        return self.rect.collidepoint(pos)

    def button_at(self, pos):
        """The button under pos, or None."""
        for group in self.groups:
            for button in group:
                if button.is_clicked(pos):
                    return button
        return None


def make_panel_fonts():
    """Monospaced fonts for the metrics panel (the first one found on the system is used)."""
    names = "menlo,consolas,dejavusansmono,couriernew"
    return {
        "label": pygame.font.SysFont(names, 10),
        "header": pygame.font.SysFont(names, 11),
        "value": pygame.font.SysFont(names, 15),
    }


CHART_SECTION_HEIGHT = 120


def draw_panel(screen, fonts, title, status, running, metrics, dark=False, chart=None):
    """The metrics panel at the top right: a header, a 3 x 2 grid of numbers and a chart.

    metrics is a list of 6 (label, value) pairs.
    chart is a dict with "title", "values", "first" and "last" (the labels under the
    chart), or None for no chart. Returns the panel's rectangle.
    """
    x = WIDTH - PANEL_MARGIN - PANEL_WIDTH
    y = PANEL_MARGIN
    header_height = 34
    cell_height = 50
    rows = (len(metrics) + 2) // 3
    grid_bottom = y + header_height + rows * cell_height
    height = grid_bottom - y + (CHART_SECTION_HEIGHT if chart else 0)
    panel = pygame.Rect(x, y, PANEL_WIDTH, height)

    pygame.draw.rect(screen, WHITE, panel, border_radius=8)

    header = pygame.Rect(x, y, PANEL_WIDTH, header_height)
    if dark:
        pygame.draw.rect(screen, BLACK, header, border_top_left_radius=8, border_top_right_radius=8)
        text_color = WHITE
    else:
        pygame.draw.line(screen, LIGHT_GRAY, (x, header.bottom - 1), (panel.right - 1, header.bottom - 1))
        text_color = BLACK

    title_text = fonts["header"].render(title.upper(), True, text_color)
    screen.blit(title_text, (x + 12, header.centery - title_text.get_height() // 2))

    status_text = fonts["header"].render(status, True, text_color)
    status_x = panel.right - 12 - status_text.get_width()
    screen.blit(status_text, (status_x, header.centery - status_text.get_height() // 2))

    dot = (status_x - 9, header.centery)
    if running:
        pygame.draw.circle(screen, text_color, dot, 4)
    else:
        pygame.draw.circle(screen, text_color, dot, 4, 1)

    cell_width = PANEL_WIDTH // 3
    for i, (label, value) in enumerate(metrics):
        col, row = i % 3, i // 3
        cx = x + col * cell_width
        cy = header.bottom + row * cell_height

        if col > 0:
            pygame.draw.line(screen, LIGHT_GRAY, (cx, cy), (cx, cy + cell_height - 1))
        if row > 0:
            pygame.draw.line(screen, LIGHT_GRAY, (cx, cy), (cx + cell_width - 1, cy))

        label_text = fonts["label"].render(label.upper(), True, MID_GRAY)
        value_text = fonts["value"].render(value, True, BLACK)
        screen.blit(label_text, (cx + 12, cy + 9))
        screen.blit(value_text, (cx + 12, cy + 9 + label_text.get_height() + 4))

    if chart:
        section = pygame.Rect(x, grid_bottom, PANEL_WIDTH, CHART_SECTION_HEIGHT)
        pygame.draw.line(screen, LIGHT_GRAY, section.topleft, (section.right - 1, section.top))
        draw_chart(screen, fonts, section, chart)

    pygame.draw.rect(screen, BLACK, panel, width=1, border_radius=8)
    return panel


def draw_chart(screen, fonts, section, chart):
    """A minimal line chart: a title, the line, a baseline and the first/last labels."""
    values = chart["values"]
    left = section.x + 12
    right = section.right - 12

    title = fonts["label"].render(chart["title"].upper(), True, MID_GRAY)
    screen.blit(title, (left, section.y + 10))

    plot_top = section.y + 10 + title.get_height() + 6
    plot_bottom = section.bottom - 26
    pygame.draw.line(screen, LIGHT_GRAY, (left, plot_bottom), (right, plot_bottom))

    if len(values) < 2:
        empty = fonts["label"].render("No data yet", True, MID_GRAY)
        screen.blit(empty, empty.get_rect(center=(section.centerx, (plot_top + plot_bottom) // 2)))
        return

    low, high = min(values), max(values)
    if high == low:
        high = low + 1

    top_label = fonts["label"].render(f"max {high:.0f}", True, MID_GRAY)
    screen.blit(top_label, (right - top_label.get_width(), section.y + 10))

    points = []
    for i, value in enumerate(values):
        px = left + (right - left) * i / (len(values) - 1)
        py = plot_bottom - (plot_bottom - plot_top) * (value - low) / (high - low)
        points.append((px, py))
    pygame.draw.lines(screen, BLACK, False, points, 2)

    first = fonts["label"].render(chart["first"], True, MID_GRAY)
    last = fonts["label"].render(chart["last"], True, MID_GRAY)
    screen.blit(first, (left, plot_bottom + 6))
    screen.blit(last, (right - last.get_width(), plot_bottom + 6))