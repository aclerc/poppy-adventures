"""Paints Poppy and Spitclaw the cat, shaded so they look rounded.

Each character is painted `SCALE` times larger than it is shown, then shrunk smoothly, which
softens its edges. Coordinates below are in the final, shown size. Each body part is filled
with a gradient lit from the top left, given a soft highlight, and outlined in ink.
"""

import itertools
import math
from collections.abc import Callable, Sequence

import pygame

from poppy_adventures.tuning import TUNING, Colour

SCALE = 4
INK_WIDTH = 1.3
HIGHLIGHT_ALPHA = 80
LIGHT_AMOUNT = 0.4  # how far the lit side of a part is lifted towards white
SHADE_AMOUNT = 0.4  # how far the shaded side of a part is dropped towards black
LIGHT_LINE = 0.3  # where across a rounded part, from its left, the light falls
WHITE: Colour = (255, 255, 255)
BLACK: Colour = (0, 0, 0)

Spot = tuple[float, float]
Painter = Callable[[pygame.Surface, Colour, int], object]


def _at(spot: Spot) -> tuple[int, int]:
    return (round(spot[0] * SCALE), round(spot[1] * SCALE))


def _box(left: float, top: float, width: float, height: float) -> pygame.Rect:
    return pygame.Rect(_at((left, top)), _at((width, height)))


def _ink_width() -> int:
    return round(INK_WIDTH * SCALE)


def mix(first: Colour, second: Colour, amount: float) -> Colour:
    """Return the colour `amount` of the way from `first` to `second`."""
    return (
        round(first[0] + (second[0] - first[0]) * amount),
        round(first[1] + (second[1] - first[1]) * amount),
        round(first[2] + (second[2] - first[2]) * amount),
    )


def _shade(colour: Colour, darkness: float) -> Colour:
    """Return `colour` lit (darkness 0), as it is (0.5), or in shadow (1)."""
    if darkness < 0.5:  # noqa: PLR2004
        return mix(mix(colour, WHITE, LIGHT_AMOUNT), colour, darkness * 2)
    return mix(colour, mix(colour, BLACK, SHADE_AMOUNT), darkness * 2 - 1)


def _gradient(size: tuple[int, int], *, colour: Colour, across: bool) -> pygame.Surface:
    """Return a gradient lit from the top, or across from the left for a rounded leg or tail."""
    surface = pygame.Surface(size, pygame.SRCALPHA)
    length = size[0] if across else size[1]
    for step in range(length):
        position = step / max(length - 1, 1)
        if across:
            darkness = abs(position - LIGHT_LINE) / (1 - LIGHT_LINE)
            pygame.draw.line(surface, _shade(colour, darkness), (step, 0), (step, size[1]))
        else:
            pygame.draw.line(surface, _shade(colour, position), (0, step), (size[0], step))
    return surface


def _shaded(
    canvas: pygame.Surface, paint: Painter, *, colour: Colour, across: bool = False, outline: bool = True
) -> None:
    """Paint a body part: a gradient fill, a soft highlight on its top left, and an ink outline."""
    mask = pygame.Surface(canvas.get_size(), pygame.SRCALPHA)
    paint(mask, WHITE, 0)
    bounds = mask.get_bounding_rect()
    if not bounds.width or not bounds.height:
        return

    part = mask.copy()
    part.blit(
        _gradient(bounds.size, colour=colour, across=across), bounds.topleft, special_flags=pygame.BLEND_RGBA_MULT
    )

    glow = pygame.Surface(canvas.get_size(), pygame.SRCALPHA)
    spot = pygame.Rect(0, 0, round(bounds.width * 0.45), round(bounds.height * 0.35))
    spot.center = (round(bounds.left + bounds.width * 0.38), round(bounds.top + bounds.height * 0.28))
    pygame.draw.ellipse(glow, (*WHITE, HIGHLIGHT_ALPHA), spot)
    glow.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    part.blit(glow, (0, 0))

    canvas.blit(part, (0, 0))
    if outline:
        paint(canvas, TUNING.ink_colour, _ink_width())


def _polygon(points: Sequence[Spot]) -> Painter:
    return lambda surface, colour, width: pygame.draw.polygon(surface, colour, [_at(p) for p in points], width)


def _ellipse(rect: pygame.Rect) -> Painter:
    return lambda surface, colour, width: pygame.draw.ellipse(surface, colour, rect, width)


def _circle(centre: Spot, radius: float) -> Painter:
    return lambda surface, colour, width: pygame.draw.circle(surface, colour, _at(centre), radius * SCALE, width)


