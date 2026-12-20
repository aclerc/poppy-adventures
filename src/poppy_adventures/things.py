"""The things in a game besides Poppy: cats, paw coins, the ice power, and ice balls.

Nothing here draws anything or reads a clock.
"""

import math
from dataclasses import dataclass

from poppy_adventures.tuning import TUNING, Point

Box = tuple[float, float, float, float]  # left, top, right, bottom


def box_on_feet(*, feet: tuple[float, float], size: Point) -> Box:
    """Return the box of `size` standing on `feet`."""
    return (feet[0] - size[0] / 2, feet[1] - size[1], feet[0] + size[0] / 2, feet[1])


def box_around(*, centre: tuple[float, float], radius: float) -> Box:
    """Return the box just holding a circle."""
    return (centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius)


def boxes_overlap(first: Box, second: Box) -> bool:
    """Return whether two boxes overlap."""
    return first[0] < second[2] and second[0] < first[2] and first[1] < second[3] and second[1] < first[3]


@dataclass
class Cat:
    """A cat walking right to left along the bottom grass. `x` is the middle of its body."""

    ground: int
    x: float = TUNING.screen_width + TUNING.cat_width / 2
    has_hit: bool = False
    ice_hits: int = 0
    seconds_chilled: float = 0.0
    seconds_fading: float | None = None  # counts up once the cat is beaten

    @property
    def feet(self) -> Point:
        """Where its paws are, in whole pixels."""
        return (round(self.x), self.ground)

    @property
    def walk_phase(self) -> float | None:
        """How far through a stride its legs are, from 0 to 1, or None once it has stopped."""
        if self.beaten:
            return None
        walked = TUNING.screen_width + TUNING.cat_width / 2 - self.x
        return walked / TUNING.stride_length % 1

    @property
    def beaten(self) -> bool:
        """Whether it has been beaten, and is fading away."""
        return self.seconds_fading is not None

    @property
    def opacity(self) -> float:
        """How solid it is drawn: 1, sliding to 0 as it fades away once beaten."""
        if self.seconds_fading is None:
            return 1.0
        return max(0.0, 1 - self.seconds_fading / TUNING.cat_fade_seconds)

    @property
    def chilled(self) -> bool:
        """Whether it shows blue, just after an ice ball hit it."""
        return self.seconds_chilled > 0

    @property
    def gone(self) -> bool:
        """Whether it has walked off the left edge of the screen, or faded away."""
        return self.x + TUNING.cat_width / 2 < 0 or self.opacity == 0

    def hit_box(self) -> Box:
        """Return the part of the cat Poppy must not touch."""
        return box_on_feet(feet=(self.x, self.ground), size=TUNING.cat_hit_size)

    def beat(self) -> None:
        """Stop it and start it fading away."""
        if not self.beaten:
            self.seconds_fading = 0.0

    def chill(self) -> None:
        """Take a hit from an ice ball, and be beaten by the last one it can take."""
        self.ice_hits += 1
        self.seconds_chilled = TUNING.cat_chilled_seconds
        if self.ice_hits >= TUNING.ice_hits_to_beat_a_cat:
            self.beat()

    def tick(self, dt: float) -> None:
        """Walk on, or carry on fading once beaten."""
        self.seconds_chilled = max(0.0, self.seconds_chilled - dt)
        if self.seconds_fading is None:
            self.x -= TUNING.cat_speed * dt
        else:
            self.seconds_fading += dt


@dataclass
class PawCoin:
    """A paw coin, floating where Poppy can touch it."""

    x: float
    y: float

    @property
    def centre(self) -> Point:
        """Its middle, in whole pixels."""
        return (round(self.x), round(self.y))

    def hit_box(self) -> Box:
        """Return the box Poppy has to touch to pick it up."""
        return box_around(centre=(self.x, self.y), radius=TUNING.coin_radius)


@dataclass
class CoinPop:
    """A coin Poppy won by landing on a cat, rising and fading as it goes into her count."""

    x: float
    y: float
    seconds: float = 0.0

    @property
    def done(self) -> bool:
        """Whether it has finished rising."""
        return self.seconds >= TUNING.coin_pop_seconds

    @property
    def centre(self) -> Point:
        """Where it has risen to."""
        risen = TUNING.coin_pop_rise * min(1.0, self.seconds / TUNING.coin_pop_seconds)
        return (round(self.x), round(self.y - risen))

    @property
    def opacity(self) -> float:
        """How solid it is drawn, fading as it rises."""
        return max(0.0, 1 - self.seconds / TUNING.coin_pop_seconds)


@dataclass
class IcePower:
    """The ice power, bobbing gently where Poppy can touch it to turn icy."""

    x: float
    y: float
    seconds: float = 0.0

    @property
    def centre(self) -> Point:
        """Where it has bobbed to, in whole pixels."""
        bob = TUNING.ice_power_bob * math.sin(self.seconds * math.tau)
        return (round(self.x), round(self.y + bob))

    def tick(self, dt: float) -> None:
        """Bob on."""
        self.seconds += dt

    def hit_box(self) -> Box:
        """Return the box Poppy has to touch to pick it up."""
        return box_around(centre=(self.x, self.y), radius=TUNING.ice_power_radius)


@dataclass
class IceBall:
    """An ice ball Poppy has thrown, flying left (-1) or right (1)."""

    x: float
    y: float
    direction: int

    @property
    def centre(self) -> Point:
        """Its middle, in whole pixels."""
        return (round(self.x), round(self.y))

    @property
    def gone(self) -> bool:
        """Whether it has flown off the side of the screen."""
        return not -TUNING.ice_ball_radius < self.x < TUNING.screen_width + TUNING.ice_ball_radius

    def hit_box(self) -> Box:
        """Return the box a cat has to touch to be hit by it."""
        return box_around(centre=(self.x, self.y), radius=TUNING.ice_ball_radius)

    def tick(self, dt: float) -> None:
        """Fly on."""
        self.x += self.direction * TUNING.ice_ball_speed * dt
