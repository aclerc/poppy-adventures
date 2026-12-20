"""The game rules: Poppy, the cat walking along the bottom grass, and her stars.

Nothing here draws anything or reads a clock. `tick` advances the game by a time step
supplied by the caller, so a whole game can be played out in a test without a window.
"""

import math
from dataclasses import dataclass, field

from poppy_adventures.poppy import Poppy
from poppy_adventures.tuning import TUNING, Point

Box = tuple[float, float, float, float]  # left, top, right, bottom


def _box(*, feet: tuple[float, float], size: Point) -> Box:
    """Return the box of `size` standing on `feet`."""
    return (feet[0] - size[0] / 2, feet[1] - size[1], feet[0] + size[0] / 2, feet[1])


def boxes_overlap(first: Box, second: Box) -> bool:
    """Return whether two boxes overlap."""
    return first[0] < second[2] and second[0] < first[2] and first[1] < second[3] and second[1] < first[3]


@dataclass
class Cat:
    """A cat walking right to left along the bottom grass. `x` is the middle of its body."""

    ground: int
    x: float = TUNING.screen_width + TUNING.cat_width / 2
    has_hit: bool = False

    @property
    def feet(self) -> Point:
        """Where its paws are, in whole pixels."""
        return (round(self.x), self.ground)

    @property
    def gone(self) -> bool:
        """Whether it has walked off the left edge of the screen."""
        return self.x + TUNING.cat_width / 2 < 0

    def hit_box(self) -> Box:
        """Return the part of the cat Poppy must not touch."""
        return _box(feet=(self.x, self.ground), size=TUNING.cat_hit_size)


@dataclass
class Game:
    """One game on a course: dodge the cats. Each one that touches Poppy takes a star and freezes her."""

    poppy: Poppy = field(default_factory=Poppy)
    stars: int = TUNING.max_stars
    seconds_fading: float = 0.0
    seconds_stunned: float = 0.0
    cat: Cat = field(init=False)

    def __post_init__(self) -> None:
        """Send in the first cat."""
        self.cat = self._new_cat()

    @property
    def lost(self) -> bool:
        """Whether every star has gone."""
        return self.stars == 0

    @property
    def poppy_opacity(self) -> float:
        """How solid Poppy is drawn: 1 while playing, sliding to 0 as she fades away."""
        return max(0.0, 1 - self.seconds_fading / TUNING.fade_seconds)

    @property
    def poppy_stunned(self) -> bool:
        """Whether Poppy is frozen after a cat touched her."""
        return self.seconds_stunned > 0

    @property
    def poppy_flashing(self) -> bool:
        """Whether Poppy is drawn red this moment: on and off in turn while she is stunned."""
        if not self.poppy_stunned:
            return False
        flashes_so_far = (TUNING.stunned_seconds - self.seconds_stunned) / TUNING.flash_seconds
        return math.floor(flashes_so_far) % 2 == 0

    @property
    def poppy_vanished(self) -> bool:
        """Whether Poppy has lost and finished fading away."""
        return self.lost and self.poppy_opacity == 0

    def steer(self, direction: int) -> None:
        """Walk Poppy left (-1), right (1), or stand still (0). Ignored while stunned or once lost."""
        if self.lost or self.poppy_stunned:
            self.poppy.direction = 0
        else:
            self.poppy.steer(direction)

    def jump(self) -> None:
        """Make Poppy jump. Ignored while stunned or once lost."""
        if not self.lost and not self.poppy_stunned:
            self.poppy.jump()

    def try_again(self) -> None:
        """Start the game over, once Poppy has faded away."""
        if self.poppy_vanished:
            self.poppy = Poppy(course=self.poppy.course)
            self.stars = TUNING.max_stars
            self.seconds_fading = 0.0
            self.seconds_stunned = 0.0
            self.cat = self._new_cat()

    def tick(self, dt: float) -> None:
        """Advance the game by `dt` seconds."""
        while dt > 0:
            step = min(dt, TUNING.longest_tick_seconds)
            self._step(step)
            dt -= step

    def _step(self, dt: float) -> None:
        self.seconds_stunned = max(0.0, self.seconds_stunned - dt)
        if self.poppy_stunned:
            self.poppy.direction = 0
        self.poppy.tick(dt)
        self.cat.x -= TUNING.cat_speed * dt
        if self.cat.gone:
            self.cat = self._new_cat()

        if self.lost:
            self.seconds_fading += dt
        elif not self.cat.has_hit and boxes_overlap(self._poppy_box(), self.cat.hit_box()):
            self.cat.has_hit = True
            self.stars -= 1
            if not self.lost:
                self.seconds_stunned = TUNING.stunned_seconds

    def _poppy_box(self) -> Box:
        return _box(feet=(self.poppy.x, self.poppy.y), size=TUNING.poppy_hit_size)

    def _new_cat(self) -> Cat:
        return Cat(ground=self.poppy.course.ground.top)
