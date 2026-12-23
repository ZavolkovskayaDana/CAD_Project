
from geometry.point import Point
from geometry.segment import Segment
from geometry.rectangle import Rectangle
from geometry.polygon import Polygon


def test_segment():
    segment = Segment(Point(0, 0), Point(10, 10))

    result = segment.get_intersection_segments()

    assert len(result) == 1
    assert result[0][0] == segment.start
    assert result[0][1] == segment.end


def test_rectangle():
    rectangle = Rectangle(
        Point(0, 0),
        Point(10, 5)
    )

    result = rectangle.get_intersection_segments()

    assert len(result) == 4


def test_rectangle_chamfer():
    rectangle = Rectangle(
        Point(0, 0),
        Point(10, 5),
        chamfer=1
    )

    result = rectangle.get_intersection_segments()

    assert len(result) == len(rectangle.get_outline_points())


def test_polygon():
    polygon = Polygon(
        center=Point(0, 0),
        radius=10,
        sides=5
    )

    result = polygon.get_intersection_segments()

    assert len(result) == 5


if __name__ == "__main__":
    test_segment()
    test_rectangle()
    test_rectangle_chamfer()
    test_polygon()

    print("Все тесты успешно пройдены!")
