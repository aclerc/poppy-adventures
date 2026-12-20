"""Draws the course, Poppy, the cats, and the star bar.

Nothing here reads the game state; it only paints what it is told.
"""

import math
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


def draw_poppy(surface: pygame.Surface, *, feet: Point, facing: int, opacity: float = 1.0) -> None:
    """Draw Poppy standing on `feet`, facing right (1) or left (-1), fading out as `opacity` drops to 0."""
    image = _poppy_image(facing=facing)
    if opacity < 1:
        image = image.copy()
        image.set_alpha(round(255 * opacity))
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


def draw_cat(surface: pygame.Surface, *, feet: Point) -> None:
    """Draw a cat standing on `feet`, facing left."""
    image = _cat_image()
    surface.blit(image, image.get_rect(midbottom=feet))


@cache
def _cat_image() -> pygame.Surface:
    """Paint Spitclaw in a box `cat_width` by `cat_height`, paws along the bottom, facing left."""
    image = pygame.Surface((TUNING.cat_width, TUNING.cat_height), pygame.SRCALPHA)
    fur, stripe, ink = TUNING.cat_colour, TUNING.cat_stripe_colour, TUNING.ink_colour

    tail = [(56, 36), (61, 24), (62, 14), (65, 8), (69, 8)]
    pygame.draw.lines(image, ink, False, tail[:-1], 9)  # noqa: FBT003
    pygame.draw.circle(image, ink, tail[-2], 5)
    pygame.draw.lines(image, fur, False, tail[:-1], 5)  # noqa: FBT003
    pygame.draw.circle(image, fur, tail[-2], 3)
    for start, end in (((57, 26), (64, 27)), ((58, 18), (65, 18)), ((62, 11), (66, 14))):
        pygame.draw.line(image, stripe, start, end, 2)

    for left in (16, 25, 46, 54):
        leg = pygame.Rect(left, 44, 5, 18)
        pygame.draw.rect(image, fur, leg)
        pygame.draw.rect(image, ink, leg, OUTLINE_WIDTH - 1)
        paw = pygame.Rect(left - 3, 59, 10, 7)
        pygame.draw.ellipse(image, fur, paw)
        pygame.draw.ellipse(image, ink, paw, OUTLINE_WIDTH - 1)

    trunk = pygame.Rect(14, 32, 46, 16)
    pygame.draw.rect(image, fur, trunk, border_radius=3)
    pygame.draw.rect(image, ink, trunk, OUTLINE_WIDTH, border_radius=3)

    for outer, inner, tuft in (
        (((6, 18), (8, 4), (16, 14)), ((8, 15), (9, 8), (13, 13)), (8, 4)),
        (((18, 14), (26, 4), (28, 18)), ((20, 13), (25, 8), (26, 15)), (26, 4)),
    ):
        pygame.draw.polygon(image, fur, outer)
        pygame.draw.polygon(image, ink, outer, OUTLINE_WIDTH - 1)
        pygame.draw.polygon(image, TUNING.cat_ear_colour, inner)
        for dx in (-3, 0, 3):
            pygame.draw.line(image, ink, tuft, (tuft[0] + dx, tuft[1] - 4), 1)

    head = (17, 25)
    pygame.draw.circle(image, fur, head, 12)
    pygame.draw.circle(image, ink, head, 12, OUTLINE_WIDTH)
    for eye in ((12, 23), (22, 23)):
        pygame.draw.circle(image, TUNING.cat_eye_colour, eye, 3)
        pygame.draw.circle(image, ink, eye, 1)
    pygame.draw.line(image, ink, (8, 18), (14, 20), 2)  # cross eyebrows
    pygame.draw.line(image, ink, (26, 18), (20, 20), 2)
    pygame.draw.polygon(image, ink, ((15, 27), (19, 27), (17, 29)))
    pygame.draw.arc(image, ink, pygame.Rect(13, 30, 8, 6), 0.4, 2.7, 1)  # frown
    for y in (27, 31):
        pygame.draw.line(image, ink, (10, 29), (0, y), 1)
        pygame.draw.line(image, ink, (24, 29), (34, y), 1)
    return image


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
