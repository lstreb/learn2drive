"""Drawing, erasing, saving and loading tracks."""

import math, pygame, json, os

from config import WIDTH, HEIGHT, GRASS, ROAD, ROAD_WIDTH, BORDER, BORDER_WIDTH, TRACKS_DIR

TRANSPARENT = (0, 0, 0, 0)

class Track:
    def __init__(self):
        self.road_layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.mask = pygame.mask.Mask((WIDTH, HEIGHT))
        self.last_pos = None
        self.path = []
        self.clear()

    def clear(self):
        """Remove all road."""
        self.road_layer.fill(TRANSPARENT)
        self.last_pos = None
        self.needs_rebuild = True
        self.path.clear()

    def paint(self, pos, erase=False):
        """Paint or erase road."""
        if erase:
            color = TRANSPARENT
        else: 
            color = ROAD
            self.path.append(pos)

        radius = ROAD_WIDTH // 2

        if self.last_pos is not None:
            pygame.draw.line(self.road_layer, color, self.last_pos, pos, ROAD_WIDTH)

        pygame.draw.circle(self.road_layer, color, pos, radius)

        self.last_pos = pos
        self.needs_rebuild = True

    def end_stroke(self):
        """Call when the mouse button is released."""
        self.last_pos = None

    def rebuild(self):
        """Rebuild the mask and the visible picture from road_layer."""
        self.mask = pygame.mask.from_surface(self.road_layer)

        border_stamp = self.mask.to_surface(setcolor=BORDER, unsetcolor=TRANSPARENT)

        self.surface.fill(GRASS)

        for i in range(12):
            angle = math.radians(i * 30)
            dx = round(BORDER_WIDTH * math.cos(angle))
            dy = round(BORDER_WIDTH * math.sin(angle))
            self.surface.blit(border_stamp, (dx, dy))

        self.surface.blit(self.road_layer, (0, 0))
        self.needs_rebuild = False

    def run_rebuild(self):
        """Rebuild the track if it changed since last rebuild"""
        if self.needs_rebuild:
            self.rebuild()

    def draw(self, screen):
        """Copy the track picture onto the window."""
        self.run_rebuild()
        screen.blit(self.surface, (0, 0))

    def is_empty(self):
        """True if there is no road at all."""
        self.run_rebuild()
        return self.mask.count() == 0

    def is_road(self, x, y):
        """True if the pixel (x, y) is road. Outside the window counts as not road."""
        self.run_rebuild()

        x, y = int(x), int(y)
        if x < 0 or y < 0 or x >= WIDTH or y >= HEIGHT:
            return False
        return self.mask.get_at((x, y)) == 1
    
    def save(self, name):
        self.run_rebuild()

        os.makedirs(TRACKS_DIR, exist_ok=True)

        png_path = os.path.join(TRACKS_DIR, f"{name}.png")
        pygame.image.save(self.surface, png_path)

        json_path = os.path.join(TRACKS_DIR, f"{name}.json")
        with open(json_path, "w") as f:
            json.dump(self.path, f)

    def load(self, name):
        """Loads a saved track"""
        png_path = os.path.join(TRACKS_DIR, f"{name}.png")
        if not os.path.exists(png_path):
            return False

        image = pygame.image.load(png_path).convert()

        road_mask = pygame.mask.from_threshold(image, ROAD, (6, 6, 6, 255))
        self.road_layer = road_mask.to_surface(
            setcolor=ROAD, unsetcolor=TRANSPARENT
        ).convert_alpha()

        json_path = os.path.join(TRACKS_DIR, f"{name}.json")
        if os.path.exists(json_path):
            with open(json_path) as f:
                self.path = [tuple(p) for p in json.load(f)]
        else:
            self.path = []

        self.last_pos = None
        self.rebuild()
        return True