
import math

from geometry.point import Point
from geometry.base_primitive import GeometryPrimitive


class Rectangle(GeometryPrimitive):
    """Представляет прямоугольник."""

    def __init__(
        self,
        first_point,
        second_point,
        chamfer=0.0,
        corner_radius=0.0,
        style_id=GeometryPrimitive.DEFAULT_STYLE_ID
    ):
        super().__init__(style_id)

        if not isinstance(first_point, Point):
            raise TypeError("Первая точка прямоугольника должна быть объектом Point")

        if not isinstance(second_point, Point):
            raise TypeError("Вторая точка прямоугольника должна быть объектом Point")

        if not math.isfinite(chamfer) or not math.isfinite(corner_radius):
            raise ValueError("Фаска и скругление должны быть конечными числами")

        if chamfer < 0 or corner_radius < 0:
            raise ValueError("Фаска и скругление не могут быть отрицательными")

        if chamfer > 0 and corner_radius > 0:
            raise ValueError("Нельзя одновременно задать фаску и скругление")

        left = min(first_point.x, second_point.x)
        right = max(first_point.x, second_point.x)
        bottom = min(first_point.y, second_point.y)
        top = max(first_point.y, second_point.y)

        if left == right or bottom == top:
            raise ValueError("Ширина и высота прямоугольника должны быть положительными")

        max_corner_size = min(right - left, top - bottom) / 2

        if chamfer > max_corner_size:
            raise ValueError("Фаска слишком велика для данного прямоугольника")

        if corner_radius > max_corner_size:
            raise ValueError("Радиус скругления слишком велик для данного прямоугольника")

        self.bottom_left = Point(left, bottom)
        self.top_right = Point(right, top)

        self.chamfer = chamfer
        self.corner_radius = corner_radius

    @property
    def width(self):
        """Возвращает ширину прямоугольника."""

        return self.top_right.x - self.bottom_left.x

    @property
    def height(self):
        """Возвращает высоту прямоугольника."""

        return self.top_right.y - self.bottom_left.y

    @property
    def center(self):
        """Возвращает центр прямоугольника."""

        return Point(
            (self.bottom_left.x + self.top_right.x) / 2,
            (self.bottom_left.y + self.top_right.y) / 2
        )

    @classmethod
    def from_point_size(
        cls,
        point,
        width,
        height,
        chamfer=0.0,
        corner_radius=0.0,
        style_id=GeometryPrimitive.DEFAULT_STYLE_ID
    ):
        """Создаёт прямоугольник по углу, ширине и высоте."""

        if not isinstance(point, Point):
            raise TypeError("Начальная точка должна быть объектом Point")

        if not math.isfinite(width) or not math.isfinite(height):
            raise ValueError("Ширина и высота должны быть конечными числами")

        if width <= 0 or height <= 0:
            raise ValueError("Ширина и высота должны быть положительными")

        opposite_point = Point(
            point.x + width,
            point.y + height
        )

        return cls(
            point,
            opposite_point,
            chamfer,
            corner_radius,
            style_id
        )

    @classmethod
    def from_center_size(
        cls,
        center,
        width,
        height,
        chamfer=0.0,
        corner_radius=0.0,
        style_id=GeometryPrimitive.DEFAULT_STYLE_ID
    ):
        """Создаёт прямоугольник по центру, ширине и высоте."""

        if not isinstance(center, Point):
            raise TypeError("Центр должен быть объектом Point")

        if not math.isfinite(width) or not math.isfinite(height):
            raise ValueError("Ширина и высота должны быть конечными числами")

        if width <= 0 or height <= 0:
            raise ValueError("Ширина и высота должны быть положительными")

        first_point = Point(
            center.x - width / 2,
            center.y - height / 2
        )

        second_point = Point(
            center.x + width / 2,
            center.y + height / 2
        )

        return cls(
            first_point,
            second_point,
            chamfer,
            corner_radius,
            style_id
        )

    def get_control_points(self):
        """Возвращает контрольные точки прямоугольника."""

        return [
            self.bottom_left,
            self.top_right
        ]

    def get_outline_points(self, arc_segments=8):
        """
        Возвращает точки контура прямоугольника.

        Для скруглённых углов дуги аппроксимируются
        последовательностью точек.
        """

        left = self.bottom_left.x
        right = self.top_right.x
        bottom = self.bottom_left.y
        top = self.top_right.y

        # Обычный прямоугольник.
        if self.chamfer == 0 and self.corner_radius == 0:
            return [
                Point(left, bottom),
                Point(right, bottom),
                Point(right, top),
                Point(left, top)
            ]

        # Прямоугольник с фасками.
        if self.chamfer > 0:
            c = self.chamfer

            return [
                Point(left + c, bottom),
                Point(right - c, bottom),
                Point(right, bottom + c),
                Point(right, top - c),
                Point(right - c, top),
                Point(left + c, top),
                Point(left, top - c),
                Point(left, bottom + c)
            ]

        # Прямоугольник со скруглёнными углами.
        r = self.corner_radius

        corners = [
            (left + r, bottom + r, -math.pi / 2, 0),
            (right - r, bottom + r, 0, math.pi / 2),
            (right - r, top - r, math.pi / 2, math.pi),
            (left + r, top - r, math.pi, 3 * math.pi / 2)
        ]

        points = []

        for center_x, center_y, start_angle, end_angle in corners:
            for i in range(arc_segments + 1):
                angle = start_angle + (
                    (end_angle - start_angle) * i / arc_segments
                )

                points.append(
                    Point(
                        center_x + r * math.cos(angle),
                        center_y + r * math.sin(angle)
                    )
                )

        return points

    def get_snap_points(self):
        """Возвращает характерные точки для объектных привязок."""

        left = self.bottom_left.x
        right = self.top_right.x
        bottom = self.bottom_left.y
        top = self.top_right.y

        return [
            ("corner", Point(left, bottom)),
            ("corner", Point(right, bottom)),
            ("corner", Point(right, top)),
            ("corner", Point(left, top)),
            ("midpoint", Point((left + right) / 2, bottom)),
            ("midpoint", Point(right, (bottom + top) / 2)),
            ("midpoint", Point((left + right) / 2, top)),
            ("midpoint", Point(left, (bottom + top) / 2)),
            ("center", self.center)
        ]

        
    def contains(self, point, tolerance=5.0):
        """Проверяет попадание точки на контур прямоугольника."""

        if not isinstance(point, Point):
            return False

        outline = self.get_outline_points()

        # Для обычного прямоугольника исключаем точки,
        # находящиеся строго внутри его границ.
        if self.chamfer == 0 and self.corner_radius == 0:
            left = self.bottom_left.x
            right = self.top_right.x
            bottom = self.bottom_left.y
            top = self.top_right.y

            if left < point.x < right and bottom < point.y < top:
                return False

        # Проверяем расстояние до каждого участка реального контура.
        for i in range(len(outline)):
            start = outline[i]
            end = outline[(i + 1) % len(outline)]

            dx = end.x - start.x
            dy = end.y - start.y

            length_squared = dx * dx + dy * dy

            if length_squared == 0:
                distance = math.hypot(
                    point.x - start.x,
                    point.y - start.y
                )
            else:
                t = (
                    (point.x - start.x) * dx
                    + (point.y - start.y) * dy
                ) / length_squared

                t = max(0.0, min(1.0, t))

                closest_x = start.x + t * dx
                closest_y = start.y + t * dy

                distance = math.hypot(
                    point.x - closest_x,
                    point.y - closest_y
                )

            if distance < tolerance:
                return True

        return False


    def __repr__(self):
        return (
            f"Rectangle(bottom_left={self.bottom_left}, "
            f"top_right={self.top_right}, "
            f"width={self.width}, "
            f"height={self.height}, "
            f"chamfer={self.chamfer}, "
            f"corner_radius={self.corner_radius}, "
            f"style_id={self.style_id})"
        )
        
    def get_intersection_segments(self, tolerance=0.5):
        """Возвращает стороны прямоугольника в виде отрезков."""

        points = self.get_outline_points()

        segments = []

        for i in range(len(points)):
            start = points[i]
            end = points[(i + 1) % len(points)]

            segments.append((start, end))

        return segments
