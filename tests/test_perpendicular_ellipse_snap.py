
import math

from geometry.point import Point
from geometry.ellipse import Ellipse
from geometry.object_snap import ObjectSnapManager


def test_perpendicular_point_on_ellipse():
    manager = ObjectSnapManager()

    ellipse = Ellipse(
        center=Point(0, 0),
        axis_x_point=Point(10, 0),
        axis_y_point=Point(0, 5)
    )

    source = Point(15, 8)

    result = manager.perpendicular_point_on_ellipse(
        source, ellipse
    )

    # Проверяем, что точка принадлежит эллипсу.
    ellipse_value = (
        (result.x / ellipse.radius_x) ** 2
        + (result.y / ellipse.radius_y) ** 2
    )

    assert math.isclose(
        ellipse_value,
        1.0,
        abs_tol=1e-6
    )

    # Проверяем перпендикулярность отрезка
    # касательной в найденной точке.
    tangent_x = (
        -ellipse.radius_x * math.sin(
            math.atan2(
                result.y / ellipse.radius_y,
                result.x / ellipse.radius_x
            )
        )
    )

    tangent_y = (
        ellipse.radius_y * math.cos(
            math.atan2(
                result.y / ellipse.radius_y,
                result.x / ellipse.radius_x
            )
        )
    )

    vector_x = source.x - result.x
    vector_y = source.y - result.y

    dot_product = (
        vector_x * tangent_x
        + vector_y * tangent_y
    )

    assert abs(dot_product) < 1e-5


def test_ellipse_center():
    manager = ObjectSnapManager()

    ellipse = Ellipse(
        center=Point(0, 0),
        axis_x_point=Point(10, 0),
        axis_y_point=Point(0, 5)
    )

    source = Point(0, 0)

    result = manager.perpendicular_point_on_ellipse(
        source, ellipse
    )

    assert result is not None

    # Из центра эллипса ближайшие точки лежат
    # на короткой полуоси.
    assert math.isclose(result.x, 0.0, abs_tol=1e-5)
    assert math.isclose(abs(result.y), 5.0, abs_tol=1e-5)


if __name__ == "__main__":
    test_perpendicular_point_on_ellipse()
    print("Тест перпендикуляра к эллипсу пройден!")

    test_ellipse_center()
    print("Тест точки из центра эллипса пройден!")

    print("\nВсе тесты перпендикуляра к эллипсу пройдены!")
