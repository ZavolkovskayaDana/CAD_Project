
from geometry.point import Point
from geometry.circle import Circle
from geometry.object_snap import ObjectSnapManager


def test_two_intersection_points():
    """Две окружности пересекаются в двух точках."""

    manager = ObjectSnapManager()

    circle1 = Circle(Point(0, 0), 5)
    circle2 = Circle(Point(6, 0), 5)

    intersections = manager.find_intersections(
        circle1,
        circle2
    )

    assert len(intersections) == 2

    for point in intersections:
        assert abs(point.x - 3) < 0.6
        assert abs(abs(point.y) - 4) < 0.6

    print("Тест 1 пройден: две точки пересечения.")


def test_touching_circles():
    """Две окружности касаются в одной точке."""

    manager = ObjectSnapManager()

    circle1 = Circle(Point(0, 0), 5)
    circle2 = Circle(Point(10, 0), 5)

    intersections = manager.find_intersections(
        circle1,
        circle2
    )

    assert len(intersections) == 1
    assert abs(intersections[0].x - 5) < 0.1
    assert abs(intersections[0].y) < 0.1

    print("Тест 2 пройден: касание в одной точке.")


def test_no_intersection():
    """Окружности не пересекаются."""

    manager = ObjectSnapManager()

    circle1 = Circle(Point(0, 0), 5)
    circle2 = Circle(Point(12, 0), 5)

    intersections = manager.find_intersections(
        circle1,
        circle2
    )

    assert len(intersections) == 0

    print("Тест 3 пройден: пересечений нет.")


def test_inner_circle_without_touching():
    """Одна окружность находится внутри другой."""

    manager = ObjectSnapManager()

    circle1 = Circle(Point(0, 0), 10)
    circle2 = Circle(Point(0, 0), 3)

    intersections = manager.find_intersections(
        circle1,
        circle2
    )

    assert len(intersections) == 0

    print("Тест 4 пройден: вложенные окружности.")


if __name__ == "__main__":
    test_two_intersection_points()
    test_touching_circles()
    test_no_intersection()
    test_inner_circle_without_touching()

    print("\nВсе тесты завершены!")
