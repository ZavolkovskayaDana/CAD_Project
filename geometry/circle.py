
import math

from geometry.point import Point
from geometry.base_primitive import GeometryPrimitive
from geometry.curve_approximation import (
    approximate_curve,
    points_to_segments
)

class Circle(GeometryPrimitive):
    """Представляет окружность."""

    def __init__(self, center, radius, style_id=GeometryPrimitive.DEFAULT_STYLE_ID):
        super().__init__(style_id)

        if not isinstance(center, Point):
            raise TypeError("Центр окружности должен быть объектом Point")

        if radius <= 0:
            raise ValueError("Радиус окружности должен быть положительным")

        self.center = center
        self.radius = radius

    @property
    def diameter(self):
        """Возвращает диаметр окружности."""

        return self.radius * 2

    def get_control_points(self):
        """Возвращает контрольные точки окружности."""

        return [self.center]

    def get_snap_points(self):
        """Возвращает характерные точки для объектных привязок."""

        return [
            ("center", self.center),
            ("quadrant", Point(self.center.x + self.radius, self.center.y)),
            ("quadrant", Point(self.center.x, self.center.y + self.radius)),
            ("quadrant", Point(self.center.x - self.radius, self.center.y)),
            ("quadrant", Point(self.center.x, self.center.y - self.radius))
        ]

    def contains(self, point, tolerance=5.0):
        """Проверяет попадание точки на контур окружности."""

        distance = math.hypot(
            point.x - self.center.x,
            point.y - self.center.y
        )

        return abs(distance - self.radius) < tolerance

    def __repr__(self):
        return (
            f"Circle(center={self.center}, "
            f"radius={self.radius}, "
            f"style_id={self.style_id})"
        )
        
    def get_intersection_segments(self, tolerance=0.5):
        """Возвращает аппроксимированные сегменты окружности."""

        def circle_point(angle):
            return Point(
                self.center.x + self.radius * math.cos(angle),
                self.center.y + self.radius * math.sin(angle)
            )

        points = approximate_curve(
            circle_point,
            0,
            2 * math.pi,
            tolerance=tolerance
        )

        return points_to_segments(points, closed=True)
