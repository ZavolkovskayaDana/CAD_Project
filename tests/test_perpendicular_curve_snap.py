
import math

from geometry.point import Point
from geometry.circle import Circle
from geometry.arc import Arc
from geometry.object_snap import ObjectSnapManager


def test_perpendicular_point_on_circle():
    manager = ObjectSnapManager()

    circle = Circle(Point(0, 0), 10)
    source = Point(20, 0)

    result = manager.perpendicular_point_on_circle(
        source, circle
    )

    assert result is not None
    assert math.isclose(result.x, 10.0, abs_tol=1e-7)
    assert math.isclose(result.y, 0.0, abs_tol=1e-7)


def test_perpendicular_point_on_circle_diagonal():
    manager = ObjectSnapManager()

    circle = Circle(Point(0, 0), 10)
    source = Point(10, 10)

    result = manager.perpendicular_point_on_circle(
        source, circle
    )

    expected = 10 / math.sqrt(2)

    assert math.isclose(result.x, expected, abs_tol=1e-7)
    assert math.isclose(result.y, expected, abs_tol=1e-7)


def test_perpendicular_point_at_circle_center():
    manager = ObjectSnapManager()

    circle = Circle(Point(0, 0), 10)
    source = Point(0, 0)

    result = manager.perpendicular_point_on_circle(
        source, circle
    )

    assert result is None


def test_perpendicular_point_on_arc():
    manager = ObjectSnapManager()

    arc = Arc(
        center=Point(0, 0),
        radius=10,
        start_angle=0,
        end_angle=math.pi / 2
    )

    source = Point(10, 10)

    result = manager.perpendicular_point_on_arc(
        source, arc
    )

    expected = 10 / math.sqrt(2)

    assert result is not None
    assert math.isclose(result.x, expected, abs_tol=1e-7)
    assert math.isclose(result.y, expected, abs_tol=1e-7)


if __name__ == "__main__":
    test_perpendicular_point_on_circle()
    print("Тест перпендикуляра к окружности пройден!")

    test_perpendicular_point_on_circle_diagonal()
    print("Тест диагонального перпендикуляра к окружности пройден!")

    test_perpendicular_point_at_circle_center()
    print("Тест точки в центре окружности пройден!")

    test_perpendicular_point_on_arc()
    print("Тест перпендикуляра к дуге пройден!")

    print("\nВсе тесты перпендикулярной привязки к кривым пройдены!")
