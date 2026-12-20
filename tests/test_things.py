"""Checks the cats, coins, ice power and ice balls on their own, without a game around them."""

from poppy_adventures.things import Cat, CoinPop, IceBall, IcePower, PawCoin, box_around, boxes_overlap
from poppy_adventures.tuning import TUNING

GROUND = 500


class TestCat:
    @staticmethod
    def test_walks_left() -> None:
        cat = Cat(ground=GROUND, x=500)
        cat.tick(1)
        assert cat.x == 500 - TUNING.cat_speed

    @staticmethod
    def test_its_legs_keep_pace_with_its_walking() -> None:
        cat = Cat(ground=GROUND)
        start = cat.walk_phase
        cat.tick(TUNING.stride_length / TUNING.cat_speed / 2)
        assert start is not None
        assert cat.walk_phase is not None
        assert abs(cat.walk_phase - start - 0.5) < 1e-6

    @staticmethod
    def test_two_ice_hits_only_chill_it() -> None:
        cat = Cat(ground=GROUND)
        cat.chill()
        cat.chill()
        assert cat.chilled
        assert not cat.beaten

    @staticmethod
    def test_three_ice_hits_beat_it() -> None:
        cat = Cat(ground=GROUND)
        for _ in range(3):
            cat.chill()
        assert cat.beaten

    @staticmethod
    def test_the_blue_wears_off() -> None:
        cat = Cat(ground=GROUND)
        cat.chill()
        cat.tick(TUNING.cat_chilled_seconds)
        assert not cat.chilled

    @staticmethod
    def test_a_beaten_cat_stops_and_fades_away() -> None:
        cat = Cat(ground=GROUND, x=500)
        cat.beat()
        cat.tick(TUNING.cat_fade_seconds / 2)
        assert cat.x == 500
        assert cat.walk_phase is None
        assert 0 < cat.opacity < 1
        assert not cat.gone
        cat.tick(TUNING.cat_fade_seconds / 2)
        assert cat.gone

    @staticmethod
    def test_beating_a_beaten_cat_does_not_restart_its_fade() -> None:
        cat = Cat(ground=GROUND)
        cat.beat()
        cat.tick(0.2)
        cat.beat()
        assert cat.seconds_fading == 0.2


class TestCoinPop:
    @staticmethod
    def test_rises_and_fades() -> None:
        pop = CoinPop(x=100, y=300)
        pop.seconds = TUNING.coin_pop_seconds / 2
        assert pop.centre[1] < 300
        assert 0 < pop.opacity < 1
        assert not pop.done
        pop.seconds = TUNING.coin_pop_seconds
        assert pop.done


class TestIcePower:
    @staticmethod
    def test_bobs_up_and_down_but_is_touched_where_it_rests() -> None:
        power = IcePower(x=100, y=300)
        heights = set()
        for _ in range(20):
            power.tick(0.05)
            heights.add(power.centre[1])
        assert max(heights) - min(heights) >= TUNING.ice_power_bob
        assert power.hit_box() == box_around(centre=(100, 300), radius=TUNING.ice_power_radius)


class TestIceBall:
    @staticmethod
    def test_flies_the_way_it_was_thrown() -> None:
        left, right = IceBall(x=500, y=300, direction=-1), IceBall(x=500, y=300, direction=1)
        left.tick(0.1)
        right.tick(0.1)
        assert left.x < 500 < right.x

    @staticmethod
    def test_is_gone_once_off_the_screen() -> None:
        assert not IceBall(x=5, y=300, direction=-1).gone
        assert IceBall(x=-TUNING.ice_ball_radius - 1, y=300, direction=-1).gone
        assert IceBall(x=TUNING.screen_width + TUNING.ice_ball_radius + 1, y=300, direction=1).gone


def test_a_coin_is_touched_anywhere_on_it() -> None:
    """Its hit box reaches right to its edge, and no further."""
    coin = PawCoin(x=100, y=100)
    assert boxes_overlap(coin.hit_box(), (100 + TUNING.coin_radius - 1, 100, 200, 101))
    assert not boxes_overlap(coin.hit_box(), (100 + TUNING.coin_radius + 1, 100, 200, 101))
