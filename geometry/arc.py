
import math

from geometry.point import Point
from geometry.base_primitive import GeometryPrimitive
import math

from geometry.curve_approximation import (
    approximate_curve,
    points_to_segments
)

class Arc(GeometryPrimitive):
    """Представляет дугу окружности."""

    def __init__(
        self,
        center,
        radius,
        start_angle,
        end_angle,
        clockwise=False,
        style_id=GeometryPrimitive.DEFAULT_STYLE_ID
    ):
        super().__init__(style_id)

        if not isinstance(center, Point):
            raise TypeError("Центр дуги должен быть объектом Point")

        if radius <= 0:
            raise ValueError("Радиус дуги должен быть положительным")

        if not math.isfinite(radius):
            raise ValueError("Радиус дуги должен быть конечным числом")

        if not math.isfinite(start_angle) or not math.isfinite(end_angle):
            raise ValueError("Углы дуги должны быть конечными числами")

        if start_angle % (2 * math.pi) == end_angle % (2 * math.pi):
            raise ValueError("Начальный и конечный углы не должны совпадать")

        self.center = center
        self.radius = radius
        self.start_angle = start_angle
        self.end_angle = end_angle
        self.clockwise = clockwise

    @property
    def sweep_angle(self):
        """Возвращает величину угла дуги в радианах."""

        if self.clockwise:
            return (self.start_angle - self.end_angle) % (2 * math.pi)

        return (self.end_angle - self.start_angle) % (2 * math.pi)

    @property
    def start_point(self):
        """Возвращает начальную точку дуги."""

        return Point(
            self.center.x + self.radius * math.cos(self.start_angle),
            self.center.y + self.radius * math.sin(self.start_angle)
        )

    @property
    def end_point(self):
        """Возвращает конечную точку дуги."""

        return Point(
            self.center.x + self.radius * math.cos(self.end_angle),
            self.center.y + self.radius * math.sin(self.end_angle)
        )

    @classmethod
    def from_three_points(cls, start, middle, end, style_id=None):
        """
        Создаёт дугу по трём точкам:
        начальной, промежуточной и конечной.
        """

        for point in (start, middle, end):
            if not isinstance(point, Point):
                raise TypeError("Все точки дуги должны быть объектами Point")

        x1, y1 = start.x, start.y
        x2, y2 = middle.x, middle.y
        x3, y3 = end.x, end.y

        determinant = 2 * (
            x1 * (y2 - y3)
            + x2 * (y3 - y1)
            + x3 * (y1 - y2)
        )

        if abs(determinant) < 1e-10:
            raise ValueError("Три точки не должны лежать на одной прямой")

        center_x = (
            (x1 ** 2 + y1 ** 2) * (y2 - y3)
            + (x2 ** 2 + y2 ** 2) * (y3 - y1)
            + (x3 ** 2 + y3 ** 2) * (y1 - y2)
        ) / determinant

        center_y = (
            (x1 ** 2 + y1 ** 2) * (x3 - x2)
            + (x2 ** 2 + y2 ** 2) * (x1 - x3)
            + (x3 ** 2 + y3 ** 2) * (x2 - x1)
        ) / determinant

        center = Point(center_x, center_y)

        radius = math.hypot(x1 - center_x, y1 - center_y)

        start_angle = math.atan2(y1 - center_y, x1 - center_x)
        middle_angle = math.atan2(y2 - center_y, x2 - center_x)
        end_angle = math.atan2(y3 - center_y, x3 - center_x)

        ccw_to_end = (end_angle - start_angle) % (2 * math.pi)
        ccw_to_middle = (middle_angle - start_angle) % (2 * math.pi)

        # Выбираем направление, при котором дуга проходит
        # через промежуточную точку.
        clockwise = ccw_to_middle > ccw_to_end

        if style_id is None:
            return cls(center, radius, start_angle, end_angle, clockwise)

        return cls(
            center,
            radius,
            start_angle,
            end_angle,
            clockwise,
            style_id
        )

    def get_control_points(self):
        """Возвращает контрольные точки для перемещения дуги."""

        return [self.center]

    def get_snap_points(self):
        """Возвращает характерные точки для объектных привязок."""

        middle_angle = (
            self.start_angle - self.sweep_angle / 2
            if self.clockwise
            else self.start_angle + self.sweep_angle / 2
        )

        middle_point = Point(
            self.center.x + self.radius * math.cos(middle_angle),
            self.center.y + self.radius * math.sin(middle_angle)
        )

        return [
            ("endpoint", self.start_point),
            ("endpoint", self.end_point),
            ("midpoint", middle_point),
            ("center", self.center)
        ]

    def contains(self, point, tolerance=5.0):
        """Проверяет попадание точки на контур дуги."""

        if not isinstance(point, Point):
            return False

        distance = math.hypot(
            point.x - self.center.x,
            point.y - self.center.y
        )

        # Сначала проверяем расстояние до окружности,
        # на которой расположена дуга.
        if abs(distance - self.radius) >= tolerance:
            return False

        if distance == 0:
            return False

        point_angle = math.atan2(
            point.y - self.center.y,
            point.x - self.center.x
        )

        if self.clockwise:
            angle_offset = (
                self.start_angle - point_angle
            ) % (2 * math.pi)
        else:
            angle_offset = (
                point_angle - self.start_angle
            ) % (2 * math.pi)

        # Переводим линейный допуск в угловой.
        angle_tolerance = min(tolerance / self.radius, math.pi)

        return angle_offset <= self.sweep_angle + angle_tolerance

    def __repr__(self):
        return (
            f"Arc(center={self.center}, "
            f"radius={self.radius}, "
            f"start_angle={self.start_angle}, "
            f"end_angle={self.end_angle}, "
            f"clockwise={self.clockwise}, "
            f"style_id={self.style_id})"
        )
    def get_intersection_segments(self, tolerance=0.5):
        """Возвращает аппроксимированные сегменты дуги."""

        def arc_point(t):
            angle = (
                self.start_angle
                + self.sweep_angle * t
            )

            return Point(
                self.center.x + self.radius * math.cos(angle),
                self.center.y + self.radius * math.sin(angle)
            )

        points = approximate_curve(
            arc_point,
            0.0,
            1.0,
            tolerance=tolerance
        )

        # Дуга не замыкается.
        return points_to_segments(points, closed=False)