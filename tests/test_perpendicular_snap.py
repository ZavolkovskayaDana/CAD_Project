
from geometry.point import Point
from geometry.object_snap import ObjectSnapManager
import math


def test_projection_inside_segment():
    manager = ObjectSnapManager()

    point = Point(5, 5)
    start = Point(0, 0)
    end = Point(10, 0)

    result = manager.project_point_on_segment(
        point, start, end
    )

    assert math.isclose(result.x, 5.0, abs_tol=1e-7)
    assert math.isclose(result.y, 0.0, abs_tol=1e-7)


def test_projection_before_segment():
    manager = ObjectSnapManager()

    point = Point(-5, 3)
    start = Point(0, 0)
    end = Point(10, 0)

    result = manager.project_point_on_segment(
        point, start, end
    )

    assert math.isclose(result.x, 0.0, abs_tol=1e-7)
    assert math.isclose(result.y, 0.0, abs_tol=1e-7)


def test_projection_after_segment():
    manager = ObjectSnapManager()

    point = Point(15, 3)
    start = Point(0, 0)
    end = Point(10, 0)

    result = manager.project_point_on_segment(
        point, start, end
    )

    assert math.isclose(result.x, 10.0, abs_tol=1e-7)
    assert math.isclose(result.y, 0.0, abs_tol=1e-7)


def test_projection_on_degenerate_segment():
    manager = ObjectSnapManager()

    point = Point(5, 5)
    start = Point(2, 3)
    end = Point(2, 3)

    result = manager.project_point_on_segment(
        point, start, end
    )

    assert math.isclose(result.x, 2.0, abs_tol=1e-7)
    assert math.isclose(result.y, 3.0, abs_tol=1e-7)


if __name__ == "__main__":
    test_projection_inside_segment()
    print("Тест проекции внутри отрезка пройден!")

    test_projection_before_segment()
    print("Тест проекции перед отрезком пройден!")

    test_projection_after_segment()
    print("Тест проекции за отрезком пройден!")

    test_projection_on_degenerate_segment()
    print("Тест проекции на вырожденный отрезок пройден!")

    print("\nВсе тесты перпендикулярной привязки пройдены успешно!")
