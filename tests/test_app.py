"""Checks the window's drawing helpers and the arrow-key steering."""

import pygame
import pytest

from poppy_adventures.app import INSTRUCTIONS, LOST_MESSAGE, draw_game, draw_message, steering_direction
from poppy_adventures.game import Game
from poppy_adventures.poppy import Poppy
from poppy_adventures.tuning import TUNING, Colour
from tests.pixels import colour_at

MIDDLE = (TUNING.screen_width // 2, TUNING.screen_height // 2)


def screen() -> pygame.Surface:
    """Return a screen-sized surface, with fonts ready to draw on it."""
    pygame.font.init()
    return pygame.Surface((TUNING.screen_width, TUNING.screen_height))


def font() -> pygame.font.Font:
    """Return the font the game writes its messages in."""
    return pygame.font.Font(None, TUNING.message_font_size)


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
    draw_game(surface, Game(poppy=Poppy(x=700)), font=font())
    body = (700, TUNING.poppy_start[1] - 25)
    red, green, blue, _ = surface.get_at(body)
    assert (red, green, blue) == TUNING.poppy_colour


def test_instructions_fit_on_screen() -> None:
    """The start card draws without error."""
    draw_message(screen(), INSTRUCTIONS, font=font(), centre=MIDDLE)


def test_no_message_while_playing() -> None:
    """Nothing is written over the course while Poppy still has stars."""
    surface = screen()
    draw_game(surface, Game(), font=font())
    assert TUNING.text_colour not in colours_in_middle(surface)


def test_try_again_message_once_poppy_has_faded() -> None:
    """The message appears once Poppy has lost every star and faded away."""
    game = Game(stars=0)
    game.tick(TUNING.fade_seconds + 0.1)
    surface = screen()
    draw_game(surface, game, font=font())
    assert TUNING.text_colour in colours_in_middle(surface)
    assert LOST_MESSAGE == ("Bad luck! Press P to try again.",)