def _rounded_rect(rect: pygame.Rect, *, corner: float) -> Painter:
    return lambda surface, colour, width: pygame.draw.rect(
        surface, colour, rect, width, border_radius=round(corner * SCALE)
    )


def along(points: Sequence[Spot], *, step: float = 0.5) -> list[tuple[Spot, float]]:
    """Return spots every `step` along a path, each with how far along the whole path it is."""
    lengths = [math.dist(start, end) for start, end in itertools.pairwise(points)]
    total = sum(lengths)
    spots: list[tuple[Spot, float]] = []
    travelled = 0.0
    for (start, end), length in zip(itertools.pairwise(points), lengths, strict=True):
        for index in range(max(1, math.ceil(length / step))):
            fraction = index * step / length if length else 0
            spot = (start[0] + (end[0] - start[0]) * fraction, start[1] + (end[1] - start[1]) * fraction)
            spots.append((spot, (travelled + fraction * length) / total))
        travelled += length
    spots.append((points[-1], 1.0))
    return spots


def _tube(points: Sequence[Spot], *, radius: float, tip_radius: float | None = None, fatter: float = 0) -> Painter:
    """Return a painter for a rounded tube along a path, for tails and legs."""
    tip = radius if tip_radius is None else tip_radius

    def paint(surface: pygame.Surface, colour: Colour, _width: int) -> None:
        for spot, fraction in along(points):
            pygame.draw.circle(surface, colour, _at(spot), (radius + (tip - radius) * fraction + fatter) * SCALE)

    return paint


def _shaded_tube(
    canvas: pygame.Surface, points: Sequence[Spot], *, radius: float, colour: Colour, tip_radius: float | None = None
) -> None:
    _tube(points, radius=radius, tip_radius=tip_radius, fatter=INK_WIDTH)(canvas, TUNING.ink_colour, 0)
    _shaded(canvas, _tube(points, radius=radius, tip_radius=tip_radius), colour=colour, across=True, outline=False)


def _line(canvas: pygame.Surface, start: Spot, end: Spot, *, colour: Colour, width: float = 1.0) -> None:
    pygame.draw.line(canvas, colour, _at(start), _at(end), round(width * SCALE))


def _eye_shine(canvas: pygame.Surface, centre: Spot) -> None:
    pygame.draw.circle(canvas, WHITE, _at(centre), 0.8 * SCALE)


def _claws(canvas: pygame.Surface, *, foot: Spot, width: float, length: float) -> None:
    for offset in (-width / 3, 0, width / 3):
        _line(canvas, (foot[0] + offset, foot[1]), (foot[0] + offset, foot[1] + length), colour=TUNING.ink_colour)


def _canvas(width: int, height: int) -> pygame.Surface:
    return pygame.Surface((width * SCALE, height * SCALE), pygame.SRCALPHA)


