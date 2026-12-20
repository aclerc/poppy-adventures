"""Checks how the legs move through a walk, without drawing anything.

`paw_position` is the arithmetic behind the walking pictures. A walk that looks right has
each paw planted on the ground sliding backwards, as the body moves on over it, and then
lifting to swing forward again: a paw that slid forward while on the ground would look like
it was skating.
"""

import itertools
import math

from poppy_adventures.sprites import CAT_LEGS, POPPY_LEGS, Leg, paw_position
from poppy_adventures.tuning import TUNING

STEPS = 48  # how finely a whole stride is checked


def paws_through_a_stride(leg: Leg, *, forward: int) -> list[tuple[float, float]]:
    """Return where a paw is at evenly spaced moments through one whole stride."""
    return [paw_position(leg, phase=index / STEPS, airborne=False, forward=forward) for index in range(STEPS + 1)]


class TestStanding:
    @staticmethod
    def test_every_paw_rests_where_it_is_drawn_standing() -> None:
        for leg in (*POPPY_LEGS, *CAT_LEGS):
            assert paw_position(leg, phase=None, airborne=False, forward=1) == leg.paw


class TestWalking:
    @staticmethod
    def test_a_paw_on_the_ground_slides_back_and_a_lifted_paw_swings_forward() -> None:
        for legs, forward in ((POPPY_LEGS, 1), (CAT_LEGS, -1)):
            for leg in legs:
                paws = paws_through_a_stride(leg, forward=forward)
                for (x_before, y_before), (x_after, y_after) in itertools.pairwise(paws):
                    moved_forward = (x_after - x_before) * forward
                    grounded = [math.isclose(y, leg.paw[1]) for y in (y_before, y_after)]
                    if all(grounded):
                        assert moved_forward <= 1e-9, "a paw on the ground slid forward"
                    elif not any(grounded):
                        assert moved_forward >= -1e-9, "a lifted paw swung backward"

    @staticmethod
    def test_paws_never_go_below_the_ground_or_too_far() -> None:
        for leg in (*POPPY_LEGS, *CAT_LEGS):
            for x, y in paws_through_a_stride(leg, forward=1):
                assert y <= leg.paw[1]
                assert leg.paw[1] - y <= TUNING.leg_lift + 1e-9
                assert abs(x - leg.paw[0]) <= TUNING.leg_reach + 1e-9

    @staticmethod
    def test_the_legs_take_turns() -> None:
        # In a walk the four legs step one after another, a quarter of a stride apart, so
        # there is always at least one paw on the ground on each side.
        for legs in (POPPY_LEGS, CAT_LEGS):
            assert sorted(leg.step for leg in legs) == [0.0, 0.25, 0.5, 0.75]
            for index in range(STEPS):
                lifted = [
                    paw_position(leg, phase=index / STEPS, airborne=False, forward=1)[1] < leg.paw[1] for leg in legs
                ]
                assert lifted.count(True) <= 2


class TestLeaping:
    @staticmethod
    def test_front_paws_reach_forward_and_back_paws_reach_back() -> None:
        far_back, far_front, near_back, near_front = POPPY_LEGS
        for front in (far_front, near_front):
            assert paw_position(front, phase=None, airborne=True, forward=1)[0] > front.paw[0]
        for back in (far_back, near_back):
            assert paw_position(back, phase=None, airborne=True, forward=1)[0] < back.paw[0]
