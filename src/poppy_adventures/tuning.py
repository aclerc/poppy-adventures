"""Every number a playtest might want to change.

Adjust these freely while playing. Nothing here affects how the game works, only how it
looks and how hard it feels.
"""

from dataclasses import dataclass

Colour = tuple[int, int, int]
Point = tuple[int, int]


@dataclass(frozen=True)
class Tuning:
    """Tweakable game values."""

    screen_width: int = 960
    screen_height: int = 540
    frames_per_second: int = 60
    longest_tick_seconds: float = 0.05  # a slow frame is played as several shorter ones

    sky_colour: Colour = (0, 247, 255)
    grass_colour: Colour = (55, 168, 77)
    grass_highlight_colour: Colour = (70, 150, 82)
    dirt_colour: Colour = (140, 86, 40)
    dirt_streak_colour: Colour = (112, 66, 28)
    ink_colour: Colour = (30, 26, 24)
    text_colour: Colour = (30, 26, 24)

    poppy_colour: Colour = (238, 152, 44)
    poppy_ear_colour: Colour = (120, 70, 36)
    poppy_start: Point = (60, 500)  # where her feet start: lower left, on the bottom grass
    poppy_width: int = 64  # nose to tail
    poppy_height: int = 64  # paws to tip of tail
    poppy_foot_width: int = 40  # how much of her must be over a platform to stand on it
    walk_speed: float = 260.0
    jump_speed: float = 760.0
    gravity: float = 1800.0  # with `jump_speed`, a jump rises about 160 pixels

    message_font_size: int = 32


TUNING = Tuning()
