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
    grass_highlight_colour: Colour = (110, 200, 100)
    grass_tuft: int = 6  # how far the tufts of grass stick up above where Poppy stands
    grass_top_face: int = 5  # how deep the lit top of a strip of grass is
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
    bounce_speed: float = 560.0  # how hard she springs up off a cat she lands on
    stomp_reach: int = 14  # how far into a cat's back her paws can be and still count as landing on it

    stride_length: float = 48.0  # how far a dog or cat walks in one full step of all four legs
    stride_frames: int = 12  # pictures drawn for each stride
    leg_reach: float = 6.0  # how far a paw swings forward or back
    leg_lift: float = 3.5  # how high a paw lifts as it swings forward

    poppy_hit_size: Point = (44, 44)  # the part of her a cat has to touch: body and head, not tail
    fade_seconds: float = 2.0  # how long she takes to fade away after the last star goes
    stunned_seconds: float = 1.0  # how long she is frozen after a cat touches her
    flash_seconds: float = 0.1  # how long each red flash, and each gap between them, lasts
    flash_colour: Colour = (255, 90, 90)
    icy_colour: Colour = (120, 176, 245)  # Poppy's fur once she has the ice power
    icy_ear_colour: Colour = (36, 62, 150)
    icy_nose_colour: Colour = (24, 36, 90)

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
    cat_fade_seconds: float = 0.6  # how long a beaten cat takes to fade away
    ice_hits_to_beat_a_cat: int = 3
    cat_chilled_seconds: float = 0.25  # how long a cat shows blue after an ice ball hits it

    coin_radius: int = 15
    coin_colour: Colour = (186, 150, 222)
    coin_rim_colour: Colour = (130, 40, 160)
    coin_paw_colour: Colour = (88, 196, 214)
    coin_float: int = 24  # how far above the grass a beaten cat's coin floats: low enough to walk into
    coin_pop_seconds: float = 0.6  # how long a coin Poppy wins by landing on a cat shows as it rises
    coin_pop_rise: int = 50
    counter_font_size: int = 34

    coins_for_ice_power: int = 10
    ice_power_colour: Colour = (26, 52, 170)
    ice_power_inner_colour: Colour = (70, 196, 222)
    ice_power_radius: int = 18
    ice_power_distance: int = 90  # how far in front of Poppy it appears
    ice_power_bob: float = 4.0  # how far it floats up and down
    ice_ball_colour: Colour = (176, 228, 255)
    ice_ball_radius: int = 9
    ice_ball_speed: float = 480.0
    ice_ball_height: int = 30  # how far above her paws she throws it from
    seconds_between_ice_balls: float = 0.25

    max_stars: int = 5
    star_colour: Colour = (250, 205, 60)
    star_radius: int = 12
    star_spacing: int = 36
    star_bar_height: int = 34
    star_bar_colour: Colour = (30, 26, 24)

    message_font_size: int = 32


TUNING = Tuning()
