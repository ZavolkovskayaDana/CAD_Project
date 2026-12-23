
import math

from geometry.point import Point
from geometry.base_primitive import GeometryPrimitive
from geometry.curve_approximation import points_to_segments

class Spline(GeometryPrimitive):
    """Представляет кубический сплайн Катмулла — Рома."""

    def __init__(
        self,
        control_points,
        style_id=GeometryPrimitive.DEFAULT_STYLE_ID
    ):
        super().__init__(style_id)

        if not isinstance(control_points, (list, tuple)):
            raise TypeError("Контрольные точки должны быть списком или кортежем")

        if len(control_points) < 2:
            raise ValueError("Сплайн должен содержать минимум две контрольные точки")

        if not all(isinstance(point, Point) for point in control_points):
            raise TypeError("Все контрольные точки должны быть объектами Point")

        self.control_points = list(control_points)

    def get_control_points(self):
        """Возвращает контрольные точки сплайна."""

        return self.control_points.copy()

    def get_curve_points(self, segments_per_curve=20):
        """Вычисляет точки, приближающие форму сплайна."""

        if (
            not isinstance(segments_per_curve, int)
            or isinstance(segments_per_curve, bool)
            or segments_per_curve < 1
        ):
            raise ValueError("Количество сегментов должно быть положительным целым числом")

        points = self.control_points
        curve_points = []

        for i in range(len(points) - 1):
            # Выбираем четыре точки для текущего участка кривой.
            p0 = points[max(0, i - 1)]
            p1 = points[i]
            p2 = points[i + 1]
            p3 = points[min(len(points) - 1, i + 2)]

            for step in range(segments_per_curve):
                t = step / segments_per_curve
                t2 = t * t
                t3 = t2 * t

                # Формула кубического сплайна Катмулла — Рома.
                x = 0.5 * (
                    2 * p1.x
                    + (-p0.x + p2.x) * t
                    + (2 * p0.x - 5 * p1.x + 4 * p2.x - p3.x) * t2
                    + (-p0.x + 3 * p1.x - 3 * p2.x + p3.x) * t3
                )

                y = 0.5 * (
                    2 * p1.y
                    + (-p0.y + p2.y) * t
                    + (2 * p0.y - 5 * p1.y + 4 * p2.y - p3.y) * t2
                    + (-p0.y + 3 * p1.y - 3 * p2.y + p3.y) * t3
                )

                curve_points.append(Point(x, y))

        # Добавляем последнюю контрольную точку.
        curve_points.append(points[-1])

        return curve_points

    def get_snap_points(self):
        """Возвращает объектные точки привязки сплайна."""

        curve_points = self.get_curve_points()

        snap_points = [
            ("endpoint", self.control_points[0]),
            ("endpoint", self.control_points[-1])
        ]

        # Добавляем внутренние контрольные точки.
        for point in self.control_points[1:-1]:
            snap_points.append(("control_point", point))

        # Добавляем середину кривой.
        middle = curve_points[len(curve_points) // 2]
        snap_points.append(("midpoint", middle))

        return snap_points

    def contains(self, point, tolerance=5.0):
        """Проверяет попадание точки на линию сплайна."""

        if not isinstance(point, Point):
            return False

        if not math.isfinite(tolerance) or tolerance < 0:
            raise ValueError("Допуск должен быть неотрицательным числом")

        curve_points = self.get_curve_points()

        for i in range(len(curve_points) - 1):
            start = curve_points[i]
            end = curve_points[i + 1]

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

    def add_control_point(self, point, index=None):
        """Добавляет контрольную точку."""

        if not isinstance(point, Point):
            raise TypeError("Контрольная точка должна быть объектом Point")

        if index is None:
            self.control_points.append(point)
            return

        if (
            not isinstance(index, int)
            or isinstance(index, bool)
            or not 0 <= index <= len(self.control_points)
        ):
            raise IndexError("Некорректный индекс контрольной точки")

        self.control_points.insert(index, point)

    def remove_control_point(self, index):
        """Удаляет контрольную точку по индексу."""

        if (
            not isinstance(index, int)
            or isinstance(index, bool)
            or not 0 <= index < len(self.control_points)
        ):
            raise IndexError("Некорректный индекс контрольной точки")

        if len(self.control_points) <= 2:
            raise ValueError("Нельзя удалить точку: сплайн должен содержать минимум две точки")

        return self.control_points.pop(index)

    def move_control_point(self, index, dx, dy):
        """Перемещает отдельную контрольную точку."""

        if (
            not isinstance(index, int)
            or isinstance(index, bool)
            or not 0 <= index < len(self.control_points)
        ):
            raise IndexError("Некорректный индекс контрольной точки")

        if not math.isfinite(dx) or not math.isfinite(dy):
            raise ValueError("Смещение должно состоять из конечных чисел")

        point = self.control_points[index]
        point.x += dx
        point.y += dy

    def __repr__(self):
        return (
            f"Spline(control_points={self.control_points}, "
            f"style_id={self.style_id!r})"
        )
    
    def get_intersection_segments(self, tolerance=0.5):
        """Возвращает отрезки, аппроксимирующие сплайн."""

        points = self.get_curve_points()

        return points_to_segments(
            points,
            closed=False
        )
