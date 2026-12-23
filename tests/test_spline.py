import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from geometry.point import Point
from geometry.spline import Spline


def test_spline_creation():
    """Проверяет создание сплайна."""

    spline = Spline([
        Point(0, 0),
        Point(5, 10),
        Point(10, 0)
    ])

    assert len(spline.control_points) == 3
    assert spline.style_id == Spline.DEFAULT_STYLE_ID


def test_get_control_points():
    """Проверяет получение контрольных точек."""

    spline = Spline([
        Point(0, 0),
        Point(5, 10),
        Point(10, 0)
    ])

    points = spline.get_control_points()

    assert len(points) == 3
    assert points[0].x == 0
    assert points[1].y == 10


def test_get_curve_points():
    """Проверяет вычисление точек кривой."""

    spline = Spline([
        Point(0, 0),
        Point(5, 10),
        Point(10, 0)
    ])

    curve = spline.get_curve_points()

    assert len(curve) == 41

    # Кривая начинается и заканчивается
    # в первой и последней контрольных точках.
    assert curve[0].x == 0
    assert curve[0].y == 0

    assert curve[-1].x == 10
    assert curve[-1].y == 0

    # Кривая проходит через среднюю контрольную точку.
    assert any(
        point.x == 5 and point.y == 10
        for point in curve
    )


def test_get_curve_points_custom_segments():
    """Проверяет настройку количества сегментов."""

    spline = Spline([
        Point(0, 0),
        Point(5, 10),
        Point(10, 0)
    ])

    curve = spline.get_curve_points(10)

    assert len(curve) == 21


def test_snap_points():
    """Проверяет объектные точки привязки."""

    spline = Spline([
        Point(0, 0),
        Point(5, 10),
        Point(10, 0)
    ])

    snap_points = spline.get_snap_points()

    assert len(snap_points) == 4

    assert snap_points[0][0] == "endpoint"
    assert snap_points[1][0] == "endpoint"
    assert snap_points[2][0] == "control_point"
    assert snap_points[3][0] == "midpoint"


def test_contains():
    """Проверяет попадание точки на кривую."""

    spline = Spline([
        Point(0, 0),
        Point(5, 10),
        Point(10, 0)
    ])

    assert spline.contains(Point(0, 0))
    assert spline.contains(Point(5, 10))
    assert not spline.contains(Point(5, 20))


def test_add_control_point():
    """Проверяет добавление контрольной точки."""

    spline = Spline([
        Point(0, 0),
        Point(10, 0)
    ])

    spline.add_control_point(Point(5, 5))

    assert len(spline.control_points) == 3
    assert spline.control_points[-1].x == 5


def test_add_control_point_at_index():
    """Проверяет вставку контрольной точки по индексу."""

    spline = Spline([
        Point(0, 0),
        Point(10, 0)
    ])

    spline.add_control_point(Point(5, 5), index=1)

    assert len(spline.control_points) == 3
    assert spline.control_points[1].x == 5


def test_remove_control_point():
    """Проверяет удаление контрольной точки."""

    spline = Spline([
        Point(0, 0),
        Point(5, 10),
        Point(10, 0)
    ])

    removed = spline.remove_control_point(1)

    assert removed.x == 5
    assert len(spline.control_points) == 2


def test_move_control_point():
    """Проверяет перемещение отдельной контрольной точки."""

    spline = Spline([
        Point(0, 0),
        Point(5, 10),
        Point(10, 0)
    ])

    spline.move_control_point(1, 2, 3)

    assert spline.control_points[1].x == 7
    assert spline.control_points[1].y == 13


def test_move():
    """Проверяет перемещение всего сплайна."""

    spline = Spline([
        Point(0, 0),
        Point(5, 10),
        Point(10, 0)
    ])

    spline.move(2, 3)

    assert spline.control_points[0].x == 2
    assert spline.control_points[0].y == 3

    assert spline.control_points[1].x == 7
    assert spline.control_points[1].y == 13

    assert spline.control_points[2].x == 12
    assert spline.control_points[2].y == 3


def test_invalid_creation():
    """Проверяет некорректное создание сплайна."""

    try:
        Spline([Point(0, 0)])
        assert False
    except ValueError:
        pass

    try:
        Spline([Point(0, 0), "invalid"])
        assert False
    except TypeError:
        pass


def test_remove_last_allowed_point():
    """Проверяет запрет удаления, если останется меньше двух точек."""

    spline = Spline([
        Point(0, 0),
        Point(10, 0)
    ])

    try:
        spline.remove_control_point(0)
        assert False
    except ValueError:
        pass


if __name__ == "__main__":
    test_spline_creation()
    test_get_control_points()
    test_get_curve_points()
    test_get_curve_points_custom_segments()
    test_snap_points()
    test_contains()
    test_add_control_point()
    test_add_control_point_at_index()
    test_remove_control_point()
    test_move_control_point()
    test_move()
    test_invalid_creation()
    test_remove_last_allowed_point()

    print("Все тесты Spline успешно пройдены!")
