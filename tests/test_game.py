"""Plays the game out without a window: cats walking by, stars lost, fading, and trying again.

`Game.tick` takes its time step from the caller, so these tests can run a cat across the
whole screen, or play until Poppy has lost every star, in a fraction of a second.
"""

import itertools

from poppy_adventures.course import STARTING_COURSE
from poppy_adventures.game import Game
from poppy_adventures.poppy import Poppy
from poppy_adventures.things import Cat, IceBall, IcePower, PawCoin, boxes_overlap
from poppy_adventures.tuning import TUNING

FRAME = 1 / TUNING.frames_per_second
GROUND = STARTING_COURSE.ground.top

# Time for a cat to walk from appearing at the right to disappearing off the left.
CROSSING_SECONDS = (TUNING.screen_width + TUNING.cat_width) / TUNING.cat_speed

# Somewhere up the staircase, out of every cat's way.
OUT_OF_REACH = STARTING_COURSE.platforms[4]


def play(game: Game, *, seconds: float) -> None:
    """Play frames one at a time, the way the game loop does, with no keys held."""
    for _ in range(round(seconds / FRAME)):
        game.steer(0)
        game.tick(FRAME)


def safe_game() -> Game:
    """Return a game with Poppy parked on the top-right platform, where no cat can reach her."""
    return Game(poppy=Poppy(x=OUT_OF_REACH.left + 100, y=OUT_OF_REACH.top))


def lose_every_star(game: Game) -> None:
    """Stand Poppy on the bottom grass in the cats' path until every star has gone."""
    for _ in range(TUNING.max_stars):
        game.poppy.x = TUNING.screen_width / 2
        game.cat = Cat(ground=GROUND, x=TUNING.screen_width / 2 + 100)
        play(game, seconds=1)


class TestBoxes:
    @staticmethod
    def test_overlapping_boxes_overlap() -> None:
        assert boxes_overlap((0, 0, 10, 10), (5, 5, 15, 15))

    @staticmethod
    def test_boxes_side_by_side_do_not_overlap() -> None:
        assert not boxes_overlap((0, 0, 10, 10), (10, 0, 20, 10))

    @staticmethod
    def test_a_box_above_another_does_not_overlap_it() -> None:
        assert not boxes_overlap((0, 0, 10, 10), (0, 20, 10, 30))


