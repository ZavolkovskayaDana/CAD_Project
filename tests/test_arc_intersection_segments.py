
import math

from geometry.point import Point
from geometry.arc import Arc


def test_arc_segments():
    arc = Arc(
        center=Point(0, 0),
        radius=10,
        start_angle=0,
        end_angle=math.pi / 2
    )

    segments = arc.get_intersection_segments()

    assert len(segments) > 1

    for start, end in segments:
        assert isinstance(start, Point)
        assert isinstance(end, Point)


def test_arc_start_and_end():
    arc = Arc(
        center=Point(0, 0),
        radius=10,
        start_angle=0,
        end_angle=math.pi / 2
    )

    segments = arc.get_intersection_segments()

    assert math.isclose(
        segments[0][0].x,
        arc.start_point.x,
        abs_tol=1e-7
    )

    assert math.isclose(
        segments[-1][1].x,
        arc.end_point.x,
        abs_tol=1e-7
    )

    assert math.isclose(
        segments[-1][1].y,
        arc.end_point.y,
        abs_tol=1e-7
    )


def test_arc_not_closed():
    arc = Arc(
        center=Point(0, 0),
        radius=10,
        start_angle=0,
        end_angle=math.pi / 2
    )

    segments = arc.get_intersection_segments()

    # Конец дуги не должен соединяться с её началом.
    assert segments[-1][1] != segments[0][0]


def test_clockwise_arc():
    arc = Arc(
        center=Point(0, 0),
        radius=10,
        start_angle=0,
        end_angle=math.pi / 2,
        clockwise=True
    )

    segments = arc.get_intersection_segments()

    assert len(segments) > 1


if __name__ == "__main__":
    test_arc_segments()
    test_arc_start_and_end()
    test_arc_not_closed()
    test_clockwise_arc()

    print("Все тесты дуги пройдены!")
