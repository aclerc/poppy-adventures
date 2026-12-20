"""Checks the art by looking at pixels, the way a player would."""

import pygame

from poppy_adventures import art
from poppy_adventures.course import STARTING_COURSE
from poppy_adventures.tuning import TUNING, Colour
from tests.pixels import colour_at

# A colour that appears nowhere in the game, so "still this colour" means "never painted".
SENTINEL: Colour = (255, 0, 255)


def blank_surface() -> pygame.Surface:
    """Return a screen-sized surface painted the sentinel colour."""
    surface = pygame.Surface((TUNING.screen_width, TUNING.screen_height))
    surface.fill(SENTINEL)
    return surface


def painted_columns(surface: pygame.Surface) -> list[int]:
    """Return the x of every column with something other than the sentinel in it."""
    return [
        x
        for x in range(surface.get_width())
        if any(colour_at(surface, (x, y)) != SENTINEL for y in range(surface.get_height()))
    ]


class TestCourse:
    @staticmethod
    def test_paints_grass_along_the_top_of_every_platform() -> None:
        surface = blank_surface()
        art.draw_course(surface, STARTING_COURSE)
        for platform in STARTING_COURSE.platforms:
            middle = ((platform.left + platform.right) // 2, platform.top + 8)
            assert colour_at(surface, middle) == TUNING.grass_colour

    @staticmethod
    def test_paints_the_whole_screen() -> None:
        surface = blank_surface()
        art.draw_course(surface, STARTING_COURSE)
        assert all(
            colour_at(surface, (x, y)) != SENTINEL
            for x in range(0, TUNING.screen_width, 8)
            for y in range(0, TUNING.screen_height, 8)
        )


class TestPoppy:
    @staticmethod
    def test_stands_on_her_feet_within_her_box() -> None:
        surface = blank_surface()
        art.draw_poppy(surface, feet=(480, 300), facing=1)
        columns = painted_columns(surface)
        assert min(columns) >= 480 - TUNING.poppy_width // 2
        assert max(columns) < 480 + TUNING.poppy_width // 2
        assert colour_at(surface, (480, 301)) == SENTINEL

    @staticmethod
    def test_faces_the_way_she_is_told() -> None:
        # Her head is the tallest orange near her nose end: look for it on each side.
        def head_side(facing: int) -> int:
            surface = blank_surface()
            art.draw_poppy(surface, feet=(480, 300), facing=facing)
            head_row = 300 - TUNING.poppy_height + 20
            xs = [x for x in range(400, 560) if colour_at(surface, (x, head_row)) == TUNING.poppy_colour]
            return 1 if sum(xs) / len(xs) > 480 else -1

        assert head_side(1) == 1
        assert head_side(-1) == -1
