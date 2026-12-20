"""Plays the game out without a window: cats walking by, stars lost, fading, and trying again.

`Game.tick` takes its time step from the caller, so these tests can run a cat across the
whole screen, or play until Poppy has lost every star, in a fraction of a second.
"""

import itertools

from poppy_adventures.course import STARTING_COURSE
from poppy_adventures.game import Cat, Game, boxes_overlap
from poppy_adventures.poppy import Poppy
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
