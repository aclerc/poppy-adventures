"""Draws the course, the characters, coins, ice, and the star bar and coin count.

Nothing here reads the game state; it only paints what it is told.
"""

import math
from enum import Enum, auto
from functools import cache

import pygame

from poppy_adventures import sprites
from poppy_adventures.course import Course
from poppy_adventures.tuning import TUNING, Point

STREAK_WIDTH = 3
STREAK_SPACING = 14
COUNTER_HEIGHT = 34
COUNTER_MARGIN = 3


class Tint(Enum):
    """A colour wash over Poppy."""

    NONE = auto()
    HURT = auto()  # red, flashing while she is stunned
    ICY = auto()  # painted blue, once she has the ice power


def stride_frame(phase: float | None) -> int | None:
    """Return which of the `stride_frames` pictures shows a stride `phase` of the way through."""
    if phase is None:
        return None
    return math.floor(phase * TUNING.stride_frames) % TUNING.stride_frames


def _frame_phase(frame: int | None) -> float | None:
    return None if frame is None else frame / TUNING.stride_frames


def draw_course(surface: pygame.Surface, course: Course) -> None:
    """Draw the sky, the dirt, and the grass."""
    surface.blit(_course_image(course), (0, 0))


@cache
def _course_image(course: Course) -> pygame.Surface:
    surface = pygame.Surface((TUNING.screen_width, TUNING.screen_height))
    surface.fill(TUNING.sky_colour)
    for rectangle in course.dirt:
        _draw_dirt(surface, pygame.Rect(rectangle))
    for platform in course.platforms:
        grass = sprites.paint_grass(width=platform.width, thickness=platform.thickness)
        surface.blit(grass, (platform.left, platform.top - TUNING.grass_tuft))
    return surface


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


def draw_poppy(  # noqa: PLR0913
    surface: pygame.Surface,
    *,
    feet: Point,
    facing: int,
    phase: float | None = None,
    airborne: bool = False,
    opacity: float = 1.0,
    tint: Tint = Tint.NONE,
) -> None:
    """Draw Poppy standing on `feet`, facing right (1) or left (-1).

    `phase` is how far through a stride she is, or None to stand; `airborne` draws a leap. She
    fades out as `opacity` drops to 0.
    """
    image = _poppy_image(facing=facing, frame=stride_frame(phase), airborne=airborne, tint=tint)
    _blit_fading(surface, image, rect=image.get_rect(midbottom=feet), opacity=opacity)


@cache
def _poppy_image(*, facing: int, frame: int | None, airborne: bool, tint: Tint) -> pygame.Surface:
    coat = sprites.ICY_COAT if tint is Tint.ICY else sprites.Coat()
    image = sprites.paint_poppy(phase=_frame_phase(frame), airborne=airborne, coat=coat)
    if facing < 0:
        image = pygame.transform.flip(image, True, False)  # noqa: FBT003
    if tint is Tint.HURT:
        image.fill(TUNING.flash_colour, special_flags=pygame.BLEND_RGB_MULT)
        image.fill((80, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
    return image


def draw_cat(
    surface: pygame.Surface, *, feet: Point, phase: float | None = None, opacity: float = 1.0, chilled: bool = False
) -> None:
    """Draw a cat standing on `feet`, facing left, `phase` of the way through a stride.

    It shows blue while `chilled`, and fades out as `opacity` drops to 0.
    """
    image = _cat_image(frame=stride_frame(phase), chilled=chilled)
    _blit_fading(surface, image, rect=image.get_rect(midbottom=feet), opacity=opacity)


@cache
def _cat_image(*, frame: int | None, chilled: bool) -> pygame.Surface:
    image = sprites.paint_cat(phase=_frame_phase(frame))
    if chilled:
        image.fill(TUNING.icy_colour, special_flags=pygame.BLEND_RGB_MULT)
        image.fill((0, 30, 80), special_flags=pygame.BLEND_RGB_ADD)
    return image


def draw_coin(surface: pygame.Surface, *, centre: Point, opacity: float = 1.0) -> None:
    """Draw a paw coin."""
    image = _coin_image()
    _blit_fading(surface, image, rect=image.get_rect(center=centre), opacity=opacity)


@cache
def _coin_image() -> pygame.Surface:
    return sprites.paint_coin()


def draw_ice_power(surface: pygame.Surface, *, centre: Point) -> None:
    """Draw the ice power."""
    image = _ice_power_image()
    surface.blit(image, image.get_rect(center=centre))


@cache
def _ice_power_image() -> pygame.Surface:
    return sprites.paint_ice_power()


def draw_ice_ball(surface: pygame.Surface, *, centre: Point) -> None:
    """Draw an ice ball."""
    image = _ice_ball_image()
    surface.blit(image, image.get_rect(center=centre))


@cache
def _ice_ball_image() -> pygame.Surface:
    return sprites.paint_ice_ball()


def _blit_fading(surface: pygame.Surface, image: pygame.Surface, *, rect: pygame.Rect, opacity: float) -> None:
    if opacity < 1:
        image = image.copy()
        image.set_alpha(round(255 * opacity))
    surface.blit(image, rect)


def coin_counter_rect(*, width: int) -> pygame.Rect:
    """Return the box in the bottom left corner the coin count is drawn in, for a number `width` wide."""
    rect = pygame.Rect(0, 0, 2 * TUNING.coin_radius + width + 30, COUNTER_HEIGHT)
    rect.bottomleft = (COUNTER_MARGIN + 6, TUNING.screen_height - COUNTER_MARGIN)
    return rect


def draw_coin_counter(surface: pygame.Surface, *, coins: int, font: pygame.font.Font) -> None:
    """Draw how many paw coins Poppy has, with a coin beside the number, in the bottom left corner."""
    number = font.render(str(coins), True, TUNING.star_colour)  # noqa: FBT003
    rect = coin_counter_rect(width=number.get_width())
    pygame.draw.rect(surface, TUNING.star_bar_colour, rect, border_radius=rect.height // 2)
    coin_centre = (rect.left + 6 + TUNING.coin_radius, rect.centery)
    draw_coin(surface, centre=coin_centre)
    surface.blit(number, number.get_rect(midleft=(coin_centre[0] + TUNING.coin_radius + 8, rect.centery + 1)))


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
