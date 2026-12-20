"""Reading colours back off a surface, for the tests that check what the game drew."""

import pygame

from poppy_adventures.tuning import Colour, Point


def colour_at(surface: pygame.Surface, point: Point) -> Colour:
    """Return the RGB colour of one pixel, dropping the alpha channel."""
    red, green, blue, _ = surface.get_at(point)
    return (red, green, blue)


# Characters are shaded, so their fur is lighter on top and darker underneath. A pixel this
# close to a colour, summed across red, green and blue, counts as that colour.
SHADING_TOLERANCE = 150


def contrast(first: Colour, second: Colour) -> int:
    """Return how far apart two colours are, summed across the three channels."""
    return sum(abs(one - other) for one, other in zip(first, second, strict=True))


def looks_like(colour: Colour, target: Colour) -> bool:
    """Return whether a shaded pixel is recognisably `target`."""
    return contrast(colour, target) <= SHADING_TOLERANCE
