
import math

from geometry.point import Point
from geometry.spline import Spline
from geometry.object_snap import ObjectSnapManager


def test_perpendicular_point_on_spline():
    manager = ObjectSnapManager()

    spline = Spline([
        Point(0, 0),
        Point(10, 10),
        Point(20, 0),
        Point(30, 10)
    ])

    source = Point(15, 15)

    result = manager.perpendicular_point_on_segments(
        source,
        spline
    )

    assert result is not None

    # Найденная точка должна находиться
    # на одном из аппроксимированных сегментов сплайна.
    segments = spline.get_intersection_segments()

    is_on_spline = False

    for start, end in segments:
        projection = manager.project_point_on_segment(
            result,
            start,
            end
        )

        distance = math.hypot(
            result.x - projection.x,
            result.y - projection.y
        )

        if distance < 1e-7:
            is_on_spline = True
            break

    assert is_on_spline


def test_perpendicular_point_on_spline_is_nearest():
    manager = ObjectSnapManager()

    spline = Spline([
        Point(0, 0),
        Point(10, 10),
        Point(20, 0)
    ])

    source = Point(10, 15)

    result = manager.perpendicular_point_on_segments(
        source,
        spline
    )

    assert result is not None

    # Результат не должен быть дальше любой другой
    # проекции на аппроксимированный контур.
    result_distance = math.hypot(
        source.x - result.x,
        source.y - result.y
    )

    for start, end in spline.get_intersection_segments():
        projection = manager.project_point_on_segment(
            source,
            start,
            end
        )

        projection_distance = math.hypot(
            source.x - projection.x,
            source.y - projection.y
        )

        assert result_distance <= projection_distance + 1e-7


if __name__ == "__main__":
    test_perpendicular_point_on_spline()
    print("Тест перпендикуляра к сплайну пройден!")

    test_perpendicular_point_on_spline_is_nearest()
    print("Тест ближайшей точки на сплайне пройден!")

    print("\nВсе тесты перпендикуляра к сплайну пройдены!")