def _shrink(canvas: pygame.Surface) -> pygame.Surface:
    return pygame.transform.smoothscale(canvas, (canvas.get_width() // SCALE, canvas.get_height() // SCALE))


def paint_poppy() -> pygame.Surface:
    """Paint Poppy facing right, `poppy_width` by `poppy_height`, her paws along the bottom."""
    canvas = _canvas(TUNING.poppy_width, TUNING.poppy_height)
    fur, ears = TUNING.poppy_colour, TUNING.poppy_ear_colour
    far_fur = mix(fur, BLACK, 0.15)

    _shaded_tube(canvas, [(17, 37), (11, 27), (10, 16), (14, 4)], radius=5.5, tip_radius=1.5, colour=fur)

    legs = (
        ((13, 42), (10, 59), far_fur),
        ((45, 42), (48, 59), far_fur),
        ((23, 42), (22, 59), fur),
        ((53, 42), (57, 59), fur),
    )
    for hip, foot, colour in legs:
        _shaded_tube(canvas, [hip, foot], radius=3.6, colour=colour)
    for _, foot, _colour in legs:
        _shaded(canvas, _ellipse(_box(foot[0] - 6.5, foot[1] - 3, 13, 9)), colour=ears)
        _claws(canvas, foot=(foot[0], foot[1] + 1.5), width=6, length=3)

    _shaded(canvas, _rounded_rect(_box(9, 29, 50, 19), corner=8), colour=fur)

    head = (53, 20)
    _shaded(canvas, _circle(head, 14), colour=fur)
    left_ear = [(44, 8), (38, 12), (35, 24), (36, 35), (40, 38), (44, 33), (45, 20)]
    _shaded(canvas, _polygon(left_ear), colour=ears)
    _shaded(canvas, _polygon([(2 * head[0] - x, y) for x, y in left_ear]), colour=ears)

    for eye in ((48.5, 16.5), (57.5, 16.5)):
        pygame.draw.circle(canvas, WHITE, _at(eye), 3.2 * SCALE)
        pygame.draw.circle(canvas, TUNING.ink_colour, _at(eye), 2.6 * SCALE)
        _eye_shine(canvas, (eye[0] - 0.8, eye[1] - 0.8))
    _shaded(canvas, _circle((53, 23.5), 3.2), colour=TUNING.poppy_nose_colour)
    _line(canvas, (53, 26.5), (53, 28), colour=TUNING.ink_colour)
    pygame.draw.arc(canvas, TUNING.ink_colour, _box(48, 24, 5, 5), math.pi * 1.0, math.pi * 1.9, _ink_width())
    pygame.draw.arc(canvas, TUNING.ink_colour, _box(53, 24, 5, 5), math.pi * 1.1, math.pi * 2.0, _ink_width())
    return _shrink(canvas)


def paint_cat() -> pygame.Surface:
    """Paint Spitclaw facing left, `cat_width` by `cat_height`, paws along the bottom."""
    canvas = _canvas(TUNING.cat_width, TUNING.cat_height)
    fur, ink = TUNING.cat_colour, TUNING.ink_colour
    far_fur = mix(fur, BLACK, 0.15)

    tail = [(57, 40), (59, 31), (60, 21), (61, 13), (64, 8), (68, 8), (70, 13)]
    _shaded_tube(canvas, tail, radius=4.2, colour=fur)
    for (x, y), fraction in along(tail, step=7)[1:-1]:
        if fraction < 0.9:  # noqa: PLR2004
            _line(canvas, (x - 4, y - 1), (x + 4, y + 1), colour=TUNING.cat_stripe_colour, width=1.4)

    legs = (
        ((18, 48), (17, 66), far_fur),
        ((53, 48), (61, 66), far_fur),
        ((27, 48), (27, 66), fur),
        ((61, 48), (52, 66), fur),
    )
    for hip, foot, colour in legs:
        _shaded_tube(canvas, [hip, foot], radius=3.0, colour=colour)
    for _, foot, colour in legs:
        _shaded(canvas, _ellipse(_box(foot[0] - 5, foot[1] - 2.5, 10, 7)), colour=colour)
        _claws(canvas, foot=(foot[0], foot[1] + 1), width=5, length=2.5)

    _shaded(canvas, _rounded_rect(_box(14, 34, 50, 17), corner=3), colour=fur)

    for outer, inner, tip in (
        ([(6, 30), (6, 7), (21, 21)], [(9, 24), (9, 13), (16, 20)], (6, 7)),
        ([(17, 21), (32, 7), (32, 30)], [(22, 20), (29, 13), (29, 24)], (32, 7)),
    ):
        _shaded(canvas, _polygon(outer), colour=fur)
        _shaded(canvas, _polygon(inner), colour=TUNING.cat_ear_colour, outline=False)
        for dx, dy in ((-3, -4), (0, -5), (3, -4)):
            _line(canvas, tip, (tip[0] + dx, tip[1] + dy), colour=TUNING.cat_whisker_colour)

    _shaded(canvas, _circle((19, 30), 13), colour=fur)
    for eye in ((14, 28), (24, 28)):
        _shaded(canvas, _ellipse(_box(eye[0] - 3.8, eye[1] - 3.2, 7.6, 6.4)), colour=TUNING.cat_eye_colour)
        pygame.draw.ellipse(canvas, TUNING.cat_pupil_colour, _box(eye[0] - 1, eye[1] - 2.5, 2, 5))
        _eye_shine(canvas, (eye[0] - 1.6, eye[1] - 1.2))
    _line(canvas, (9, 23), (17, 26), colour=ink, width=1.4)  # cross eyebrows
    _line(canvas, (29, 23), (21, 26), colour=ink, width=1.4)
    _shaded(canvas, _polygon([(16.5, 32), (21.5, 32), (19, 35)]), colour=TUNING.cat_nose_colour)
    _line(canvas, (19, 35), (19, 37), colour=ink)
    _line(canvas, (15.5, 39.5), (19, 37), colour=ink)
    _line(canvas, (22.5, 39.5), (19, 37), colour=ink)
    for side in (-1, 1):
        root = (19 + side * 6, 34)
        for end_y in (31, 35, 39):
            _line(canvas, root, (19 + side * 18, end_y), colour=TUNING.cat_whisker_colour, width=0.8)
    return _shrink(canvas)
