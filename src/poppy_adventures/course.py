"""The starting course: the grass platforms Poppy can stand on, and the dirt cliff behind them.

Positions are screen pixels, traced from the concept drawing of the course.
"""

from dataclasses import dataclass

Rectangle = tuple[int, int, int, int]  # left, top, width, height
Point = tuple[int, int]


@dataclass(frozen=True)
class Platform:
    """A strip of grass. Poppy lands on its top and can jump up through it from below."""

    left: int
    top: int
    width: int
    thickness: int = 26

    @property
    def right(self) -> int:
        """The x coordinate of its right-hand end."""
        return self.left + self.width


@dataclass(frozen=True)
class Course:
    """One course: its grass platforms, its paw coins, and the scenery drawn behind them."""

    platforms: tuple[Platform, ...]  # the first is the ground along the bottom
    dirt: tuple[Rectangle, ...]
    coins: tuple[Point, ...] = ()  # the middle of each paw coin

    @property
    def ground(self) -> Platform:
        """The grass along the bottom of the course, where the cats walk."""
        return self.platforms[0]


STARTING_COURSE = Course(
    platforms=(
        Platform(left=0, top=500, width=960, thickness=40),  # the ground along the bottom
        Platform(left=160, top=410, width=150),  # the low step in front of the cliff
        Platform(left=322, top=310, width=148),
        Platform(left=487, top=190, width=153),
        Platform(left=667, top=70, width=293),  # the top right
        Platform(left=15, top=80, width=295),  # the top of the cliff
    ),
    dirt=(
        (20, 90, 290, 320),  # the cliff, down to the low step
        (20, 410, 140, 90),  # and its foot, down to the ground
    ),
    coins=((425, 430), (578, 430), (703, 430), (840, 430)),  # floating over the bottom grass: hop to get them
)
