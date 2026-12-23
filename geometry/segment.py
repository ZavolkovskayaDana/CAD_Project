
import math

from geometry.point import Point
from geometry.base_primitive import GeometryPrimitive


class Segment(GeometryPrimitive):
    """Представляет отрезок между двумя точками."""

    DEFAULT_STYLE_ID = "continuous_main"

    def __init__(
        self,
        start,
        end,
        input_angle=None,
        input_angle_degrees=None,
        style_id=DEFAULT_STYLE_ID,
    ):
        if not isinstance(start, Point):
            raise TypeError("Начало отрезка должно быть объектом Point")

        if not isinstance(end, Point):
            raise TypeError("Конец отрезка должно быть объектом Point")

        # Инициализация базового класса.
        super().__init__(style_id)

        self.start = start
        self.end = end

        # Исходный угол, введённый пользователем.
        # None означает, что отрезок задан не полярным углом.
        self.input_angle = input_angle
        self.input_angle_degrees = input_angle_degrees

    @property
    def length(self):
        """Возвращает длину отрезка."""

        dx = self.end.x - self.start.x
        dy = self.end.y - self.start.y

        return math.hypot(dx, dy)

    @property
    def angle(self):
        """
        Возвращает геометрический угол направления отрезка
        в радианах в диапазоне [-pi, pi].
        """

        dx = self.end.x - self.start.x
        dy = self.end.y - self.start.y

        return math.atan2(dy, dx)

    def get_control_points(self):
        """Возвращает контрольные точки отрезка."""

        return [self.start, self.end]

    def get_snap_points(self):
        """Возвращает точки привязки отрезка."""

        midpoint = Point(
            (self.start.x + self.end.x) / 2,
            (self.start.y + self.end.y) / 2
        )

        return [
            ("endpoint", self.start),
            ("endpoint", self.end),
            ("midpoint", midpoint)
        ]

    def contains(self, point, tolerance=5.0):
        """Проверяет расстояние от точки до отрезка."""

        if not isinstance(point, Point):
            raise TypeError("Проверяемая точка должна быть объектом Point")

        dx = self.end.x - self.start.x
        dy = self.end.y - self.start.y

        length_squared = dx * dx + dy * dy

        # Если отрезок вырожден в точку.
        if length_squared == 0:
            distance = math.hypot(
                point.x - self.start.x,
                point.y - self.start.y
            )

            return distance <= tolerance

        # Находим положение проекции точки на прямую.
        t = (
            (point.x - self.start.x) * dx
            + (point.y - self.start.y) * dy
        ) / length_squared

        # Ограничиваем проекцию пределами отрезка.
        t = max(0.0, min(1.0, t))

        # Координаты ближайшей точки на отрезке.
        nearest_x = self.start.x + t * dx
        nearest_y = self.start.y + t * dy

        # Расстояние от курсора до ближайшей точки.
        distance = math.hypot(
            point.x - nearest_x,
            point.y - nearest_y
        )

        return distance <= tolerance

    def __repr__(self):
        return (
            f"Segment(start={self.start}, end={self.end}, "
            f"input_angle={self.input_angle}, "
            f"input_angle_degrees={self.input_angle_degrees}, "
            f"style_id={self.style_id})"
        )
    def get_intersection_segments(self, tolerance=0.5):
        """Возвращает отрезок для поиска геометрических пересечений."""

        return [
            (self.start, self.end)
        ]
