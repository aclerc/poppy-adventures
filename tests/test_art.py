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


class TestCat:
    @staticmethod
    def test_stands_on_its_feet_within_its_box() -> None:
        surface = blank_surface()
        art.draw_cat(surface, feet=(480, 300))
        columns = painted_columns(surface)
        assert min(columns) >= 480 - TUNING.cat_width // 2
        assert max(columns) < 480 + TUNING.cat_width // 2
        assert colour_at(surface, (480, 301)) == SENTINEL

    @staticmethod
    def test_faces_left_the_way_it_walks() -> None:
        # Its red eyes are on its head, at the front: the left-hand side.
        surface = blank_surface()
        art.draw_cat(surface, feet=(480, 300))
        red = [
            x for x in range(400, 560) for y in range(230, 300) if colour_at(surface, (x, y)) == TUNING.cat_eye_colour
        ]
        assert red
        assert max(red) < 480


class TestStarBar:
    @staticmethod
    def test_sits_along_the_bottom_of_the_screen() -> None:
        bar = art.star_bar_rect()
        assert bar.bottom <= TUNING.screen_height
        assert bar.top > STARTING_COURSE.ground.top

    @staticmethod
    def test_draws_one_star_for_each_left() -> None:
        for stars in range(TUNING.max_stars + 1):
            surface = blank_surface()
            art.draw_star_bar(surface, stars=stars)
            lit = [colour_at(surface, centre) == TUNING.star_colour for centre in art.star_centres()]
            assert lit == [True] * stars + [False] * (TUNING.max_stars - stars)


class TestPoppyFading:
    @staticmethod
    def test_a_faded_poppy_is_not_drawn() -> None:
        surface = blank_surface()
        art.draw_poppy(surface, feet=(480, 300), facing=1, opacity=0)
        assert painted_columns(surface) == []

    @staticmethod
    def test_a_half_faded_poppy_lets_the_background_through() -> None:
        surface = blank_surface()
        art.draw_poppy(surface, feet=(480, 300), facing=1, opacity=0.5)
        body = colour_at(surface, (480, 300 - 25))
        assert body not in {TUNING.poppy_colour, SENTINEL}
