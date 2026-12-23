
import math

from geometry.point import Point
from geometry.curve_approximation import (
    approximate_curve,
    points_to_segments,
    point_to_segment_distance
)


def test_straight_line():
    """Проверяем аппроксимацию прямой."""

    def curve(t):
        return Point(t, 2 * t)

    points = approximate_curve(curve, 0, 10)

    assert len(points) == 2


def test_circle():
    """Проверяем аппроксимацию окружности."""

    radius = 10

    def circle(t):
        return Point(
            radius * math.cos(t),
            radius * math.sin(t)
        )

    points = approximate_curve(
        circle,
        0,
        2 * math.pi,
        tolerance=0.1
    )

    assert len(points) > 2

    for point in points:
        distance = math.hypot(point.x, point.y)
        assert abs(distance - radius) < 1e-7


def test_points_to_segments():
    """Проверяем преобразование точек в отрезки."""

    points = [
        Point(0, 0),
        Point(5, 0),
        Point(5, 5)
    ]

    segments = points_to_segments(points)

    assert len(segments) == 2

    closed_segments = points_to_segments(
        points,
        closed=True
    )

    assert len(closed_segments) == 3


def test_point_to_segment_distance():
    """Проверяем расстояние от точки до отрезка."""

    distance = point_to_segment_distance(
        Point(5, 3),
        Point(0, 0),
        Point(10, 0)
    )

    assert math.isclose(distance, 3.0)


if __name__ == "__main__":
    test_straight_line()
    test_circle()
    test_points_to_segments()
    test_point_to_segment_distance()

    print("Все тесты успешно пройдены!")
