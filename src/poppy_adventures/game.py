"""The game rules: Poppy, the cats, her stars, paw coins, and the ice power.

Nothing here draws anything or reads a clock. `tick` advances the game by a time step
supplied by the caller, so a whole game can be played out in a test without a window.
"""

import math
from dataclasses import dataclass, field

from poppy_adventures.poppy import Poppy
from poppy_adventures.things import (
    Box,
    Cat,
    CoinPop,
    IceBall,
    IcePower,
    PawCoin,
    box_on_feet,
    boxes_overlap,
)
from poppy_adventures.tuning import TUNING


@dataclass
class Game:
    """One game on a course.

    Each cat that touches Poppy takes a star and freezes her. Paw coins add to her count, and
    the tenth brings the ice power, which lets her throw ice balls at cats. Landing on a cat,
    or hitting one with enough ice balls, beats it and leaves a coin.
    """

    poppy: Poppy = field(default_factory=Poppy)
    stars: int = TUNING.max_stars
    seconds_fading: float = 0.0
    seconds_stunned: float = 0.0
    coins_collected: int = 0
    icy: bool = False
    ice_power: IcePower | None = None
    ice_power_given: bool = False
    seconds_to_next_ice_ball: float = 0.0
    ice_balls: list[IceBall] = field(default_factory=list)
    coin_pops: list[CoinPop] = field(default_factory=list)
    coins: list[PawCoin] = field(init=False)
    cat: Cat = field(init=False)

    def __post_init__(self) -> None:
        """Lay out the course's coins and send in the first cat."""
        self.coins = [PawCoin(x=x, y=y) for x, y in self.poppy.course.coins]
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

    @property
    def can_act(self) -> bool:
        """Whether Poppy is free to walk, jump and throw: not frozen, and not lost."""
        return not self.lost and not self.poppy_stunned

    def steer(self, direction: int) -> None:
        """Walk Poppy left (-1), right (1), or stand still (0). Ignored while stunned or once lost."""
        if self.can_act:
            self.poppy.steer(direction)
        else:
            self.poppy.direction = 0

    def jump(self) -> None:
        """Make Poppy jump. Ignored while stunned or once lost."""
        if self.can_act:
            self.poppy.jump()

    def throw_ice_ball(self) -> None:
        """Throw an ice ball the way Poppy faces, once she has the ice power."""
        if not self.icy or not self.can_act or self.seconds_to_next_ice_ball > 0:
            return
        facing = self.poppy.facing
        self.ice_balls.append(
            IceBall(
                x=self.poppy.x + facing * TUNING.poppy_width / 2,
                y=self.poppy.y - TUNING.ice_ball_height,
                direction=facing,
            )
        )
        self.seconds_to_next_ice_ball = TUNING.seconds_between_ice_balls

    def try_again(self) -> None:
        """Start the game over, once Poppy has faded away."""
        if self.poppy_vanished:
            vars(self).update(vars(Game(poppy=Poppy(course=self.poppy.course))))

    def tick(self, dt: float) -> None:
        """Advance the game by `dt` seconds."""
        while dt > 0:
            step = min(dt, TUNING.longest_tick_seconds)
            self._step(step)
            dt -= step

    def _step(self, dt: float) -> None:
        self.seconds_stunned = max(0.0, self.seconds_stunned - dt)
        self.seconds_to_next_ice_ball = max(0.0, self.seconds_to_next_ice_ball - dt)
        if self.poppy_stunned:
            self.poppy.direction = 0
        was_y = self.poppy.y
        self.poppy.tick(dt)

        self.cat.tick(dt)
        if self.cat.gone:
            self.cat = self._new_cat()
        for ice_ball in self.ice_balls:
            ice_ball.tick(dt)
        for pop in self.coin_pops:
            pop.seconds += dt
        self.coin_pops = [pop for pop in self.coin_pops if not pop.done]
        if self.ice_power is not None:
            self.ice_power.tick(dt)
        self._hit_cat_with_ice_balls()

        if self.lost:
            self.seconds_fading += dt
            return
        if self._landed_on_cat(was_y=was_y):
            self._stomp_cat()
        elif not self.cat.has_hit and not self.cat.beaten and boxes_overlap(self._poppy_box(), self.cat.hit_box()):
            self.cat.has_hit = True
            self.stars -= 1
            if not self.lost:
                self.seconds_stunned = TUNING.stunned_seconds
        self._pick_up_coins()
        self._pick_up_ice_power()

    def _hit_cat_with_ice_balls(self) -> None:
        flying = []
        for ice_ball in self.ice_balls:
            if ice_ball.gone:
                continue
            if not self.cat.beaten and boxes_overlap(ice_ball.hit_box(), self.cat.hit_box()):
                self.cat.chill()
                if self.cat.beaten:
                    self.coins.append(PawCoin(x=self.cat.x, y=self.cat.ground - TUNING.coin_float))
            else:
                flying.append(ice_ball)
        self.ice_balls = flying

    def _landed_on_cat(self, *, was_y: float) -> bool:
        if self.cat.beaten or self.poppy.y <= was_y:
            return False
        left, top, right, _ = self.cat.hit_box()
        half_width = TUNING.poppy_hit_size[0] / 2
        beside = left < self.poppy.x + half_width and self.poppy.x - half_width < right
        return beside and was_y <= top + TUNING.stomp_reach and self.poppy.y >= top

    def _stomp_cat(self) -> None:
        top = self.cat.hit_box()[1]
        self.cat.beat()
        self.poppy.y = min(self.poppy.y, top)
        self.poppy.bounce()
        self.coin_pops.append(CoinPop(x=self.cat.x, y=top - TUNING.coin_radius))
        self._gain_coin()

    def _pick_up_coins(self) -> None:
        touched = [coin for coin in self.coins if boxes_overlap(self._poppy_box(), coin.hit_box())]
        for coin in touched:
            self.coins.remove(coin)
            self._gain_coin()

    def _gain_coin(self) -> None:
        self.coins_collected += 1
        if self.coins_collected >= TUNING.coins_for_ice_power and not self.ice_power_given:
            self.ice_power_given = True
            margin = TUNING.ice_power_radius
            x = self.poppy.x + self.poppy.facing * TUNING.ice_power_distance
            if not margin <= x <= TUNING.screen_width - margin:  # no room in front: put it behind her
                x = self.poppy.x - self.poppy.facing * TUNING.ice_power_distance
            self.ice_power = IcePower(x=x, y=self.poppy.y - TUNING.ice_ball_height)

    def _pick_up_ice_power(self) -> None:
        if self.ice_power is not None and boxes_overlap(self._poppy_box(), self.ice_power.hit_box()):
            self.ice_power = None
            self.icy = True

    def _poppy_box(self) -> Box:
        return box_on_feet(feet=(self.poppy.x, self.poppy.y), size=TUNING.poppy_hit_size)

    def _new_cat(self) -> Cat:
        return Cat(ground=self.poppy.course.ground.top)
