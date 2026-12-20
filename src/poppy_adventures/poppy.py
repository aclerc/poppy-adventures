"""How Poppy moves: walking, jumping, falling, and landing on grass.

Nothing here draws anything or reads a clock. `tick` advances Poppy by a time step supplied
by the caller, so she can be walked around a course in a test without a window.
"""

from dataclasses import dataclass

from poppy_adventures.course import STARTING_COURSE, Course, Platform
from poppy_adventures.tuning import TUNING, Point


@dataclass
class Poppy:
    """Poppy the dog. `x` is the middle of her body; `y` is the bottom of her paws."""

    course: Course = STARTING_COURSE
    x: float = TUNING.poppy_start[0]
    y: float = TUNING.poppy_start[1]
    vertical_speed: float = 0.0  # positive is downwards, as on the screen
    direction: int = 0  # -1 walking left, 1 walking right, 0 standing still
    facing: int = 1  # -1 facing left, 1 facing right
    on_ground: bool = True
    walked: float = 0.0  # how far she has walked along the grass, which sets where her legs are
    walking: bool = False

    @property
    def walk_phase(self) -> float | None:
        """How far through a stride her legs are, from 0 to 1, or None while she is not walking."""
        if not self.walking:
            return None
        return self.walked / TUNING.stride_length % 1

    @property
    def feet(self) -> Point:
        """Where her paws are, in whole pixels."""
        return (round(self.x), round(self.y))

    def steer(self, direction: int) -> None:
        """Walk left (-1), right (1), or stand still (0). She turns to face the way she walks."""
        self.direction = direction
        if direction != 0:
            self.facing = direction

    def jump(self) -> None:
        """Leap upwards, if she is standing on something."""
        if self.on_ground:
            self.vertical_speed = -TUNING.jump_speed
            self.on_ground = False

    def bounce(self) -> None:
        """Spring up off something she landed on, like a cat."""
        self.vertical_speed = -TUNING.bounce_speed
        self.on_ground = False

    def tick(self, dt: float) -> None:
        """Advance Poppy by `dt` seconds."""
        while dt > 0:
            step = min(dt, TUNING.longest_tick_seconds)
            self._step(step)
            dt -= step

    def _step(self, dt: float) -> None:
        half_width = TUNING.poppy_width / 2
        was_x = self.x
        self.x += self.direction * TUNING.walk_speed * dt
        self.x = min(max(self.x, half_width), TUNING.screen_width - half_width)
        self.walking = self.on_ground and self.x != was_x
        if self.walking:
            self.walked += abs(self.x - was_x)

        if self.on_ground and self._platform_under(self.y) is None:
            self.on_ground = False

        if not self.on_ground:
            was_y = self.y
            self.vertical_speed += TUNING.gravity * dt
            self.y += self.vertical_speed * dt
            if self.y - TUNING.poppy_height < 0:
                self.y = TUNING.poppy_height
                self.vertical_speed = max(self.vertical_speed, 0.0)
            if self.vertical_speed > 0:
                self._land(was_y)

    def _land(self, was_y: float) -> None:
        crossed = [p for p in self._platforms_beside() if was_y <= p.top <= self.y]
        if crossed:
            self.y = min(p.top for p in crossed)
            self.vertical_speed = 0.0
            self.on_ground = True

    def _platform_under(self, y: float) -> Platform | None:
        return next((p for p in self._platforms_beside() if p.top == y), None)

    def _platforms_beside(self) -> list[Platform]:
        half_foot = TUNING.poppy_foot_width / 2
        return [p for p in self.course.platforms if p.left < self.x + half_foot and self.x - half_foot < p.right]
