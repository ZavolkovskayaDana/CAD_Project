
import math

from geometry.point import Point
from geometry.circle import Circle


def test_circle_segments():
    circle = Circle(Point(0, 0), 10)

    segments = circle.get_intersection_segments()

    assert len(segments) > 4

    # Каждый сегмент должен содержать две точки.
    for start, end in segments:
        assert isinstance(start, Point)
        assert isinstance(end, Point)


def test_circle_closed_contour():
    circle = Circle(Point(0, 0), 10)

    segments = circle.get_intersection_segments()

    # Последний сегмент должен соединяться с первым.
    assert segments[-1][1] == segments[0][0]


def test_circle_accuracy():
    circle = Circle(Point(0, 0), 10)

    segments = circle.get_intersection_segments(
        tolerance=0.1
    )

    for start, end in segments:
        middle_x = (start.x + end.x) / 2
        middle_y = (start.y + end.y) / 2

        # Середина хорды должна находиться внутри окружности.
        distance = math.hypot(middle_x, middle_y)

        assert distance <= circle.radius


if __name__ == "__main__":
    test_circle_segments()
    test_circle_closed_contour()
    test_circle_accuracy()

    print("Все тесты окружности пройдены!")
