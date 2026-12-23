
import sys
from pathlib import Path

# Добавляем корневую папку проекта в пути поиска модулей.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from geometry.point import Point
from geometry.rectangle import Rectangle
from geometry.base_primitive import GeometryPrimitive


def test_rectangle_creation():
    """Проверяет создание прямоугольника по двум точкам."""

    rectangle = Rectangle(Point(0, 0), Point(10, 5))

    assert isinstance(rectangle, GeometryPrimitive)

    assert rectangle.width == 10
    assert rectangle.height == 5

    assert rectangle.bottom_left.x == 0
    assert rectangle.bottom_left.y == 0

    assert rectangle.top_right.x == 10
    assert rectangle.top_right.y == 5

    print("Создание прямоугольника: OK")


def test_reversed_points():
    """Проверяет создание при обратном порядке точек."""

    rectangle = Rectangle(Point(10, 5), Point(0, 0))

    assert rectangle.bottom_left.x == 0
    assert rectangle.bottom_left.y == 0

    assert rectangle.top_right.x == 10
    assert rectangle.top_right.y == 5

    print("Создание с обратным порядком точек: OK")


def test_dimensions():
    """Проверяет вычисление ширины, высоты и центра."""

    rectangle = Rectangle(Point(0, 0), Point(10, 6))

    assert rectangle.width == 10
    assert rectangle.height == 6

    assert rectangle.center.x == 5
    assert rectangle.center.y == 3

    print("Вычисление размеров и центра: OK")


def test_from_point_size():
    """Проверяет создание по точке, ширине и высоте."""

    rectangle = Rectangle.from_point_size(
        Point(2, 3),
        8,
        4
    )

    assert rectangle.width == 8
    assert rectangle.height == 4

    assert rectangle.bottom_left.x == 2
    assert rectangle.bottom_left.y == 3

    assert rectangle.top_right.x == 10
    assert rectangle.top_right.y == 7

    print("Создание по точке, ширине и высоте: OK")


def test_from_center_size():
    """Проверяет создание по центру, ширине и высоте."""

    rectangle = Rectangle.from_center_size(
        Point(5, 5),
        10,
        6
    )

    assert rectangle.width == 10
    assert rectangle.height == 6

    assert rectangle.bottom_left.x == 0
    assert rectangle.bottom_left.y == 2

    assert rectangle.top_right.x == 10
    assert rectangle.top_right.y == 8

    assert rectangle.center.x == 5
    assert rectangle.center.y == 5

    print("Создание по центру, ширине и высоте: OK")


def test_control_points():
    """Проверяет контрольные точки."""

    rectangle = Rectangle(Point(0, 0), Point(10, 5))

    points = rectangle.get_control_points()

    assert len(points) == 2

    assert points[0] is rectangle.bottom_left
    assert points[1] is rectangle.top_right

    print("Контрольные точки: OK")


def test_snap_points():
    """Проверяет получение точек привязки."""

    rectangle = Rectangle(Point(0, 0), Point(10, 6))

    snap_points = rectangle.get_snap_points()

    assert len(snap_points) == 9

    assert sum(1 for kind, point in snap_points if kind == "corner") == 4
    assert sum(1 for kind, point in snap_points if kind == "midpoint") == 4
    assert sum(1 for kind, point in snap_points if kind == "center") == 1

    center_point = snap_points[-1][1]

    assert center_point.x == 5
    assert center_point.y == 3

    print("Точки привязки: OK")


def test_outline_points():
    """Проверяет получение контура прямоугольника."""

    rectangle = Rectangle(Point(0, 0), Point(10, 5))

    points = rectangle.get_outline_points()

    assert len(points) == 4

    assert points[0].x == 0
    assert points[0].y == 0

    assert points[1].x == 10
    assert points[1].y == 0

    print("Получение контура: OK")


