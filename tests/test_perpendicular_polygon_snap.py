
import math

from geometry.point import Point
from geometry.rectangle import Rectangle
from geometry.polygon import Polygon
from geometry.object_snap import ObjectSnapManager


def test_perpendicular_point_on_rectangle():
    manager = ObjectSnapManager()

    rectangle = Rectangle(
        Point(0, 0),
        Point(10, 5)
    )

    source = Point(5, 8)

    result = manager.perpendicular_point_on_segments(
        source,
        rectangle
    )

    assert result is not None
    assert math.isclose(result.x, 5.0, abs_tol=1e-7)
    assert math.isclose(result.y, 5.0, abs_tol=1e-7)


def test_perpendicular_point_on_polygon():
    manager = ObjectSnapManager()

    polygon = Polygon(
        center=Point(0, 0),
        radius=10,
        sides=4
    )

    source = Point(0, 15)

    result = manager.perpendicular_point_on_segments(
        source,
        polygon
    )

    assert result is not None

    # Проекция должна находиться на одной из сторон.
    assert math.isclose(
        result.x,
        0.0,
        abs_tol=1e-7
    )

    assert math.isclose(
        result.y,
        10.0,
        abs_tol=1e-7
    )


if __name__ == "__main__":
    test_perpendicular_point_on_rectangle()
    print("Тест перпендикуляра к прямоугольнику пройден!")

    test_perpendicular_point_on_polygon()
    print("Тест перпендикуляра к многоугольнику пройден!")

    print("\nВсе тесты перпендикуляра к прямолинейным контурам пройдены!")
