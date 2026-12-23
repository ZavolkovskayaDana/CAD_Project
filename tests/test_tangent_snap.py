
import math

from geometry.point import Point
from geometry.circle import Circle
from geometry.arc import Arc
from geometry.ellipse import Ellipse
from geometry.spline import Spline
from geometry.object_snap import ObjectSnapManager


def world_to_screen(point):
    """Преобразует мировые координаты в экранные."""
    return point.x * 10, point.y * 10


def test_find_tangent_snap_circle():
    manager = ObjectSnapManager()

    circle = Circle(
        center=Point(0, 0),
        radius=5
    )

    source = Point(10, 0)

    candidates = manager.tangent_points_on_circle(
        source,
        circle
    )

    candidate = candidates[0]
    mouse_x, mouse_y = world_to_screen(candidate)

    result = manager.find_tangent_snap(
        source,
        [circle],
        mouse_x,
        mouse_y,
        world_to_screen
    )

    assert result is not None
    assert result["type"] == "tangent"
    assert result["primitive"] is circle

    print("Окружность:", result["point"])


def test_find_tangent_snap_arc():
    manager = ObjectSnapManager()

    arc = Arc(
        center=Point(0, 0),
        radius=5,
        start_angle=0,
        end_angle=math.pi
    )

    source = Point(10, 0)

    candidates = manager.tangent_points_on_arc(
        source,
        arc
    )

    assert candidates

    candidate = candidates[0]
    mouse_x, mouse_y = world_to_screen(candidate)

    result = manager.find_tangent_snap(
        source,
        [arc],
        mouse_x,
        mouse_y,
        world_to_screen
    )

    assert result is not None
    assert result["type"] == "tangent"
    assert result["primitive"] is arc

    print("Дуга:", result["point"])


def test_find_tangent_snap_ellipse():
    manager = ObjectSnapManager()

    ellipse = Ellipse(
        center=Point(0, 0),
        axis_x_point=Point(10, 0),
        axis_y_point=Point(0, 5)
    )

    source = Point(20, 0)

    candidates = manager.tangent_points_on_ellipse(
        source,
        ellipse
    )

    candidate = candidates[0]
    mouse_x, mouse_y = world_to_screen(candidate)

    result = manager.find_tangent_snap(
        source,
        [ellipse],
        mouse_x,
        mouse_y,
        world_to_screen
    )

    assert result is not None
    assert result["type"] == "tangent"
    assert result["primitive"] is ellipse

    print("Эллипс:", result["point"])


def test_find_tangent_snap_spline():
    manager = ObjectSnapManager()

    spline = Spline([
        Point(-5, 0),
        Point(0, 5),
        Point(5, 0),
        Point(10, 5)
    ])

    source = Point(5, 10)

    candidates = manager.tangent_points_on_spline(
        source,
        spline
    )

    assert candidates

    candidate = candidates[0]
    mouse_x, mouse_y = world_to_screen(candidate)

    result = manager.find_tangent_snap(
        source,
        [spline],
        mouse_x,
        mouse_y,
        world_to_screen
    )

    assert result is not None
    assert result["type"] == "tangent"
    assert result["primitive"] is spline

    print("Сплайн:", result["point"])


def test_exclude_source_primitive():
    manager = ObjectSnapManager()

    circle = Circle(
        center=Point(0, 0),
        radius=5
    )

    result = manager.find_tangent_snap(
        Point(10, 0),
        [circle],
        100,
        0,
        world_to_screen,
        source_primitive=circle
    )

    assert result is None

    print("Исключение исходного примитива проверено.")


def test_no_tangent_snap_for_empty_list():
    manager = ObjectSnapManager()

    result = manager.find_tangent_snap(
        Point(10, 0),
        [],
        100,
        0,
        world_to_screen
    )

    assert result is None

    print("Проверка пустого списка пройдена.")


def test_tangent_snap_radius():
    manager = ObjectSnapManager()

    circle = Circle(
        center=Point(0, 0),
        radius=5
    )

    source = Point(10, 0)

    candidates = manager.tangent_points_on_circle(
        source,
        circle
    )

    candidate = candidates[0]
    screen_x, screen_y = world_to_screen(candidate)

    # Курсор находится непосредственно над точкой касания.
    result = manager.find_tangent_snap(
        source,
        [circle],
        screen_x,
        screen_y,
        world_to_screen
    )

    assert result is not None
    assert result["type"] == "tangent"
    assert math.isclose(result["distance"], 0.0, abs_tol=1e-9)

    # Курсор находится за пределами радиуса захвата.
    result = manager.find_tangent_snap(
        source,
        [circle],
        screen_x + manager.snap_radius + 5,
        screen_y,
        world_to_screen
    )

    assert result is None

    print("Проверка радиуса захвата пройдена!")


if __name__ == "__main__":
    test_find_tangent_snap_circle()
    test_find_tangent_snap_arc()
    test_find_tangent_snap_ellipse()
    test_find_tangent_snap_spline()
    test_exclude_source_primitive()
    test_no_tangent_snap_for_empty_list()
    test_tangent_snap_radius()

    print("\nВсе тесты общего поиска касательной привязки пройдены!")
