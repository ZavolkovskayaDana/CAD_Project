import math

from geometry.point import Point
from geometry.ellipse import Ellipse


def test_ellipse_segments():
    ellipse = Ellipse(
        center=Point(0, 0),
        axis_x_point=Point(10, 0),
        axis_y_point=Point(0, 5)
    )

    segments = ellipse.get_intersection_segments()

    assert len(segments) > 4

    for start, end in segments:
        assert isinstance(start, Point)
        assert isinstance(end, Point)


def test_ellipse_closed_contour():
    ellipse = Ellipse(
        center=Point(0, 0),
        axis_x_point=Point(10, 0),
        axis_y_point=Point(0, 5)
    )

    segments = ellipse.get_intersection_segments()

    assert segments[-1][1] == segments[0][0]


def test_ellipse_extreme_points():
    ellipse = Ellipse(
        center=Point(0, 0),
        axis_x_point=Point(10, 0),
        axis_y_point=Point(0, 5)
    )

    segments = ellipse.get_intersection_segments()

    assert math.isclose(
        segments[0][0].x, 10, abs_tol=1e-7
    )
    assert math.isclose(
        segments[0][0].y, 0, abs_tol=1e-7
    )


if __name__ == "__main__":
    test_ellipse_segments()
    test_ellipse_closed_contour()
    test_ellipse_extreme_points()

    print("Все тесты эллипса пройдены!")