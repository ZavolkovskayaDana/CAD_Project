
import math

from geometry.point import Point
from geometry.ellipse import Ellipse
from geometry.object_snap import ObjectSnapManager


def test_two_tangent_points():
    manager = ObjectSnapManager()

    ellipse = Ellipse(
        center=Point(0, 0),
        axis_x_point=Point(10, 0),
        axis_y_point=Point(0, 5)
    )

    source = Point(20, 0)

    results = manager.tangent_points_on_ellipse(source, ellipse)

    assert len(results) == 2

    for result in results:
        # Проверяем принадлежность эллипсу.
        value = (
            (result.x / ellipse.radius_x) ** 2
            + (result.y / ellipse.radius_y) ** 2
        )

        assert math.isclose(value, 1.0, abs_tol=1e-7)

        # Проверяем перпендикулярность радиуса касательной.
       
        # Проверяем, что исходная точка лежит
        # на касательной в точке касания.
        normal_x = (
            (result.x - ellipse.center.x)
            / ellipse.radius_x ** 2
        )
        normal_y = (
            (result.y - ellipse.center.y)
            / ellipse.radius_y ** 2
        )

        vector_x = source.x - result.x
        vector_y = source.y - result.y

        dot_product = (
            vector_x * normal_x
            + vector_y * normal_y
        )

        assert math.isclose(dot_product, 0.0, abs_tol=1e-7)


def test_no_tangent_points_from_inside():
    manager = ObjectSnapManager()

    ellipse = Ellipse(
        center=Point(0, 0),
        axis_x_point=Point(10, 0),
        axis_y_point=Point(0, 5)
    )

    results = manager.tangent_points_on_ellipse(
        Point(2, 0),
        ellipse
    )

    assert results == []


def test_one_tangent_point_on_ellipse():
    manager = ObjectSnapManager()

    ellipse = Ellipse(
        center=Point(0, 0),
        axis_x_point=Point(10, 0),
        axis_y_point=Point(0, 5)
    )

    source = Point(10, 0)

    results = manager.tangent_points_on_ellipse(source, ellipse)

    assert len(results) == 1
    assert math.isclose(results[0].x, 10.0, abs_tol=1e-7)
    assert math.isclose(results[0].y, 0.0, abs_tol=1e-7)


if __name__ == "__main__":
    test_two_tangent_points()
    test_no_tangent_points_from_inside()
    test_one_tangent_point_on_ellipse()

    print("Все тесты касательных к эллипсу пройдены!")
