
import math

from geometry.point import Point
from geometry.arc import Arc
from geometry.object_snap import ObjectSnapManager


def test_tangent_points_on_arc():
    manager = ObjectSnapManager()

    arc = Arc(
        center=Point(0, 0),
        radius=5,
        start_angle=0,
        end_angle=math.pi
    )

    source = Point(10, 0)

    results = manager.tangent_points_on_arc(
        source,
        arc
    )

    # Для верхней полуокружности должна остаться
    # только одна из двух точек касания.
    assert len(results) == 1

    result = results[0]

    assert result.y >= -1e-7

    # Проверяем принадлежность окружности.
    distance = math.hypot(
        result.x - arc.center.x,
        result.y - arc.center.y
    )

    assert math.isclose(
        distance,
        arc.radius,
        abs_tol=1e-7
    )

    # Проверяем перпендикулярность радиуса касательной.
    radius_x = result.x - arc.center.x
    radius_y = result.y - arc.center.y

    tangent_x = source.x - result.x
    tangent_y = source.y - result.y

    dot_product = (
        radius_x * tangent_x
        + radius_y * tangent_y
    )

    assert abs(dot_product) < 1e-7


def test_no_tangent_points_on_arc():
    manager = ObjectSnapManager()

    # Нижняя полуокружность.
    arc = Arc(
        center=Point(0, 0),
        radius=5,
        start_angle=math.pi,
        end_angle=2 * math.pi
    )

    source = Point(10, 0)

    results = manager.tangent_points_on_arc(
        source,
        arc
    )

    assert len(results) == 1
    assert results[0].y <= 1e-7


def test_source_inside_arc_circle():
    manager = ObjectSnapManager()

    arc = Arc(
        center=Point(0, 0),
        radius=5,
        start_angle=0,
        end_angle=math.pi
    )

    source = Point(2, 0)

    results = manager.tangent_points_on_arc(
        source,
        arc
    )

    assert results == []


if __name__ == "__main__":
    test_tangent_points_on_arc()
    print("Тест касательной к верхней дуге пройден!")

    test_no_tangent_points_on_arc()
    print("Тест касательной к нижней дуге пройден!")

    test_source_inside_arc_circle()
    print("Тест точки внутри окружности дуги пройден!")

    print("\nВсе тесты касательных к дуге пройдены!")
