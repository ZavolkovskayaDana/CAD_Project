
import math

from geometry.point import Point


def point_to_segment_distance(point, start, end):
    """Вычисляет минимальное расстояние от точки до отрезка."""

    dx = end.x - start.x
    dy = end.y - start.y

    length_squared = dx * dx + dy * dy

    if length_squared == 0:
        return math.hypot(
            point.x - start.x,
            point.y - start.y
        )

    t = (
        (point.x - start.x) * dx
        + (point.y - start.y) * dy
    ) / length_squared

    t = max(0.0, min(1.0, t))

    projection_x = start.x + t * dx
    projection_y = start.y + t * dy

    return math.hypot(
        point.x - projection_x,
        point.y - projection_y
    )


def approximate_curve(
    point_function,
    start_parameter,
    end_parameter,
    tolerance=0.5,
    max_depth=16
):
    """
    Адаптивно аппроксимирует кривую последовательностью точек.

    point_function — функция, которая получает параметр кривой
    и возвращает соответствующую Point.

    start_parameter — начало параметрического интервала.
    end_parameter — конец параметрического интервала.
    tolerance — допустимое отклонение от хорды.
    max_depth — максимальная глубина рекурсивного разбиения.

    Возвращает список точек кривой.
    """

    if tolerance <= 0:
        raise ValueError("tolerance должен быть положительным")

    if max_depth < 0:
        raise ValueError("max_depth не может быть отрицательным")

    start_point = point_function(start_parameter)
    end_point = point_function(end_parameter)

    if not isinstance(start_point, Point):
        raise TypeError("point_function должна возвращать Point")

    if not isinstance(end_point, Point):
        raise TypeError("point_function должна возвращать Point")

    def subdivide(t0, p0, t1, p1, depth):
        """Рекурсивно уточняет участок кривой."""

        middle_t = (t0 + t1) / 2
        middle_point = point_function(middle_t)

        if not isinstance(middle_point, Point):
            raise TypeError("point_function должна возвращать Point")

        deviation = point_to_segment_distance(
            middle_point,
            p0,
            p1
        )

        if deviation <= tolerance or depth >= max_depth:
            return [p0, p1]

        left_points = subdivide(
            t0,
            p0,
            middle_t,
            middle_point,
            depth + 1
        )

        right_points = subdivide(
            middle_t,
            middle_point,
            t1,
            p1,
            depth + 1
        )

        # Средняя точка уже присутствует в обеих частях.
        return left_points[:-1] + right_points

    return subdivide(
        start_parameter,
        start_point,
        end_parameter,
        end_point,
        0
    )


def points_to_segments(points, closed=False):
    """
    Преобразует последовательность точек в список отрезков.

    closed=True дополнительно соединяет последнюю точку с первой.
    """

    if len(points) < 2:
        return []

    segments = [
        (points[i], points[i + 1])
        for i in range(len(points) - 1)
    ]

    if closed and points[-1] != points[0]:
        segments.append((points[-1], points[0]))

    return segments
