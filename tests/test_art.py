"""Checks the art by looking at pixels, the way a player would."""

from collections.abc import Callable

import pygame

from poppy_adventures import art
from poppy_adventures.course import STARTING_COURSE
from poppy_adventures.tuning import TUNING, Colour, Point
from tests.pixels import colour_at, looks_like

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
            assert looks_like(colour_at(surface, middle), TUNING.grass_colour)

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
        # Level with her eyes, her head and ears are far wider than her tail, so whichever
        # half of her has more painted there is the half her head is on.
        def head_side(facing: int) -> int:
            surface = blank_surface()
            art.draw_poppy(surface, feet=(480, 300), facing=facing)
            eye_row = 300 - TUNING.poppy_height + 17
            painted = [x for x in range(400, 560) if colour_at(surface, (x, eye_row)) != SENTINEL]
            in_front = sum(x > 480 for x in painted)
            return 1 if in_front > len(painted) / 2 else -1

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
        # Its red eyes are on its head, at the front: the left-hand side. Red here means far
        # more red than green, with green and blue about equal, and bright enough not to be ink.
        # The orange fur and tail stripes have far more green than blue, so they never count.
        def is_red(colour: Colour) -> bool:
            red, green, blue = colour
            return red > 120 and red > 1.6 * green and abs(green - blue) < 15

        surface = blank_surface()
        art.draw_cat(surface, feet=(480, 300))
        red = [x for x in range(400, 560) for y in range(220, 300) if is_red(colour_at(surface, (x, y)))]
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
        assert not looks_like(body, TUNING.poppy_colour)
        assert body != SENTINEL


class TestPoppyFlashing:
    @staticmethod
    def test_flashing_turns_her_red() -> None:
        surface = blank_surface()
        art.draw_poppy(surface, feet=(480, 300), facing=1, tint=art.Tint.HURT)
        red, green, blue = colour_at(surface, (480, 300 - 25))
        assert red > 2 * green
        assert red > 2 * blue

    @staticmethod
    def test_flashing_keeps_her_shape() -> None:
        def outline(*, flashing: bool) -> list[int]:
            surface = blank_surface()
            art.draw_poppy(surface, feet=(480, 300), facing=1, tint=art.Tint.HURT if flashing else art.Tint.NONE)
            return painted_columns(surface)

        assert outline(flashing=True) == outline(flashing=False)


def drawn(draw: Callable[[pygame.Surface], None]) -> pygame.Surface:
    """Return a blank surface with one thing drawn on it."""
    surface = blank_surface()
    draw(surface)
    return surface


def legs(surface: pygame.Surface, *, feet: Point) -> list[Colour]:
    """Return the pixels in the strip just above the paws, where the legs and paws are."""
    return [colour_at(surface, (x, y)) for x in range(feet[0] - 40, feet[0] + 40) for y in range(feet[1] - 16, feet[1])]


class TestWalking:
    @staticmethod
    def test_stride_frames_cover_a_whole_stride() -> None:
        assert art.stride_frame(None) is None
        assert art.stride_frame(0.0) == 0
        assert art.stride_frame(0.999) == TUNING.stride_frames - 1
        assert art.stride_frame(1.0) == 0

    @staticmethod
    def test_poppys_legs_move_through_a_stride() -> None:
        feet = (480, 300)

        def frame(phase: float) -> list[Colour]:
            return legs(drawn(lambda s: art.draw_poppy(s, feet=feet, facing=1, phase=phase)), feet=feet)

        frames = [frame(phase) for phase in (0.0, 0.25, 0.5, 0.75)]
        assert len({tuple(each) for each in frames}) == len(frames)

    @staticmethod
    def test_poppys_body_stays_put_while_her_legs_move() -> None:
        def body(phase: float) -> Colour:
            return colour_at(drawn(lambda s: art.draw_poppy(s, feet=(480, 300), facing=1, phase=phase)), (470, 270))

        assert body(0.0) == body(0.5)

    @staticmethod
    def test_poppy_stretches_out_in_a_leap() -> None:
        feet = (480, 300)
        standing = legs(drawn(lambda s: art.draw_poppy(s, feet=feet, facing=1)), feet=feet)
        leaping = legs(drawn(lambda s: art.draw_poppy(s, feet=feet, facing=1, airborne=True)), feet=feet)
        assert standing != leaping

    @staticmethod
    def test_cats_legs_move_through_a_stride() -> None:
        feet = (480, 300)

        def frame(phase: float) -> list[Colour]:
            return legs(drawn(lambda s: art.draw_cat(s, feet=feet, phase=phase)), feet=feet)

        assert frame(0.0) != frame(0.5)


