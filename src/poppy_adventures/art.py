"""Draws the course and Poppy.

Nothing here reads the game state; it only paints what it is told.
"""

from functools import cache

import pygame

from poppy_adventures.course import Course, Platform
from poppy_adventures.tuning import TUNING, Point

OUTLINE_WIDTH = 2
STREAK_WIDTH = 3
STREAK_SPACING = 14
DRIP_SPACING = 22


def draw_course(surface: pygame.Surface, course: Course) -> None:
    """Fill the screen with sky, then draw the dirt and grass on top."""
    surface.fill(TUNING.sky_colour)
    for rectangle in course.dirt:
        _draw_dirt(surface, pygame.Rect(rectangle))
    for platform in course.platforms:
        _draw_platform(surface, platform)


def _draw_dirt(surface: pygame.Surface, rect: pygame.Rect) -> None:
    pygame.draw.rect(surface, TUNING.dirt_colour, rect)
    previous_clip = surface.get_clip()
    surface.set_clip(rect)
    first = (rect.left + rect.top) // STREAK_SPACING * STREAK_SPACING
    for diagonal in range(first, rect.right + rect.bottom, STREAK_SPACING):
        start = (diagonal - rect.bottom, rect.bottom)
        end = (diagonal - rect.top, rect.top)
        pygame.draw.line(surface, TUNING.dirt_streak_colour, start, end, STREAK_WIDTH)
    surface.set_clip(previous_clip)


def _draw_platform(surface: pygame.Surface, platform: Platform) -> None:
    body_height = platform.thickness * 2 // 3
    body = pygame.Rect(platform.left, platform.top, platform.width, body_height)
    pygame.draw.rect(surface, TUNING.grass_colour, body)
    previous_clip = surface.get_clip()
    surface.set_clip(pygame.Rect(body.left, body.top, body.width, platform.thickness * 2))
    for index, x in enumerate(range(platform.left + DRIP_SPACING // 2, platform.right, DRIP_SPACING)):
        drip = pygame.Rect(0, 0, DRIP_SPACING, platform.thickness - body_height + 6 + (index % 3) * 4)
        drip.midtop = (x, body.bottom - 6)
        pygame.draw.ellipse(surface, TUNING.grass_colour, drip)
    surface.set_clip(previous_clip)
    highlight = pygame.Rect(platform.left + 4, platform.top + 3, platform.width - 8, 3)
    pygame.draw.rect(surface, TUNING.grass_highlight_colour, highlight)


def draw_poppy(surface: pygame.Surface, *, feet: Point, facing: int) -> None:
    """Draw Poppy standing on `feet`, facing right (1) or left (-1)."""
    image = _poppy_image(facing=facing)
    surface.blit(image, image.get_rect(midbottom=feet))


@cache
def _poppy_image(*, facing: int) -> pygame.Surface:
    image = _paint_poppy_facing_right()
    return image if facing > 0 else pygame.transform.flip(image, True, False)  # noqa: FBT003


def _paint_poppy_facing_right() -> pygame.Surface:
    """Paint Poppy in a box `poppy_width` by `poppy_height`, her paws along the bottom."""
    image = pygame.Surface((TUNING.poppy_width, TUNING.poppy_height), pygame.SRCALPHA)
    body, ear, ink = TUNING.poppy_colour, TUNING.poppy_ear_colour, TUNING.ink_colour

    tail = [(14, 36), (8, 26), (6, 14), (9, 3), (14, 12), (15, 24), (20, 34)]
    pygame.draw.polygon(image, body, tail)
    pygame.draw.polygon(image, ink, tail, OUTLINE_WIDTH)

    for left in (12, 21, 37, 46):
        leg = pygame.Rect(left, 40, 7, 18)
        pygame.draw.rect(image, body, leg)
        pygame.draw.rect(image, ink, leg, OUTLINE_WIDTH)
        paw = pygame.Rect(left - 2, 55, 11, 8)
        pygame.draw.ellipse(image, ear, paw)
        pygame.draw.ellipse(image, ink, paw, OUTLINE_WIDTH - 1)

    trunk = pygame.Rect(9, 29, 44, 16)
    pygame.draw.rect(image, body, trunk, border_radius=6)
    pygame.draw.rect(image, ink, trunk, OUTLINE_WIDTH, border_radius=6)

    head = (49, 20)
    pygame.draw.circle(image, body, head, 12)
    pygame.draw.circle(image, ink, head, 12, OUTLINE_WIDTH)
    floppy_ear = pygame.Rect(35, 10, 10, 22)
    pygame.draw.ellipse(image, ear, floppy_ear)
    pygame.draw.ellipse(image, ink, floppy_ear, OUTLINE_WIDTH - 1)

    pygame.draw.circle(image, ink, (52, 16), 2)
    pygame.draw.circle(image, ear, (59, 22), 3)
    pygame.draw.arc(image, ink, pygame.Rect(50, 21, 9, 7), 3.6, 5.8, 1)
    return image
