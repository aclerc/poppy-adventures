"""Walks Poppy around the starting course without a window.

`Poppy.tick` takes its time step from the caller, so these tests hold arrow keys down for a
number of simulated seconds and then look at where she ended up.
"""

from poppy_adventures.course import STARTING_COURSE, Course, Platform
from poppy_adventures.poppy import Poppy
from poppy_adventures.tuning import TUNING

FRAME = 1 / TUNING.frames_per_second
GROUND = STARTING_COURSE.platforms[0]
LOW_STEP = STARTING_COURSE.platforms[1]


def hold(poppy: Poppy, *, seconds: float, direction: int = 0, jump: bool = False) -> None:
    """Play frames one at a time, the way the game loop does, with keys held down."""
    for _ in range(round(seconds / FRAME)):
        poppy.steer(direction)
        if jump:
            poppy.jump()
        poppy.tick(FRAME)


def settle(poppy: Poppy) -> None:
    """Let go of every key until she has landed."""
    hold(poppy, seconds=2)
    assert poppy.on_ground


class TestStart:
    @staticmethod
    def test_starts_lower_left_on_the_bottom_grass() -> None:
        poppy = Poppy()
        assert poppy.y == GROUND.top
        assert poppy.x < TUNING.screen_width / 4
        assert poppy.on_ground

    @staticmethod
    def test_stays_put_when_no_key_is_held() -> None:
        poppy = Poppy()
        hold(poppy, seconds=1)
        assert poppy.feet == TUNING.poppy_start


class TestWalking:
    @staticmethod
    def test_walks_right_and_faces_right() -> None:
        poppy = Poppy()
        hold(poppy, seconds=0.5, direction=1)
        assert poppy.x > TUNING.poppy_start[0]
        assert poppy.facing == 1

    @staticmethod
    def test_walks_left_and_faces_left() -> None:
        poppy = Poppy(x=500)
        hold(poppy, seconds=0.5, direction=-1)
        assert poppy.x < 500
        assert poppy.facing == -1

    @staticmethod
    def test_keeps_facing_the_way_she_last_walked_after_stopping() -> None:
        poppy = Poppy(x=500)
        hold(poppy, seconds=0.2, direction=-1)
        hold(poppy, seconds=0.2)
        assert poppy.facing == -1

    @staticmethod
    def test_cannot_walk_off_the_left_edge() -> None:
        poppy = Poppy()
        hold(poppy, seconds=3, direction=-1)
        assert poppy.x - TUNING.poppy_width / 2 >= 0

    @staticmethod
    def test_cannot_walk_off_the_right_edge() -> None:
        poppy = Poppy()
        hold(poppy, seconds=6, direction=1)
        assert poppy.x + TUNING.poppy_width / 2 <= TUNING.screen_width


class TestJumping:
    @staticmethod
    def test_jumps_up_and_lands_back_on_the_ground() -> None:
        poppy = Poppy(x=700)
        hold(poppy, seconds=0.3, jump=True)
        assert poppy.y < GROUND.top - 100
        settle(poppy)
        assert poppy.y == GROUND.top

    @staticmethod
    def test_cannot_jump_again_in_mid_air() -> None:
        # Holding UP the whole way must give one jump, not a rocket.
        poppy = Poppy(x=700)
        hold(poppy, seconds=0.6, jump=True)
        assert poppy.y > GROUND.top - 200

    @staticmethod
    def test_cannot_jump_off_the_top_of_the_screen() -> None:
        top_right = STARTING_COURSE.platforms[4]
        poppy = Poppy(x=800, y=top_right.top)
        hold(poppy, seconds=0.4, jump=True)
        assert poppy.y - TUNING.poppy_height >= 0

    @staticmethod
    def test_jumps_up_through_a_platform_and_lands_on_it() -> None:
        poppy = Poppy(x=(LOW_STEP.left + LOW_STEP.right) / 2)
        hold(poppy, seconds=0.1, jump=True)
        settle(poppy)
        assert poppy.y == LOW_STEP.top

    @staticmethod
    def test_falls_when_walking_off_the_end_of_a_platform() -> None:
        poppy = Poppy(x=LOW_STEP.right - 10, y=LOW_STEP.top)
        hold(poppy, seconds=0.5, direction=1)
        settle(poppy)
        assert poppy.y == GROUND.top

    @staticmethod
    def test_a_long_frame_does_not_drop_her_through_the_grass() -> None:
        poppy = Poppy(course=Course(platforms=(Platform(left=0, top=500, width=960),), dirt=()), x=400, y=100)
        poppy.on_ground = False
        poppy.tick(5.0)
        assert poppy.y == 500


class TestTheCourse:
    @staticmethod
    def test_every_step_up_to_the_top_right_is_reachable() -> None:
        # Climbs the staircase the way a player would: walk to just short of the next step,
        # jump, and steer right while rising. If a playtest tweak makes a step too high or too
        # far to reach, this fails.
        poppy = Poppy()
        for platform in STARTING_COURSE.platforms[1:5]:
            target = platform.left - 30
            hold(poppy, seconds=abs(target - poppy.x) / TUNING.walk_speed, direction=1 if target > poppy.x else -1)
            hold(poppy, seconds=0.4, jump=True, direction=1)
            settle(poppy)
            assert poppy.y == platform.top, f"did not reach the step at {platform.left}"


class TestStride:
    @staticmethod
    def test_no_stride_while_standing() -> None:
        poppy = Poppy()
        hold(poppy, seconds=0.2)
        assert poppy.walk_phase is None

    @staticmethod
    def test_the_stride_keeps_pace_with_the_ground_covered() -> None:
        poppy = Poppy(x=300)
        poppy.steer(1)
        poppy.tick(0.01)
        start = poppy.walk_phase
        poppy.tick(TUNING.stride_length / TUNING.walk_speed / 4)
        assert start is not None
        assert poppy.walk_phase is not None
        assert abs((poppy.walk_phase - start) % 1 - 0.25) < 1e-6

    @staticmethod
    def test_no_stride_in_the_air() -> None:
        poppy = Poppy(x=700)
        hold(poppy, seconds=0.2, direction=1, jump=True)
        assert not poppy.on_ground
        assert poppy.walk_phase is None

    @staticmethod
    def test_no_stride_when_pushing_against_the_edge() -> None:
        poppy = Poppy()
        hold(poppy, seconds=2, direction=-1)
        assert poppy.walk_phase is None


def test_bounce_springs_her_up() -> None:
    """Landing on a cat throws her back up into the air."""
    poppy = Poppy(x=700)
    poppy.bounce()
    hold(poppy, seconds=0.2)
    assert poppy.y < GROUND.top - 50
