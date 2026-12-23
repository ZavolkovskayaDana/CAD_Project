
import math

from geometry.point import Point
from geometry.spline import Spline
from geometry.object_snap import ObjectSnapManager


def test_tangent_points_on_spline():
    manager = ObjectSnapManager()

    spline = Spline([
        Point(-5, 0),
        Point(0, 5),
        Point(5, 0),
        Point(10, 5)
    ])

    source = Point(5, 10)

    results = manager.tangent_points_on_spline(
        source,
        spline
    )

    print("Найдено точек касания:", len(results))

    # Получаем точную аппроксимацию сплайна для проверки.
    curve_points = spline.get_curve_points(
        segments_per_curve=1000
    )

    for result in results:
        print("Точка касания:", result)

        min_distance = float("inf")

        # Проверяем расстояние до каждого участка сплайна.
        for i in range(len(curve_points) - 1):
            projection = manager.project_point_on_segment(
                result,
                curve_points[i],
                curve_points[i + 1]
            )

            distance = math.hypot(
                result.x - projection.x,
                result.y - projection.y
            )

            min_distance = min(min_distance, distance)

        assert min_distance < 0.01, (
            f"Точка {result} не принадлежит сплайну. "
            f"Расстояние: {min_distance}"
        )

        # Проверяем, что исходная точка лежит на касательной.
        # Используем небольшую окрестность найденной точки.
        nearest_index = min(
            range(len(curve_points)),
            key=lambda index: math.hypot(
                curve_points[index].x - result.x,
                curve_points[index].y - result.y
            )
        )

        left_index = max(0, nearest_index - 1)
        right_index = min(
            len(curve_points) - 1,
            nearest_index + 1
        )

        tangent_x = (
            curve_points[right_index].x
            - curve_points[left_index].x
        )

        tangent_y = (
            curve_points[right_index].y
            - curve_points[left_index].y
        )

        vector_x = source.x - result.x
        vector_y = source.y - result.y

        cross_product = (
            vector_x * tangent_y
            - vector_y * tangent_x
        )

        assert abs(cross_product) < 0.1, (
            f"Касательная в точке {result} "
            f"не проходит через исходную точку"
        )


def test_straight_spline_no_tangent():
    manager = ObjectSnapManager()

    spline = Spline([
        Point(0, 0),
        Point(5, 0)
    ])

    source = Point(2, 5)

    results = manager.tangent_points_on_spline(
        source,
        spline
    )

    assert results == []

    print("Прямолинейный сплайн: касательные не найдены.")


def test_find_tangent_snap_spline():
    manager = ObjectSnapManager()

    spline = Spline([
        Point(-5, 0),
        Point(0, 5),
        Point(5, 0),
        Point(10, 5)
    ])

    source = Point(5, 10)

    result = manager.find_tangent_snap(
        source,
        [spline]
    )

    assert result is not None
    assert result["type"] == "tangent"
    assert result["primitive"] is spline

    print("Сплайн:", result["point"])
    


if __name__ == "__main__":
    test_tangent_points_on_spline()
    test_straight_spline_no_tangent()
    test_find_tangent_snap_spline()
    
    print("\nТесты касательных к сплайну завершены!")
