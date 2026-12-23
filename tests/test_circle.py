
import sys
from pathlib import Path

# Добавляем корневую папку проекта в пути поиска модулей.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from geometry.point import Point
from geometry.circle import Circle
from geometry.base_primitive import GeometryPrimitive


def test_circle_creation():
    """Проверяет создание окружности и наследование."""

    center = Point(0, 0)
    circle = Circle(center, 10)

    assert isinstance(circle, GeometryPrimitive)

    assert circle.center is center
    assert circle.radius == 10

    print("Создание окружности: OK")


def test_diameter():
    """Проверяет вычисление диаметра."""

    circle = Circle(Point(0, 0), 10)

    assert circle.diameter == 20

    print("Вычисление диаметра: OK")


def test_control_points():
    """Проверяет получение контрольных точек."""

    circle = Circle(Point(0, 0), 10)

    points = circle.get_control_points()

    assert len(points) == 1
    assert points[0] is circle.center

    print("Контрольные точки: OK")


def test_snap_points():
    """Проверяет получение точек привязки."""

    circle = Circle(Point(0, 0), 10)

    snap_points = circle.get_snap_points()

    assert len(snap_points) == 5

    assert snap_points[0][0] == "center"

    for snap_point in snap_points[1:]:
        assert snap_point[0] == "quadrant"

    # Проверяем координаты характерных точек.
    assert snap_points[1][1].x == 10
    assert snap_points[1][1].y == 0

    assert snap_points[2][1].x == 0
    assert snap_points[2][1].y == 10

    assert snap_points[3][1].x == -10
    assert snap_points[3][1].y == 0

    assert snap_points[4][1].x == 0
    assert snap_points[4][1].y == -10

    print("Точки привязки: OK")


def test_contains():
    """Проверяет попадание точки на окружность."""

    circle = Circle(Point(0, 0), 10)

    # Точка находится на окружности.
    assert circle.contains(Point(10, 0))

    # Точка находится рядом с окружностью.
    assert circle.contains(Point(10, 2), tolerance=2)

    # Точка находится внутри, но не на окружности.
    assert not circle.contains(Point(5, 0))

    # Точка находится снаружи окружности.
    assert not circle.contains(Point(15, 0))

    print("Проверка попадания в окружность: OK")


def test_move():
    """Проверяет перемещение окружности через базовый класс."""

    center = Point(0, 0)
    circle = Circle(center, 10)

    circle.move(5, 3)

    # Проверяем новое положение центра.
    assert circle.center.x == 5
    assert circle.center.y == 3

    # Проверяем, что радиус не изменился.
    assert circle.radius == 10

    # Проверяем, что характерные точки тоже сместились.
    snap_points = circle.get_snap_points()

    assert snap_points[1][1].x == 15
    assert snap_points[1][1].y == 3

    print("Перемещение окружности: OK")


def test_invalid_radius():
    """Проверяет запрет неположительного радиуса."""

    try:
        Circle(Point(0, 0), 0)
    except ValueError:
        pass
    else:
        raise AssertionError("Ожидалась ошибка для нулевого радиуса")

    try:
        Circle(Point(0, 0), -5)
    except ValueError:
        pass
    else:
        raise AssertionError("Ожидалась ошибка для отрицательного радиуса")

    print("Проверка радиуса: OK")


if __name__ == "__main__":
    test_circle_creation()
    test_diameter()
    test_control_points()
    test_snap_points()
    test_contains()
    test_move()
    test_invalid_radius()

    print("\nВсе проверки окружности успешно пройдены!")
