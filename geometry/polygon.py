
import math

from geometry.point import Point
from geometry.base_primitive import GeometryPrimitive


class Polygon(GeometryPrimitive):
    """Представляет правильный многоугольник."""

    def __init__(
        self,
        center,
        radius,
        sides,
        inscribed=True,
        rotation_angle=0.0,
        style_id=GeometryPrimitive.DEFAULT_STYLE_ID
    ):
        super().__init__(style_id)

        if not isinstance(center, Point):
            raise TypeError("Центр многоугольника должен быть объектом Point")

        if not math.isfinite(radius) or radius <= 0:
            raise ValueError("Радиус многоугольника должен быть положительным")

        if not isinstance(sides, int) or isinstance(sides, bool) or sides < 3:
            raise ValueError("Количество сторон должно быть целым числом не менее трёх")

        if not isinstance(inscribed, bool):
            raise TypeError("Параметр inscribed должен иметь тип bool")

        if not math.isfinite(rotation_angle):
            raise ValueError("Угол поворота должен быть конечным числом")

        self.center = center
        self.radius = radius
        self.sides = sides
        self.inscribed = inscribed
        self.rotation_angle = rotation_angle

    @property
    def vertices(self):
        """Возвращает список вершин многоугольника."""

        if self.inscribed:
            vertex_radius = self.radius
            angle_offset = 0.0
        else:
            # Для описанного многоугольника radius —
            # радиус вписанной окружности.
            vertex_radius = self.radius / math.cos(math.pi / self.sides)
            angle_offset = math.pi / self.sides

        points = []

        for i in range(self.sides):
            angle = (
                self.rotation_angle
                + angle_offset
                + 2 * math.pi * i / self.sides
            )

            points.append(
                Point(
                    self.center.x + vertex_radius * math.cos(angle),
                    self.center.y + vertex_radius * math.sin(angle)
                )
            )

        return points

    @property
    def vertex_radius(self):
        """Возвращает расстояние от центра до вершины."""

        if self.inscribed:
            return self.radius

        return self.radius / math.cos(math.pi / self.sides)

    def get_control_points(self):
        """Возвращает контрольные точки для перемещения."""

        return [self.center]

    def get_snap_points(self):
        """Возвращает характерные точки для объектных привязок."""

        vertices = self.vertices
        snap_points = [("center", self.center)]

        # Добавляем вершины.
        for vertex in vertices:
            snap_points.append(("vertex", vertex))

        # Добавляем середины сторон.
        for i in range(self.sides):
            start = vertices[i]
            end = vertices[(i + 1) % self.sides]

            midpoint = Point(
                (start.x + end.x) / 2,
                (start.y + end.y) / 2
            )

            snap_points.append(("midpoint", midpoint))

        return snap_points

    def contains(self, point, tolerance=5.0):
        """Проверяет попадание точки на контур многоугольника."""

        if not isinstance(point, Point):
            return False

        vertices = self.vertices

        inside = False
        min_distance = float("inf")

        for i in range(self.sides):
            start = vertices[i]
            end = vertices[(i + 1) % self.sides]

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

            min_distance = min(min_distance, distance)

            # Проверка нахождения точки внутри многоугольника.
            if (start.y > point.y) != (end.y > point.y):
                intersection_x = (
                    (end.x - start.x)
                    * (point.y - start.y)
                    / (end.y - start.y)
                    + start.x
                )

                if point.x < intersection_x:
                    inside = not inside

        # Точки внутри многоугольника не считаются попаданием на контур.
        if inside:
            return False

        return min_distance < tolerance

    def __repr__(self):
        return (
            f"Polygon(center={self.center}, "
            f"radius={self.radius}, "
            f"sides={self.sides}, "
            f"inscribed={self.inscribed}, "
            f"rotation_angle={self.rotation_angle}, "
            f"style_id={self.style_id})"
        )
        
    def get_intersection_segments(self, tolerance=0.5):
        """Возвращает стороны многоугольника в виде отрезков."""

        points = self.vertices

        segments = []

        for i in range(len(points)):
            start = points[i]
            end = points[(i + 1) % len(points)]

            segments.append((start, end))

        return segments
