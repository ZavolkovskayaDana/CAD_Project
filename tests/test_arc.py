
import sys
from pathlib import Path

# Добавляем корневую папку проекта в пути поиска модулей.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import math

from geometry.point import Point
from geometry.arc import Arc
from geometry.base_primitive import GeometryPrimitive


def test_arc_creation():
    """Проверяет создание дуги и наследование."""

    center = Point(0, 0)
    arc = Arc(center, 10, 0, math.pi)

    assert isinstance(arc, GeometryPrimitive)
    assert arc.center is center
    assert arc.radius == 10
    assert arc.clockwise is False

    print("Создание дуги: OK")


def test_sweep_angle():
    """Проверяет вычисление угла дуги."""

    arc = Arc(Point(0, 0), 10, 0, math.pi)

    assert math.isclose(arc.sweep_angle, math.pi)

    clockwise_arc = Arc(
        Point(0, 0), 10, 0, math.pi, clockwise=True
    )

    assert math.isclose(clockwise_arc.sweep_angle, math.pi)

    print("Вычисление угла дуги: OK")


def test_three_points_counterclockwise():
    """Проверяет создание дуги по трём точкам против часовой стрелки."""

    start = Point(10, 0)
    middle = Point(0, 10)
    end = Point(-10, 0)

    arc = Arc.from_three_points(start, middle, end)

    assert math.isclose(arc.center.x, 0, abs_tol=1e-9)
    assert math.isclose(arc.center.y, 0, abs_tol=1e-9)
    assert math.isclose(arc.radius, 10, abs_tol=1e-9)
    assert arc.clockwise is False
    assert math.isclose(arc.sweep_angle, math.pi)

    print("Создание дуги по трём точкам против часовой стрелки: OK")


def test_three_points_clockwise():
    """Проверяет создание дуги по трём точкам по часовой стрелке."""

    start = Point(10, 0)
    middle = Point(0, -10)
    end = Point(-10, 0)

    arc = Arc.from_three_points(start, middle, end)

    assert math.isclose(arc.center.x, 0, abs_tol=1e-9)
    assert math.isclose(arc.center.y, 0, abs_tol=1e-9)
    assert math.isclose(arc.radius, 10, abs_tol=1e-9)
    assert arc.clockwise is True
    assert math.isclose(arc.sweep_angle, math.pi)

    print("Создание дуги по трём точкам по часовой стрелке: OK")


def test_control_points():
    """Проверяет контрольные точки дуги."""

    center = Point(0, 0)
    arc = Arc(center, 10, 0, math.pi)

    points = arc.get_control_points()

    assert len(points) == 1
    assert points[0] is center

    print("Контрольные точки: OK")


def test_snap_points():
    """Проверяет получение точек привязки."""

    arc = Arc(Point(0, 0), 10, 0, math.pi)

    snap_points = arc.get_snap_points()

    assert len(snap_points) == 4

    assert snap_points[0][0] == "endpoint"
    assert snap_points[1][0] == "endpoint"
    assert snap_points[2][0] == "midpoint"
    assert snap_points[3][0] == "center"

    # Начальная точка.
    assert math.isclose(snap_points[0][1].x, 10, abs_tol=1e-9)
    assert math.isclose(snap_points[0][1].y, 0, abs_tol=1e-9)

    # Конечная точка.
    assert math.isclose(snap_points[1][1].x, -10, abs_tol=1e-9)
    assert math.isclose(snap_points[1][1].y, 0, abs_tol=1e-9)

    # Середина дуги.
    assert math.isclose(snap_points[2][1].x, 0, abs_tol=1e-9)
    assert math.isclose(snap_points[2][1].y, 10, abs_tol=1e-9)

    # Центр.
    assert snap_points[3][1] is arc.center

    print("Точки привязки: OK")


def test_contains():
    """Проверяет попадание точки на контур дуги."""

    arc = Arc(Point(0, 0), 10, 0, math.pi)

    # Точка находится на дуге.
    assert arc.contains(Point(0, 10))

    # Точка находится на начальном конце дуги.
    assert arc.contains(Point(10, 0))

    # Точка находится на окружности, но вне дуги.
    assert not arc.contains(Point(0, -10))

    # Точка находится далеко от контура.
    assert not arc.contains(Point(0, 0))

    print("Проверка попадания на дугу: OK")


def test_move():
    """Проверяет перемещение дуги через базовый класс."""

    center = Point(0, 0)
    arc = Arc(center, 10, 0, math.pi)

    arc.move(5, 3)

    assert arc.center.x == 5
    assert arc.center.y == 3

    # Радиус и углы должны остаться прежними.
    assert arc.radius == 10
    assert arc.start_angle == 0
    assert arc.end_angle == math.pi

    # Проверяем новое положение начальной точки.
    assert math.isclose(arc.start_point.x, 15, abs_tol=1e-9)
    assert math.isclose(arc.start_point.y, 3, abs_tol=1e-9)

    print("Перемещение дуги: OK")


def test_invalid_radius():
    """Проверяет запрет неположительного радиуса."""

    try:
        Arc(Point(0, 0), 0, 0, math.pi)
    except ValueError:
        pass
    else:
        raise AssertionError("Ожидалась ошибка для нулевого радиуса")

    try:
        Arc(Point(0, 0), -5, 0, math.pi)
    except ValueError:
        pass
    else:
        raise AssertionError("Ожидалась ошибка для отрицательного радиуса")

    print("Проверка радиуса: OK")


def test_collinear_points():
    """Проверяет запрет создания дуги по трём точкам на одной прямой."""

    try:
        Arc.from_three_points(
            Point(0, 0),
            Point(5, 0),
            Point(10, 0)
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Ожидалась ошибка для трёх точек на одной прямой"
        )

    print("Проверка трёх точек на одной прямой: OK")


if __name__ == "__main__":
    test_arc_creation()
    test_sweep_angle()
    test_three_points_counterclockwise()
    test_three_points_clockwise()
    test_control_points()
    test_snap_points()
    test_contains()
    test_move()
    test_invalid_radius()
    test_collinear_points()

    print("\nВсе проверки дуги успешно пройдены!")
