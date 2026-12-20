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
    poppy_nose_colour: Colour = (80, 44, 30)
    poppy_start: Point = (60, 500)  # where her feet start: lower left, on the bottom grass
    poppy_width: int = 72  # tail to ear
    poppy_height: int = 66  # paws to tip of tail
    poppy_foot_width: int = 40  # how much of her must be over a platform to stand on it
    walk_speed: float = 260.0
    jump_speed: float = 760.0
    gravity: float = 1800.0  # with `jump_speed`, a jump rises about 160 pixels

    poppy_hit_size: Point = (44, 44)  # the part of her a cat has to touch: body and head, not tail
    fade_seconds: float = 2.0  # how long she takes to fade away after the last star goes
    stunned_seconds: float = 1.0  # how long she is frozen after a cat touches her
    flash_seconds: float = 0.1  # how long each red flash, and each gap between them, lasts
    flash_colour: Colour = (255, 90, 90)

    cat_colour: Colour = (232, 118, 34)
    cat_stripe_colour: Colour = (150, 70, 20)
    cat_eye_colour: Colour = (210, 40, 40)
    cat_ear_colour: Colour = (96, 52, 120)
    cat_pupil_colour: Colour = (34, 70, 50)
    cat_nose_colour: Colour = (70, 34, 44)
    cat_whisker_colour: Colour = (70, 40, 100)
    cat_width: int = 76  # whisker to tail
    cat_height: int = 72  # paws to ear tufts
    cat_hit_size: Point = (48, 40)
    cat_speed: float = 180.0  # fast enough that jumping on the spot clears a cat

    max_stars: int = 5
    star_colour: Colour = (250, 205, 60)
    star_radius: int = 12
    star_spacing: int = 36
    star_bar_height: int = 34
    star_bar_colour: Colour = (30, 26, 24)

    message_font_size: int = 32


TUNING = Tuning()