def test_chamfer():
    """Проверяет создание прямоугольника с фасками."""

    rectangle = Rectangle(
        Point(0, 0),
        Point(10, 6),
        chamfer=1
    )

    assert rectangle.chamfer == 1
    assert rectangle.corner_radius == 0

    points = rectangle.get_outline_points()

    assert len(points) == 8

    assert points[0].x == 1
    assert points[0].y == 0

    assert points[1].x == 9
    assert points[1].y == 0

    print("Фаски: OK")


def test_corner_radius():
    """Проверяет создание прямоугольника со скруглениями."""

    rectangle = Rectangle(
        Point(0, 0),
        Point(10, 6),
        corner_radius=1
    )

    assert rectangle.corner_radius == 1
    assert rectangle.chamfer == 0

    points = rectangle.get_outline_points()

    assert len(points) == 36

    # Первая точка находится на нижней части скруглённого угла.
    assert abs(points[0].x - 1) < 1e-9
    assert abs(points[0].y - 0) < 1e-9

    print("Скругления: OK")


def test_contains():
    """Проверяет попадание точки на контур прямоугольника."""

    rectangle = Rectangle(Point(0, 0), Point(10, 5))

    # Точка находится на нижней стороне.
    assert rectangle.contains(Point(5, 0))

    # Точка находится на левой стороне.
    assert rectangle.contains(Point(0, 3))

    # Точка находится внутри, но не на контуре.
    assert not rectangle.contains(Point(5, 2))

    # Точка находится далеко от прямоугольника.
    assert not rectangle.contains(Point(20, 20))

    print("Проверка попадания на контур: OK")


def test_contains_chamfer():
    """Проверяет попадание на контур прямоугольника с фасками."""

    rectangle = Rectangle(
        Point(0, 0),
        Point(10, 6),
        chamfer=1
    )

    # Точка находится на нижней стороне.
    assert rectangle.contains(Point(5, 0))

    # Точка находится на диагональной фаске.
    assert rectangle.contains(Point(0.5, 0.5))

    print("Проверка контура с фасками: OK")


def test_move():
    """Проверяет перемещение прямоугольника."""

    rectangle = Rectangle(Point(0, 0), Point(10, 5))

    rectangle.move(3, 4)

    assert rectangle.bottom_left.x == 3
    assert rectangle.bottom_left.y == 4

    assert rectangle.top_right.x == 13
    assert rectangle.top_right.y == 9

    assert rectangle.width == 10
    assert rectangle.height == 5

    print("Перемещение прямоугольника: OK")


def test_invalid_dimensions():
    """Проверяет запрет нулевых и отрицательных размеров."""

    try:
        Rectangle(Point(0, 0), Point(0, 5))
    except ValueError:
        pass
    else:
        raise AssertionError("Ожидалась ошибка для нулевой ширины")

    try:
        Rectangle.from_point_size(Point(0, 0), -5, 3)
    except ValueError:
        pass
    else:
        raise AssertionError("Ожидалась ошибка для отрицательной ширины")

    print("Проверка размеров: OK")


def test_invalid_corner_parameters():
    """Проверяет ограничения фасок и скруглений."""

    try:
        Rectangle(
            Point(0, 0),
            Point(10, 5),
            chamfer=1,
            corner_radius=1
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Ожидалась ошибка при одновременной фаске и скруглении"
        )

    try:
        Rectangle(
            Point(0, 0),
            Point(10, 5),
            chamfer=3
        )
    except ValueError:
        pass
    else:
        raise AssertionError("Ожидалась ошибка для слишком большой фаски")

    print("Проверка фасок и скруглений: OK")


if __name__ == "__main__":
    test_rectangle_creation()
    test_reversed_points()
    test_dimensions()
    test_from_point_size()
    test_from_center_size()
    test_control_points()
    test_snap_points()
    test_outline_points()
    test_chamfer()
    test_corner_radius()
    test_contains()
    test_contains_chamfer()
    test_move()
    test_invalid_dimensions()
    test_invalid_corner_parameters()

    print("\nВсе проверки прямоугольника успешно пройдены!")