class TestTheCat:
    @staticmethod
    def test_appears_at_the_right_edge_on_the_bottom_grass() -> None:
        game = safe_game()
        assert game.cat.feet == (TUNING.screen_width + TUNING.cat_width // 2, GROUND)

    @staticmethod
    def test_walks_right_to_left() -> None:
        game = safe_game()
        play(game, seconds=1)
        assert game.cat.x < TUNING.screen_width
        assert game.cat.feet[1] == GROUND

    @staticmethod
    def test_a_new_cat_appears_at_the_right_as_soon_as_one_leaves_the_left() -> None:
        # One cat at a time: the game holds a single `cat`, which is replaced the moment it
        # has walked fully off the left edge.
        game = safe_game()
        first = game.cat
        play(game, seconds=CROSSING_SECONDS + 0.05)
        assert game.cat is not first
        assert game.cat.x > TUNING.screen_width

    @staticmethod
    def test_a_cat_is_not_gone_while_any_of_it_is_on_screen() -> None:
        assert not Cat(ground=GROUND, x=-TUNING.cat_width / 2 + 1).gone
        assert Cat(ground=GROUND, x=-TUNING.cat_width / 2 - 1).gone


class TestStars:
    @staticmethod
    def test_starts_with_five_stars() -> None:
        assert Game().stars == 5

    @staticmethod
    def test_a_cat_that_never_reaches_poppy_costs_nothing() -> None:
        game = safe_game()
        play(game, seconds=CROSSING_SECONDS * 2)
        assert game.stars == TUNING.max_stars

    @staticmethod
    def test_a_cat_walking_into_poppy_takes_one_star() -> None:
        # A cat walks right through her, overlapping her for many frames, but it is the
        # touch that counts, not how long it lasts.
        game = Game(poppy=Poppy(x=TUNING.screen_width / 2))
        play(game, seconds=CROSSING_SECONDS)
        assert game.stars == TUNING.max_stars - 1

    @staticmethod
    def test_each_new_cat_can_take_another_star() -> None:
        game = Game(poppy=Poppy(x=TUNING.screen_width / 2))
        play(game, seconds=CROSSING_SECONDS * 2 + 0.1)
        assert game.stars == TUNING.max_stars - 2

    @staticmethod
    def test_jumping_over_a_cat_costs_nothing() -> None:
        # Jump on the spot, with the cat placed so it is right underneath her at the top of
        # her jump. This is the move a child will try first, so it must work comfortably.
        middle = TUNING.screen_width / 2
        seconds_to_peak = TUNING.jump_speed / TUNING.gravity
        game = Game(poppy=Poppy(x=middle))
        game.cat = Cat(ground=GROUND, x=middle + TUNING.cat_speed * seconds_to_peak)
        game.jump()
        play(game, seconds=1.2)
        assert game.cat.x < middle - TUNING.cat_width  # it has passed underneath her
        assert game.stars == TUNING.max_stars


class TestLosing:
    @staticmethod
    def test_losing_every_star_loses_the_game() -> None:
        game = Game()
        lose_every_star(game)
        assert game.stars == 0
        assert game.lost

    @staticmethod
    def test_poppy_fades_away_after_the_last_star() -> None:
        game = Game()
        lose_every_star(game)
        assert 0 < game.poppy_opacity < 1
        assert not game.poppy_vanished
        play(game, seconds=TUNING.fade_seconds)
        assert game.poppy_opacity == 0
        assert game.poppy_vanished

    @staticmethod
    def test_poppy_is_solid_while_playing() -> None:
        game = Game()
        play(game, seconds=1)
        assert game.poppy_opacity == 1

    @staticmethod
    def test_poppy_cannot_move_once_lost() -> None:
        game = Game()
        lose_every_star(game)
        x = game.poppy.x
        for _ in range(30):
            game.steer(1)
            game.jump()
            game.tick(FRAME)
        assert game.poppy.x == x
        assert game.poppy.on_ground


class TestTryingAgain:
    @staticmethod
    def test_does_nothing_while_still_playing() -> None:
        game = Game()
        game.stars = 3
        game.try_again()
        assert game.stars == 3

    @staticmethod
    def test_waits_for_poppy_to_finish_fading() -> None:
        game = Game()
        lose_every_star(game)
        game.try_again()
        assert game.lost

    @staticmethod
    def test_starts_over_once_poppy_has_faded() -> None:
        game = Game()
        lose_every_star(game)
        play(game, seconds=TUNING.fade_seconds)
        game.try_again()
        assert game.stars == TUNING.max_stars
        assert game.poppy_opacity == 1
        assert game.poppy.feet == TUNING.poppy_start
        assert game.cat.x > TUNING.screen_width


def touched_game() -> Game:
    """Return a game the moment a cat has touched Poppy, standing on the bottom grass."""
    game = Game(poppy=Poppy(x=TUNING.screen_width / 2))
    game.cat = Cat(ground=GROUND, x=TUNING.screen_width / 2 + 30)
    game.tick(FRAME)
    assert game.stars == TUNING.max_stars - 1
    return game


class TestStunned:
    @staticmethod
    def test_not_stunned_at_the_start() -> None:
        game = Game()
        assert not game.poppy_stunned
        assert not game.poppy_flashing

    @staticmethod
    def test_a_touch_stuns_her() -> None:
        assert touched_game().poppy_stunned

    @staticmethod
    def test_she_cannot_walk_while_stunned() -> None:
        game = touched_game()
        x = game.poppy.x
        for _ in range(round(0.9 / FRAME)):
            game.steer(1)
            game.tick(FRAME)
        assert game.poppy.x == x

    @staticmethod
    def test_she_cannot_jump_while_stunned() -> None:
        game = touched_game()
        game.jump()
        game.tick(FRAME)
        assert game.poppy.on_ground

    @staticmethod
    def test_she_keeps_facing_the_same_way_while_stunned() -> None:
        game = touched_game()
        game.poppy.facing = -1
        game.steer(1)
        assert game.poppy.facing == -1

    @staticmethod
    def test_she_can_move_again_after_one_second() -> None:
        game = touched_game()
        play(game, seconds=TUNING.stunned_seconds)
        assert not game.poppy_stunned
        x = game.poppy.x
        game.steer(1)
        game.tick(FRAME)
        assert game.poppy.x > x

    @staticmethod
    def test_she_falls_to_the_ground_if_touched_in_mid_air() -> None:
        # "Stop moving" means she stops walking, not that she hangs in the air.
        game = Game(poppy=Poppy(x=TUNING.screen_width / 2, y=GROUND - 20))
        game.poppy.on_ground = False
        game.cat = Cat(ground=GROUND, x=TUNING.screen_width / 2 + 30)
        play(game, seconds=0.5)
        assert game.poppy_stunned
        assert game.poppy.on_ground

    @staticmethod
    def test_she_flashes_on_and_off_while_stunned() -> None:
        game = touched_game()
        seen = []
        for _ in range(round(TUNING.stunned_seconds / FRAME) - 1):
            seen.append(game.poppy_flashing)
            game.tick(FRAME)
        assert True in seen
        assert False in seen
        changes = sum(before != after for before, after in itertools.pairwise(seen))
        assert changes >= TUNING.stunned_seconds / TUNING.flash_seconds - 2

    @staticmethod
    def test_she_stops_flashing_when_she_can_move_again() -> None:
        game = touched_game()
        play(game, seconds=TUNING.stunned_seconds)
        assert not game.poppy_flashing

    @staticmethod
    def test_the_last_star_fades_her_instead_of_stunning_her() -> None:
        game = Game(stars=1, poppy=Poppy(x=TUNING.screen_width / 2))
        game.cat = Cat(ground=GROUND, x=TUNING.screen_width / 2 + 30)
        game.tick(FRAME)
        assert game.lost
        assert not game.poppy_flashing

    @staticmethod
    def test_trying_again_clears_the_stun() -> None:
        game = touched_game()
        game.stars = 0
        play(game, seconds=TUNING.fade_seconds + 0.1)
        game.seconds_stunned = 0.5
        game.try_again()
        assert not game.poppy_stunned


MIDDLE = TUNING.screen_width / 2


def ready_to_throw() -> Game:
    """Return a game with an icy Poppy on the bottom grass in the middle, facing right."""
    return Game(poppy=Poppy(x=MIDDLE), icy=True)


def throw(game: Game, *, balls: int) -> None:
    """Throw ice balls one after another, waiting between them as the game makes her."""
    for _ in range(balls):
        game.throw_ice_ball()
        game.tick(TUNING.seconds_between_ice_balls)


class TestPawCoins:
    @staticmethod
    def test_the_course_starts_with_its_coins() -> None:
        assert [coin.centre for coin in Game().coins] == list(STARTING_COURSE.coins)

    @staticmethod
    def test_walking_under_a_coin_does_not_pick_it_up() -> None:
        # They float above the grass, so Poppy has to hop to reach them.
        game = Game(poppy=Poppy(x=380))
        game.cat = Cat(ground=GROUND, x=-1000)
        for _ in range(round(2.5 / FRAME)):
            game.steer(1)
            game.tick(FRAME)
        assert game.coins_collected == 0

    @staticmethod
    def test_jumping_into_a_coin_picks_it_up() -> None:
        x, _ = STARTING_COURSE.coins[0]
        game = Game(poppy=Poppy(x=x))
        game.jump()
        play(game, seconds=0.3)
        assert game.coins_collected == 1
        assert len(game.coins) == len(STARTING_COURSE.coins) - 1

    @staticmethod
    def test_a_coin_can_only_be_picked_up_once() -> None:
        x, _ = STARTING_COURSE.coins[0]
        game = Game(poppy=Poppy(x=x))
        for _ in range(3):
            game.jump()
            play(game, seconds=1)
        assert game.coins_collected == 1


class TestIcePower:
    @staticmethod
    def test_appears_in_front_of_poppy_with_the_tenth_coin() -> None:
        game = safe_game()
        game.coins_collected = TUNING.coins_for_ice_power - 1
        game.poppy.facing = -1
        game.coins.append(PawCoin(x=game.poppy.x, y=game.poppy.y - 20))
        game.tick(FRAME)
        assert game.ice_power is not None
        assert game.ice_power.x == game.poppy.x - TUNING.ice_power_distance

    @staticmethod
    def test_does_not_appear_before_the_tenth_coin() -> None:
        game = safe_game()
        game.coins_collected = TUNING.coins_for_ice_power - 2
        game.coins.append(PawCoin(x=game.poppy.x, y=game.poppy.y - 20))
        game.tick(FRAME)
        assert game.ice_power is None

    @staticmethod
    def test_appears_only_once() -> None:
        game = Game(poppy=Poppy(x=MIDDLE), coins_collected=TUNING.coins_for_ice_power - 1)
        game.coins = [PawCoin(x=MIDDLE, y=GROUND - 20)]
        game.tick(FRAME)
        game.ice_power = None
        game.coins = [PawCoin(x=MIDDLE, y=GROUND - 20)]
        game.tick(FRAME)
        assert game.coins_collected == TUNING.coins_for_ice_power + 1
        assert game.ice_power is None

    @staticmethod
    def test_appears_behind_poppy_when_she_is_at_the_edge() -> None:
        game = Game(poppy=Poppy(x=TUNING.screen_width - 40, facing=1), coins_collected=TUNING.coins_for_ice_power - 1)
        game.coins = [PawCoin(x=game.poppy.x, y=GROUND - 20)]
        game.tick(FRAME)
        # With no room in front of her, it appears behind her instead, still clear of her so
        # she has to go and get it.
        assert game.ice_power is not None
        assert game.ice_power.x == game.poppy.x - TUNING.ice_power_distance
        assert not game.icy

    @staticmethod
    def test_walking_into_it_turns_poppy_icy() -> None:
        game = Game(poppy=Poppy(x=MIDDLE))
        game.cat = Cat(ground=GROUND, x=-1000)
        game.ice_power = IcePower(x=MIDDLE + TUNING.ice_power_distance, y=GROUND - TUNING.ice_ball_height)
        for _ in range(round(0.5 / FRAME)):
            game.steer(1)
            game.tick(FRAME)
        assert game.icy
        assert game.ice_power is None


class TestIceBalls:
    @staticmethod
    def test_poppy_cannot_throw_before_she_is_icy() -> None:
        game = Game()
        game.throw_ice_ball()
        assert game.ice_balls == []

    @staticmethod
    def test_she_throws_the_way_she_faces() -> None:
        game = ready_to_throw()
        game.poppy.facing = -1
        game.throw_ice_ball()
        assert game.ice_balls[0].direction == -1
        assert game.ice_balls[0].x < game.poppy.x

    @staticmethod
    def test_one_ball_per_press_however_fast_the_presses() -> None:
        game = ready_to_throw()
        game.throw_ice_ball()
        game.throw_ice_ball()
        assert len(game.ice_balls) == 1

    @staticmethod
    def test_she_cannot_throw_while_stunned() -> None:
        game = ready_to_throw()
        game.seconds_stunned = 0.5
        game.throw_ice_ball()
        assert game.ice_balls == []

    @staticmethod
    def test_a_ball_flies_off_the_screen_and_is_gone() -> None:
        game = ready_to_throw()
        game.cat = Cat(ground=GROUND, x=-1000)
        game.throw_ice_ball()
        play(game, seconds=2)
        assert game.ice_balls == []

    @staticmethod
    def test_a_ball_thrown_from_a_step_flies_over_the_cats() -> None:
        step = STARTING_COURSE.platforms[1]
        game = Game(poppy=Poppy(x=step.left + 60, y=step.top), icy=True)
        game.cat = Cat(ground=GROUND, x=step.left + 200)
        game.throw_ice_ball()
        play(game, seconds=0.5)
        assert game.cat.ice_hits == 0

    @staticmethod
    def test_a_ball_that_hits_a_cat_is_used_up() -> None:
        game = ready_to_throw()
        game.cat = Cat(ground=GROUND, x=MIDDLE + 200)
        game.throw_ice_ball()
        play(game, seconds=0.3)
        assert game.cat.ice_hits == 1
        assert game.ice_balls == []

    @staticmethod
    def test_two_hits_do_not_beat_a_cat() -> None:
        game = ready_to_throw()
        game.cat = Cat(ground=GROUND, x=TUNING.screen_width - 20)
        throw(game, balls=2)
        play(game, seconds=1)
        assert game.cat.ice_hits == 2
        assert not game.cat.beaten

    @staticmethod
    def test_three_hits_beat_a_cat_and_leave_a_coin_where_it_was() -> None:
        game = ready_to_throw()
        game.cat = Cat(ground=GROUND, x=TUNING.screen_width - 20)
        hit = game.cat
        throw(game, balls=3)
        play(game, seconds=1)
        assert hit.beaten
        coin = game.coins[-1]
        assert abs(coin.x - hit.x) < 1
        assert coin.y == GROUND - TUNING.coin_float

    @staticmethod
    def test_poppy_can_walk_into_a_beaten_cats_coin() -> None:
        game = ready_to_throw()
        game.cat = Cat(ground=GROUND, x=TUNING.screen_width - 20)
        throw(game, balls=3)
        play(game, seconds=1)
        coins = game.coins_collected
        for _ in range(round(2 / FRAME)):
            game.steer(1)
            game.tick(FRAME)
        assert game.coins_collected == coins + 1

    @staticmethod
    def test_a_beaten_cat_is_harmless_as_it_fades() -> None:
        game = Game(poppy=Poppy(x=MIDDLE))
        game.cat = Cat(ground=GROUND, x=MIDDLE + 20)
        game.cat.beat()
        game.tick(FRAME)
        assert game.stars == TUNING.max_stars

    @staticmethod
    def test_a_new_cat_comes_in_from_the_right_once_one_has_faded() -> None:
        game = safe_game()
        game.cat = Cat(ground=GROUND, x=MIDDLE)
        game.cat.beat()
        play(game, seconds=TUNING.cat_fade_seconds + 0.05)
        assert not game.cat.beaten
        assert game.cat.x > TUNING.screen_width - 10


class TestLandingOnACat:
    @staticmethod
    def test_jumping_onto_a_cat_beats_it_and_wins_a_coin() -> None:
        # Jump on the spot with the cat timed to be under her as she comes down.
        landing_time = 0.79  # about when a jump from the grass comes back down to a cat's back
        game = Game(poppy=Poppy(x=MIDDLE))
        game.cat = Cat(ground=GROUND, x=MIDDLE + TUNING.cat_speed * landing_time)
        game.jump()
        play(game, seconds=1)
        assert game.cat.beaten
        assert game.coins_collected == 1
        assert game.stars == TUNING.max_stars

    @staticmethod
    def test_she_bounces_up_off_the_cat() -> None:
        game = Game(poppy=Poppy(x=MIDDLE, y=GROUND - 60, on_ground=False))
        game.cat = Cat(ground=GROUND, x=MIDDLE)
        play(game, seconds=0.15)
        assert game.cat.beaten
        assert game.poppy.vertical_speed < 0

    @staticmethod
    def test_the_coin_shows_rising_from_where_the_cat_was() -> None:
        game = Game(poppy=Poppy(x=MIDDLE, y=GROUND - 60, on_ground=False))
        game.cat = Cat(ground=GROUND, x=MIDDLE)
        play(game, seconds=0.15)
        assert len(game.coin_pops) == 1
        assert abs(game.coin_pops[0].x - game.cat.x) < 1
        play(game, seconds=TUNING.coin_pop_seconds)
        assert game.coin_pops == []

    @staticmethod
    def test_a_cat_walking_into_her_side_still_hurts() -> None:
        # Poppy is only just off the grass, coming down, when the cat reaches her: her
        # paws are already below its back, so that is not landing on it.
        game = Game(poppy=Poppy(x=MIDDLE, y=GROUND - 10, on_ground=False))
        game.cat = Cat(ground=GROUND, x=MIDDLE + 40)
        play(game, seconds=0.2)
        assert not game.cat.beaten
        assert game.stars == TUNING.max_stars - 1

    @staticmethod
    def test_the_last_star_lost_and_a_landing_never_happen_together() -> None:
        game = Game(poppy=Poppy(x=MIDDLE, y=GROUND - 60, on_ground=False), stars=1)
        game.cat = Cat(ground=GROUND, x=MIDDLE)
        play(game, seconds=0.15)
        assert game.stars == 1


class TestTryingAgainResetsEverything:
    @staticmethod
    def test_coins_ice_and_balls_all_start_over() -> None:
        game = Game(icy=True, coins_collected=12, ice_power_given=True)
        game.coins = []
        game.ice_balls = [IceBall(x=100, y=100, direction=1)]
        game.stars = 0
        play(game, seconds=TUNING.fade_seconds + 0.1)
        game.try_again()
        assert game.coins_collected == 0
        assert not game.icy
        assert not game.ice_power_given
        assert game.ice_balls == []
        assert len(game.coins) == len(STARTING_COURSE.coins)
