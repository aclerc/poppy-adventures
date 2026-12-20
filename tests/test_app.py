"""Checks the window's drawing helpers and the arrow-key steering."""

import pygame
import pytest

from poppy_adventures import art
from poppy_adventures.app import INSTRUCTIONS, LOST_MESSAGE, draw_game, draw_message, poppy_tint, steering_direction
from poppy_adventures.game import Game
from poppy_adventures.poppy import Poppy
from poppy_adventures.things import Cat, CoinPop, IceBall, IcePower
from poppy_adventures.tuning import TUNING, Colour
from tests.pixels import colour_at, looks_like

MIDDLE = (TUNING.screen_width // 2, TUNING.screen_height // 2)


def screen() -> pygame.Surface:
    """Return a screen-sized surface, with fonts ready to draw on it."""
    pygame.font.init()
    return pygame.Surface((TUNING.screen_width, TUNING.screen_height))


def font() -> pygame.font.Font:
    """Return the font the game writes its messages in."""
    return pygame.font.Font(None, TUNING.message_font_size)


def draw(surface: pygame.Surface, game: Game) -> None:
    """Draw a whole frame of the game, with the fonts the game uses."""
    draw_game(surface, game, font=font(), counter_font=pygame.font.Font(None, TUNING.counter_font_size))


def colours_in_middle(surface: pygame.Surface) -> set[Colour]:
    """Return every colour across the middle of the screen, where messages are written."""
    return {colour_at(surface, (x, y)) for x in range(200, 760, 2) for y in range(250, 290, 2)}


@pytest.mark.parametrize(
    ("left_held", "right_held", "expected"),
    [(False, False, 0), (True, False, -1), (False, True, 1), (True, True, 0)],
)
def test_steering_direction(*, left_held: bool, right_held: bool, expected: int) -> None:
    """Both arrow keys held at once cancel out."""
    assert steering_direction(left_held=left_held, right_held=right_held) == expected


def test_draws_poppy_where_she_stands() -> None:
    """Her orange body is drawn just above where her paws are."""
    surface = screen()
    draw(surface, Game(poppy=Poppy(x=700)))
    body = (700, TUNING.poppy_start[1] - 25)
    assert looks_like(colour_at(surface, body), TUNING.poppy_colour)


def test_instructions_fit_on_screen() -> None:
    """The start card draws without error."""
    draw_message(screen(), INSTRUCTIONS, font=font(), centre=MIDDLE)


def test_no_message_while_playing() -> None:
    """Nothing is written over the course while Poppy still has stars."""
    surface = screen()
    draw(surface, Game())
    assert TUNING.text_colour not in colours_in_middle(surface)


def test_try_again_message_once_poppy_has_faded() -> None:
    """The message appears once Poppy has lost every star and faded away."""
    game = Game(stars=0)
    game.tick(TUNING.fade_seconds + 0.1)
    surface = screen()
    draw(surface, game)
    assert TUNING.text_colour in colours_in_middle(surface)
    assert LOST_MESSAGE == ("Bad luck! Press P to try again.",)


def test_draws_everything_at_once() -> None:
    """A busy frame, with every kind of thing in it, draws without error."""
    game = Game(poppy=Poppy(x=300, walking=True, walked=10), icy=True, coins_collected=12)
    game.cat = Cat(ground=500, x=600, ice_hits=1, seconds_chilled=0.1)
    game.ice_power = IcePower(x=200, y=300)
    game.ice_balls = [IceBall(x=400, y=470, direction=1)]
    game.coin_pops = [CoinPop(x=500, y=420, seconds=0.2)]
    draw(screen(), game)


def test_draws_the_coin_count_in_the_bottom_left_corner() -> None:
    """The number is written in the star colour, in the corner, on top of the grass."""
    surface = screen()
    draw(surface, Game(coins_collected=7))
    corner = art.coin_counter_rect(width=20)
    corner_colours = {
        colour_at(surface, (x, y)) for x in range(corner.left, corner.right) for y in range(corner.top, corner.bottom)
    }
    assert TUNING.star_colour in corner_colours
    assert corner.left < TUNING.screen_width / 4
    assert corner.bottom <= TUNING.screen_height


class TestPoppyTint:
    @staticmethod
    def test_plain_while_playing() -> None:
        assert poppy_tint(Game()) is art.Tint.NONE

    @staticmethod
    def test_blue_once_icy() -> None:
        assert poppy_tint(Game(icy=True)) is art.Tint.ICY

    @staticmethod
    def test_red_flashes_show_even_when_icy() -> None:
        game = Game(icy=True, seconds_stunned=TUNING.stunned_seconds)
        assert game.poppy_flashing
        assert poppy_tint(game) is art.Tint.HURT
