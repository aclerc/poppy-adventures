"""Draws the course, Poppy, the cats, and the star bar.

Nothing here reads the game state; it only paints what it is told.
"""

import math
from functools import cache

import pygame

from poppy_adventures import sprites
from poppy_adventures.course import Course, Platform
from poppy_adventures.tuning import TUNING, Point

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


def draw_poppy(
    surface: pygame.Surface, *, feet: Point, facing: int, opacity: float = 1.0, flashing: bool = False
) -> None:
    """Draw Poppy standing on `feet`, facing right (1) or left (-1).

    She fades out as `opacity` drops to 0, and is tinted red while `flashing`.
    """
    image = _poppy_image(facing=facing, flashing=flashing)
    if opacity < 1:
        image = image.copy()
        image.set_alpha(round(255 * opacity))
    surface.blit(image, image.get_rect(midbottom=feet))


@cache
def _poppy_image(*, facing: int, flashing: bool) -> pygame.Surface:
    image = sprites.paint_poppy()
    if facing < 0:
        image = pygame.transform.flip(image, True, False)  # noqa: FBT003
    if flashing:
        image.fill(TUNING.flash_colour, special_flags=pygame.BLEND_RGB_MULT)
        image.fill((80, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
    return image


def draw_cat(surface: pygame.Surface, *, feet: Point) -> None:
    """Draw a cat standing on `feet`, facing left."""
    image = _cat_image()
    surface.blit(image, image.get_rect(midbottom=feet))


@cache
def _cat_image() -> pygame.Surface:
    return sprites.paint_cat()


def star_bar_rect() -> pygame.Rect:
    """Return the box along the bottom of the screen the stars are drawn in."""
    rect = pygame.Rect(0, 0, TUNING.max_stars * TUNING.star_spacing + 16, TUNING.star_bar_height)
    rect.midbottom = (TUNING.screen_width // 2, TUNING.screen_height - 3)
    return rect


def star_centres() -> list[Point]:
    """Return where each star sits in the star bar, left to right."""
    bar = star_bar_rect()
    first_x = bar.centerx - (TUNING.max_stars - 1) * TUNING.star_spacing // 2
    return [(first_x + index * TUNING.star_spacing, bar.centery) for index in range(TUNING.max_stars)]


def draw_star_bar(surface: pygame.Surface, *, stars: int) -> None:
    """Draw the health bar along the bottom of the screen, with one star for each left."""
    bar = star_bar_rect()
    pygame.draw.rect(surface, TUNING.star_bar_colour, bar, border_radius=bar.height // 2)
    for centre in star_centres()[:stars]:
        _draw_star(surface, centre=centre, radius=TUNING.star_radius)


def _draw_star(surface: pygame.Surface, *, centre: Point, radius: int) -> None:
    points = []
    for index in range(10):
        reach = radius if index % 2 == 0 else radius * 0.45
        angle = -math.pi / 2 + index * math.pi / 5
        points.append((centre[0] + reach * math.cos(angle), centre[1] + reach * math.sin(angle)))
    pygame.draw.polygon(surface, TUNING.star_colour, points)
