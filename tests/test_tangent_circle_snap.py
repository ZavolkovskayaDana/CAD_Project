
import math

from geometry.point import Point
from geometry.circle import Circle
from geometry.object_snap import ObjectSnapManager


def test_two_tangent_points():
    manager = ObjectSnapManager()

    circle = Circle(Point(0, 0), 5)
    source = Point(10, 0)

    results = manager.tangent_points_on_circle(
        source,
        circle
    )

    assert len(results) == 2

    for result in results:
        # Точка должна лежать на окружности.
        distance = math.hypot(
            result.x - circle.center.x,
            result.y - circle.center.y
        )

        assert math.isclose(
            distance,
            circle.radius,
            abs_tol=1e-7
        )

        # Радиус должен быть перпендикулярен касательной.
        radius_x = result.x - circle.center.x
        radius_y = result.y - circle.center.y

        tangent_x = source.x - result.x
        tangent_y = source.y - result.y

        dot_product = (
            radius_x * tangent_x
            + radius_y * tangent_y
        )

        assert abs(dot_product) < 1e-7


def test_point_inside_circle():
    manager = ObjectSnapManager()

    circle = Circle(Point(0, 0), 5)
    source = Point(2, 0)

    results = manager.tangent_points_on_circle(
        source,
        circle
    )

    assert results == []


def test_point_on_circle():
    manager = ObjectSnapManager()

    circle = Circle(Point(0, 0), 5)
    source = Point(5, 0)

    results = manager.tangent_points_on_circle(
        source,
        circle
    )

    assert len(results) == 1

    assert math.isclose(
        results[0].x,
        5.0,
        abs_tol=1e-7
    )

    assert math.isclose(
        results[0].y,
        0.0,
        abs_tol=1e-7
    )


def test_tangent_points_are_symmetric():
    manager = ObjectSnapManager()

    circle = Circle(Point(0, 0), 5)
    source = Point(10, 0)

    results = manager.tangent_points_on_circle(
        source,
        circle
    )

    assert math.isclose(
        results[0].x,
        results[1].x,
        abs_tol=1e-7
    )

    assert math.isclose(
        results[0].y,
        -results[1].y,
        abs_tol=1e-7
    )


if __name__ == "__main__":
    test_two_tangent_points()
    print("Тест двух касательных пройден!")

    test_point_inside_circle()
    print("Тест точки внутри окружности пройден!")

    test_point_on_circle()
    print("Тест точки на окружности пройден!")

    test_tangent_points_are_symmetric()
    print("Тест симметрии точек касания пройден!")

    print("\nВсе тесты касательных к окружности пройдены!")
