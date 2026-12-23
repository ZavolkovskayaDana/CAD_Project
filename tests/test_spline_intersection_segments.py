
from geometry.point import Point
from geometry.spline import Spline
import math


def test_spline_segments():
    spline = Spline([
        Point(0, 0),
        Point(10, 10),
        Point(20, 0),
        Point(30, 10)
    ])

    segments = spline.get_intersection_segments()

    assert len(segments) > 1

    for start, end in segments:
        assert isinstance(start, Point)
        assert isinstance(end, Point)


def test_spline_not_closed():
    spline = Spline([
        Point(0, 0),
        Point(10, 10),
        Point(20, 0)
    ])

    segments = spline.get_intersection_segments()

    assert segments[-1][1] != segments[0][0]


def test_spline_endpoints():
    spline = Spline([
        Point(0, 0),
        Point(10, 10),
        Point(20, 0)
    ])

    segments = spline.get_intersection_segments()
    curve_points = spline.get_curve_points()

    assert math.isclose(
        segments[0][0].x,
        curve_points[0].x,
        abs_tol=1e-7
    )

    assert math.isclose(
        segments[0][0].y,
        curve_points[0].y,
        abs_tol=1e-7
    )

    assert math.isclose(
        segments[-1][1].x,
        curve_points[-1].x,
        abs_tol=1e-7
    )

    assert math.isclose(
        segments[-1][1].y,
        curve_points[-1].y,
        abs_tol=1e-7
    )


if __name__ == "__main__":
    test_spline_segments()
    print("Тест test_spline_segments пройден!")

    test_spline_not_closed()
    print("Тест test_spline_not_closed пройден!")

    test_spline_endpoints()
    print("Тест test_spline_endpoints пройден!")

    print("\nВсе тесты сплайна пройдены успешно!")
