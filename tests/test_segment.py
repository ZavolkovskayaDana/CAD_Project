
import sys
from pathlib import Path

# Добавляем корневую папку проекта в пути поиска модулей.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from geometry.point import Point
from geometry.segment import Segment
from geometry.base_primitive import GeometryPrimitive

def test_segment_creation():
    """Проверяет создание отрезка и наследование."""

    start = Point(0, 0)
    end = Point(10, 0)

    segment = Segment(start, end)

    assert isinstance(segment, GeometryPrimitive)

    assert segment.start is start
    assert segment.end is end

    assert segment.length == 10

    print("Создание отрезка: OK")


def test_control_points():
    """Проверяет получение контрольных точек."""

    segment = Segment(
        Point(0, 0),
        Point(10, 0)
    )

    points = segment.get_control_points()

    assert len(points) == 2
    assert points[0] is segment.start
    assert points[1] is segment.end

    print("Контрольные точки: OK")


def test_snap_points():
    """Проверяет получение точек привязки."""

    segment = Segment(
        Point(0, 0),
        Point(10, 0)
    )

    snap_points = segment.get_snap_points()

    assert len(snap_points) == 3

    assert snap_points[0][0] == "endpoint"
    assert snap_points[1][0] == "endpoint"
    assert snap_points[2][0] == "midpoint"

    midpoint = snap_points[2][1]

    assert midpoint.x == 5
    assert midpoint.y == 0

    print("Точки привязки: OK")


def test_contains():
    """Проверяет определение попадания точки на отрезок."""

    segment = Segment(
        Point(0, 0),
        Point(10, 0)
    )

    # Точка находится рядом с отрезком.
    assert segment.contains(Point(5, 1), tolerance=2)

    # Точка находится слишком далеко.
    assert not segment.contains(Point(5, 5), tolerance=2)

    # Точка находится за пределами отрезка.
    assert not segment.contains(Point(15, 0), tolerance=2)

    print("Проверка попадания в отрезок: OK")


def test_move():
    """Проверяет перемещение через базовый класс."""

    start = Point(0, 0)
    end = Point(10, 0)

    segment = Segment(start, end)

    segment.move(5, 3)

    assert segment.start.x == 5
    assert segment.start.y == 3

    assert segment.end.x == 15
    assert segment.end.y == 3

    assert segment.length == 10

    print("Перемещение отрезка: OK")


if __name__ == "__main__":
    test_segment_creation()
    test_control_points()
    test_snap_points()
    test_contains()
    test_move()

    print("\nВсе проверки успешно пройдены!")
