
import math

from geometry.point import Point
from geometry.base_primitive import GeometryPrimitive
import math

from geometry.curve_approximation import (
    approximate_curve,
    points_to_segments
)

class Ellipse(GeometryPrimitive):
    """Представляет эллипс с осями, параллельными координатным."""

    def __init__(
        self,
        center,
        axis_x_point,
        axis_y_point,
        style_id=GeometryPrimitive.DEFAULT_STYLE_ID
    ):
        super().__init__(style_id)

        if not isinstance(center, Point):
            raise TypeError("Центр эллипса должен быть объектом Point")

        if not isinstance(axis_x_point, Point):
            raise TypeError("Точка оси X должна быть объектом Point")

        if not isinstance(axis_y_point, Point):
            raise TypeError("Точка оси Y должна быть объектом Point")

        # Проверяем, что точки действительно лежат на соответствующих осях.
        if not math.isclose(axis_x_point.y, center.y):
            raise ValueError("Точка горизонтальной полуоси должна лежать на оси X")

        if not math.isclose(axis_y_point.x, center.x):
            raise ValueError("Точка вертикальной полуоси должна лежать на оси Y")

        radius_x = abs(axis_x_point.x - center.x)
        radius_y = abs(axis_y_point.y - center.y)

        if radius_x <= 0 or radius_y <= 0:
            raise ValueError("Полуоси эллипса должны быть положительными")

        self.center = center
        self.radius_x = radius_x
        self.radius_y = radius_y

    @property
    def width(self):
        """Возвращает полную длину горизонтальной оси."""

        return self.radius_x * 2

    @property
    def height(self):
        """Возвращает полную длину вертикальной оси."""

        return self.radius_y * 2

    def get_control_points(self):
        """Возвращает контрольные точки эллипса для перемещения."""

        return [self.center]

    def get_snap_points(self):
        """Возвращает характерные точки для объектных привязок."""

        return [
            ("center", self.center),
            ("quadrant", Point(
                self.center.x + self.radius_x,
                self.center.y
            )),
            ("quadrant", Point(
                self.center.x - self.radius_x,
                self.center.y
            )),
            ("quadrant", Point(
                self.center.x,
                self.center.y + self.radius_y
            )),
            ("quadrant", Point(
                self.center.x,
                self.center.y - self.radius_y
            ))
        ]

    def contains(self, point, tolerance=5.0):
        """Проверяет попадание точки на контур эллипса."""

        if not isinstance(point, Point):
            return False

        dx = point.x - self.center.x
        dy = point.y - self.center.y

        # Центр не является точкой контура.
        if dx == 0 and dy == 0:
            return False

        # Определяем угол направления от центра к проверяемой точке.
        angle = math.atan2(dy, dx)

        # Вычисляем расстояние от центра до контура эллипса
        # в направлении проверяемой точки.
        cos_angle = math.cos(angle)
        sin_angle = math.sin(angle)

        boundary_distance = 1 / math.sqrt(
            (cos_angle ** 2) / (self.radius_x ** 2)
            + (sin_angle ** 2) / (self.radius_y ** 2)
        )

        point_distance = math.hypot(dx, dy)

        return abs(point_distance - boundary_distance) < tolerance

    def __repr__(self):
        return (
            f"Ellipse(center={self.center}, "
            f"radius_x={self.radius_x}, "
            f"radius_y={self.radius_y}, "
            f"style_id={self.style_id})"
        )
        
    def get_intersection_segments(self, tolerance=0.5):
        """Возвращает аппроксимированные сегменты эллипса."""

        def ellipse_point(angle):
            return Point(
                self.center.x + self.radius_x * math.cos(angle),
                self.center.y + self.radius_y * math.sin(angle)
            )

        points = approximate_curve(
            ellipse_point,
            0.0,
            2 * math.pi,
            tolerance=tolerance
        )

        # Эллипс — замкнутая кривая.
        return points_to_segments(points, closed=True)
