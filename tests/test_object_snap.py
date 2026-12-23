
from geometry.point import Point
from geometry.segment import Segment
from geometry.circle import Circle
from geometry.object_snap import ObjectSnapManager


def test_endpoint_snap():
    segment = Segment(
        Point(0, 0),
        Point(100, 0)
    )

    manager = ObjectSnapManager()

    result = manager.find_snap(
        [segment],
        0,
        0,
        lambda point: (point.x, point.y)
    )

    assert result is not None
    assert result["type"] == "endpoint"
    assert result["point"] == segment.start


def test_midpoint_snap():
    segment = Segment(
        Point(0, 0),
        Point(100, 0)
    )

    manager = ObjectSnapManager()

    result = manager.find_snap(
        [segment],
        50,
        0,
        lambda point: (point.x, point.y)
    )

    assert result is not None
    assert result["type"] == "midpoint"
    assert result["point"].x == 50


def test_center_snap():
    circle = Circle(
        center=Point(50, 50),
        radius=20
    )

    manager = ObjectSnapManager()

    result = manager.find_snap(
        [circle],
        50,
        50,
        lambda point: (point.x, point.y)
    )

    assert result is not None
    assert result["type"] == "center"


def test_no_snap_outside_radius():
    segment = Segment(
        Point(0, 0),
        Point(100, 0)
    )

    manager = ObjectSnapManager(snap_radius=10)

    result = manager.find_snap(
        [segment],
        50,
        20,
        lambda point: (point.x, point.y)
    )

    assert result is None


if __name__ == "__main__":
    test_endpoint_snap()
    test_midpoint_snap()
    test_center_snap()
    test_no_snap_outside_radius()

    print("Все тесты объектных привязок пройдены!")
