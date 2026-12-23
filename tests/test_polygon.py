
import sys
from pathlib import Path

# Добавляем корневую папку проекта в пути поиска модулей.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import math

from geometry.point import Point
from geometry.polygon import Polygon
from geometry.base_primitive import GeometryPrimitive


def test_polygon_creation():
    """Проверяет создание правильного многоугольника."""

    center = Point(0, 0)
    polygon = Polygon(center, 10, 6)

    assert isinstance(polygon, GeometryPrimitive)
    assert polygon.center is center
    assert polygon.radius == 10
    assert polygon.sides == 6
    assert polygon.inscribed is True

    print("Создание многоугольника: OK")


def test_vertices():
    """Проверяет вычисление вершин вписанного многоугольника."""

    polygon = Polygon(Point(0, 0), 10, 4)

    vertices = polygon.vertices

    assert len(vertices) == 4

    assert math.isclose(vertices[0].x, 10, abs_tol=1e-9)
    assert math.isclose(vertices[0].y, 0, abs_tol=1e-9)

    assert math.isclose(vertices[1].x, 0, abs_tol=1e-9)
    assert math.isclose(vertices[1].y, 10, abs_tol=1e-9)

    print("Вычисление вершин: OK")


def test_circumscribed_polygon():
    """Проверяет создание описанного многоугольника."""

    polygon = Polygon(
        Point(0, 0),
        10,
        4,
        inscribed=False
    )

    vertices = polygon.vertices

    assert len(vertices) == 4

    # Расстояние от центра до каждой вершины.
    for vertex in vertices:
        distance = math.hypot(vertex.x, vertex.y)

        assert math.isclose(
            distance,
            polygon.vertex_radius,
            abs_tol=1e-9
        )

    # Середина первой стороны должна находиться
    # на заданном расстоянии от центра.
    first_midpoint = Point(
        (vertices[0].x + vertices[1].x) / 2,
        (vertices[0].y + vertices[1].y) / 2
    )

    distance = math.hypot(
        first_midpoint.x,
        first_midpoint.y
    )

    assert math.isclose(distance, 10, abs_tol=1e-9)

    print("Создание описанного многоугольника: OK")


def test_vertex_radius():
    """Проверяет вычисление расстояния до вершины."""

    inscribed_polygon = Polygon(
        Point(0, 0),
        10,
        4
    )

    circumscribed_polygon = Polygon(
        Point(0, 0),
        10,
        4,
        inscribed=False
    )

    assert inscribed_polygon.vertex_radius == 10

    assert math.isclose(
        circumscribed_polygon.vertex_radius,
        10 / math.cos(math.pi / 4),
        abs_tol=1e-9
    )

    print("Вычисление радиуса до вершины: OK")


def test_rotation():
    """Проверяет поворот многоугольника."""

    polygon = Polygon(
        Point(0, 0),
        10,
        4,
        rotation_angle=math.pi / 2
    )

    first_vertex = polygon.vertices[0]

    assert math.isclose(first_vertex.x, 0, abs_tol=1e-9)
    assert math.isclose(first_vertex.y, 10, abs_tol=1e-9)

    print("Поворот многоугольника: OK")


def test_control_points():
    """Проверяет контрольные точки."""

    center = Point(0, 0)
    polygon = Polygon(center, 10, 5)

    points = polygon.get_control_points()

    assert len(points) == 1
    assert points[0] is center

    print("Контрольные точки: OK")


def test_snap_points():
    """Проверяет получение точек привязки."""

    polygon = Polygon(Point(0, 0), 10, 5)

    snap_points = polygon.get_snap_points()

    assert len(snap_points) == 11

    assert snap_points[0][0] == "center"

    assert sum(
        1 for kind, point in snap_points
        if kind == "vertex"
    ) == 5

    assert sum(
        1 for kind, point in snap_points
        if kind == "midpoint"
    ) == 5

    print("Точки привязки: OK")


def test_contains():
    """Проверяет попадание точки на контур многоугольника."""

    polygon = Polygon(Point(0, 0), 10, 4)

    vertices = polygon.vertices

    # Проверяем попадание в вершину.
    assert polygon.contains(vertices[0])

    # Проверяем попадание в середину первой стороны.
    midpoint = Point(
        (vertices[0].x + vertices[1].x) / 2,
        (vertices[0].y + vertices[1].y) / 2
    )

    assert polygon.contains(midpoint)

    # Точка находится внутри многоугольника.
    assert not polygon.contains(Point(0, 0))

    # Точка находится далеко за пределами многоугольника.
    assert not polygon.contains(Point(20, 20))

    print("Проверка попадания на контур: OK")


def test_move():
    """Проверяет перемещение многоугольника."""

    center = Point(0, 0)
    polygon = Polygon(center, 10, 4)

    polygon.move(5, 3)

    assert polygon.center.x == 5
    assert polygon.center.y == 3

    assert polygon.radius == 10
    assert polygon.sides == 4

    # Проверяем новое положение первой вершины.
    first_vertex = polygon.vertices[0]

    assert math.isclose(first_vertex.x, 15, abs_tol=1e-9)
    assert math.isclose(first_vertex.y, 3, abs_tol=1e-9)

    print("Перемещение многоугольника: OK")


def test_invalid_parameters():
    """Проверяет ограничения параметров многоугольника."""

    try:
        Polygon(Point(0, 0), 10, 2)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Ожидалась ошибка для количества сторон меньше трёх"
        )

    try:
        Polygon(Point(0, 0), 0, 5)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Ожидалась ошибка для нулевого радиуса"
        )

    try:
        Polygon(Point(0, 0), -5, 5)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Ожидалась ошибка для отрицательного радиуса"
        )

    try:
        Polygon(Point(0, 0), 10, 5.5)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Ожидалась ошибка для нецелого количества сторон"
        )

    print("Проверка параметров: OK")


if __name__ == "__main__":
    test_polygon_creation()
    test_vertices()
    test_circumscribed_polygon()
    test_vertex_radius()
    test_rotation()
    test_control_points()
    test_snap_points()
    test_contains()
    test_move()
    test_invalid_parameters()

    print("\nВсе проверки многоугольника успешно пройдены!")
