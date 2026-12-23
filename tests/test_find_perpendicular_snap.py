
import math

from geometry.point import Point
from geometry.segment import Segment
from geometry.circle import Circle
from geometry.rectangle import Rectangle
from geometry.object_snap import ObjectSnapManager


def test_find_perpendicular_snap():
    manager = ObjectSnapManager()

    segment = Segment(
        Point(0, 0),
        Point(10, 0)
    )

    circle = Circle(
        Point(20, 0),
        5
    )

    source = Point(5, 5)

    result = manager.find_perpendicular_snap(
        source,
        [segment, circle]
    )

    assert result is not None
    assert result["type"] == "perpendicular"
    assert result["primitive"] is segment

    assert math.isclose(
        result["point"].x,
        5.0,
        abs_tol=1e-7
    )

    assert math.isclose(
        result["point"].y,
        0.0,
        abs_tol=1e-7
    )


def test_find_perpendicular_snap_excludes_source():
    manager = ObjectSnapManager()

    segment = Segment(
        Point(0, 0),
        Point(10, 0)
    )

    rectangle = Rectangle(
        Point(20, 0),
        Point(30, 10)
    )

    source = Point(5, 5)

    result = manager.find_perpendicular_snap(
        source,
        [segment, rectangle],
        source_primitive=segment
    )

    assert result is not None
    assert result["primitive"] is rectangle


def test_find_perpendicular_snap_without_candidates():
    manager = ObjectSnapManager()

    result = manager.find_perpendicular_snap(
        Point(0, 0),
        []
    )

    assert result is None


if __name__ == "__main__":
    test_find_perpendicular_snap()
    print("Тест поиска ближайшего перпендикуляра пройден!")

    test_find_perpendicular_snap_excludes_source()
    print("Тест исключения исходного примитива пройден!")

    test_find_perpendicular_snap_without_candidates()
    print("Тест отсутствия примитивов пройден!")

    print("\nВсе тесты общего поиска перпендикуляра пройдены!")
