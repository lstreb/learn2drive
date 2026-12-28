"""Interface pieces: buttons, bars, the metrics panel, the chart and the hint box."""

import pygame

from config import BLACK, WHITE, LIGHT_GRAY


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