class TestTints:
    @staticmethod
    def test_icy_poppy_is_blue() -> None:
        red, green, blue = colour_at(
            drawn(lambda s: art.draw_poppy(s, feet=(480, 300), facing=1, tint=art.Tint.ICY)), (470, 270)
        )
        assert blue > red + 60
        assert blue > green

    @staticmethod
    def test_a_chilled_cat_is_bluer() -> None:
        def body(*, chilled: bool) -> Colour:
            return colour_at(drawn(lambda s: art.draw_cat(s, feet=(480, 300), chilled=chilled)), (485, 262))

        assert body(chilled=True)[2] > body(chilled=False)[2] + 40

    @staticmethod
    def test_a_fading_cat_lets_the_background_through() -> None:
        assert painted_columns(drawn(lambda s: art.draw_cat(s, feet=(480, 300), opacity=0))) == []


class TestCoinsAndIce:
    @staticmethod
    def test_a_coin_is_purple_with_a_blue_paw() -> None:
        radius = TUNING.coin_radius
        coin = drawn(lambda s: art.draw_coin(s, centre=(480, 300)))
        assert looks_like(colour_at(coin, (480 - radius // 2, 300 - radius // 2 - 2)), TUNING.coin_colour)
        assert looks_like(colour_at(coin, (480, 302)), TUNING.coin_paw_colour)

    @staticmethod
    def test_a_coin_fits_its_size() -> None:
        columns = painted_columns(drawn(lambda s: art.draw_coin(s, centre=(480, 300))))
        assert 480 - TUNING.coin_radius - 2 <= min(columns)
        assert max(columns) <= 480 + TUNING.coin_radius + 5  # its edge shows on the right

    @staticmethod
    def test_the_ice_power_is_dark_blue_with_a_pale_middle() -> None:
        surface = drawn(lambda s: art.draw_ice_power(s, centre=(480, 300)))
        assert looks_like(colour_at(surface, (480, 300)), TUNING.ice_power_inner_colour)
        # Its top point is dark blue, lit paler, but still far more blue than red.
        red, _, blue = colour_at(surface, (480, 300 - TUNING.ice_power_radius // 2 - 2))
        assert blue > red + 60

    @staticmethod
    def test_an_ice_ball_is_pale_blue() -> None:
        surface = drawn(lambda s: art.draw_ice_ball(s, centre=(480, 300)))
        assert looks_like(colour_at(surface, (482, 302)), TUNING.ice_ball_colour)


class TestGrass:
    @staticmethod
    def test_tufts_stick_up_above_where_poppy_stands() -> None:
        surface = blank_surface()
        art.draw_course(surface, STARTING_COURSE)
        platform = STARTING_COURSE.platforms[2]
        above = [colour_at(surface, (x, platform.top - 2)) for x in range(platform.left + 4, platform.right - 4)]
        assert sum(looks_like(colour, TUNING.grass_colour) for colour in above) > len(above) / 5

    @staticmethod
    def test_the_top_is_lit_and_the_front_is_shaded() -> None:
        surface = blank_surface()
        art.draw_course(surface, STARTING_COURSE)
        platform = STARTING_COURSE.platforms[2]
        x = (platform.left + platform.right) // 2
        top = colour_at(surface, (x, platform.top + 2))
        front = colour_at(surface, (x, platform.top + 14))
        assert sum(top) > sum(front) + 60
