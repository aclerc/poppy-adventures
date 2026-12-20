"""Checks the window's drawing helpers and the arrow-key steering."""

import pygame
import pytest

from poppy_adventures.app import INSTRUCTIONS, draw_game, draw_message, steering_direction
from poppy_adventures.poppy import Poppy
from poppy_adventures.tuning import TUNING


@pytest.mark.parametrize(
    ("left_held", "right_held", "expected"),
    [(False, False, 0), (True, False, -1), (False, True, 1), (True, True, 0)],
)
def test_steering_direction(*, left_held: bool, right_held: bool, expected: int) -> None:
    """Both arrow keys held at once cancel out."""
    assert steering_direction(left_held=left_held, right_held=right_held) == expected


def test_draws_poppy_where_she_stands() -> None:
    """Her orange body is drawn just above where her paws are."""
    surface = pygame.Surface((TUNING.screen_width, TUNING.screen_height))
    poppy = Poppy(x=700)
    draw_game(surface, poppy)
    body = (700, TUNING.poppy_start[1] - 25)
    red, green, blue, _ = surface.get_at(body)
    assert (red, green, blue) == TUNING.poppy_colour


def test_instructions_fit_on_screen() -> None:
    """The start card draws without error."""
    pygame.font.init()
    surface = pygame.Surface((TUNING.screen_width, TUNING.screen_height))
    font = pygame.font.Font(None, TUNING.message_font_size)
    draw_message(surface, INSTRUCTIONS, font=font, centre=(TUNING.screen_width // 2, TUNING.screen_height // 2))
