
import sys
from pathlib import Path

# Добавляем корневую папку проекта в пути поиска модулей.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from geometry.point import Point
from geometry.ellipse import Ellipse
from geometry.base_primitive import GeometryPrimitive


def test_ellipse_creation():
    """Проверяет создание эллипса и наследование."""

    center = Point(0, 0)
    ellipse = Ellipse(
        center,
        Point(10, 0),
        Point(0, 5)
    )

    assert isinstance(ellipse, GeometryPrimitive)
    assert ellipse.center is center
    assert ellipse.radius_x == 10
    assert ellipse.radius_y == 5

    print("Создание эллипса: OK")


def test_dimensions():
    """Проверяет вычисление полной длины осей."""

    ellipse = Ellipse(
        Point(0, 0),
        Point(10, 0),
        Point(0, 5)
    )

    assert ellipse.width == 20
    assert ellipse.height == 10

    print("Вычисление размеров: OK")


def test_control_points():
    """Проверяет получение контрольных точек."""

    center = Point(0, 0)

    ellipse = Ellipse(
        center,
        Point(10, 0),
        Point(0, 5)
    )

    points = ellipse.get_control_points()

    assert len(points) == 1
    assert points[0] is center

    print("Контрольные точки: OK")


def test_snap_points():
    """Проверяет получение точек привязки."""

    center = Point(0, 0)

    ellipse = Ellipse(
        center,
        Point(10, 0),
        Point(0, 5)
    )

    snap_points = ellipse.get_snap_points()

    assert len(snap_points) == 5

    assert snap_points[0][0] == "center"

    for snap_point in snap_points[1:]:
        assert snap_point[0] == "quadrant"

    # Правая крайняя точка.
    assert snap_points[1][1].x == 10
    assert snap_points[1][1].y == 0

    # Левая крайняя точка.
    assert snap_points[2][1].x == -10
    assert snap_points[2][1].y == 0

    # Верхняя крайняя точка.
    assert snap_points[3][1].x == 0
    assert snap_points[3][1].y == 5

    # Нижняя крайняя точка.
    assert snap_points[4][1].x == 0
    assert snap_points[4][1].y == -5

    print("Точки привязки: OK")


def test_contains():
    """Проверяет попадание точки на контур эллипса."""

    ellipse = Ellipse(
        Point(0, 0),
        Point(10, 0),
        Point(0, 5)
    )

    # Точка находится на правой части контура.
    assert ellipse.contains(Point(10, 0))

    # Точка находится на верхней части контура.
    assert ellipse.contains(Point(0, 5))

    # Точка находится внутри эллипса, но не на контуре.
    assert not ellipse.contains(Point(2, 0), tolerance=1)

    # Точка находится далеко за пределами эллипса.
    assert not ellipse.contains(Point(20, 0))

    # Центр не является частью контура.
    assert not ellipse.contains(Point(0, 0))

    print("Проверка попадания на контур: OK")


def test_move():
    """Проверяет перемещение эллипса через базовый класс."""

    center = Point(0, 0)

    ellipse = Ellipse(
        center,
        Point(10, 0),
        Point(0, 5)
    )

    ellipse.move(5, 3)

    assert ellipse.center.x == 5
    assert ellipse.center.y == 3

    # Проверяем, что размеры не изменились.
    assert ellipse.radius_x == 10
    assert ellipse.radius_y == 5

    # Проверяем новое положение точек привязки.
    snap_points = ellipse.get_snap_points()

    assert snap_points[1][1].x == 15
    assert snap_points[1][1].y == 3

    assert snap_points[3][1].x == 5
    assert snap_points[3][1].y == 8

    print("Перемещение эллипса: OK")


def test_invalid_axis_points():
    """Проверяет корректность задания полуосей."""

    # Точка горизонтальной полуоси не лежит на оси X.
    try:
        Ellipse(
            Point(0, 0),
            Point(10, 2),
            Point(0, 5)
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Ожидалась ошибка для неправильной точки оси X"
        )

    # Точка вертикальной полуоси не лежит на оси Y.
    try:
        Ellipse(
            Point(0, 0),
            Point(10, 0),
            Point(2, 5)
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Ожидалась ошибка для неправильной точки оси Y"
        )

    # Нулевая горизонтальная полуось.
    try:
        Ellipse(
            Point(0, 0),
            Point(0, 0),
            Point(0, 5)
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Ожидалась ошибка для нулевой горизонтальной полуоси"
        )

    print("Проверка точек осей: OK")


if __name__ == "__main__":
    test_ellipse_creation()
    test_dimensions()
    test_control_points()
    test_snap_points()
    test_contains()
    test_move()
    test_invalid_axis_points()

    print("\nВсе проверки эллипса успешно пройдены!")
