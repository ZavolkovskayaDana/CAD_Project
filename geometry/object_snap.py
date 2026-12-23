
import math

from geometry.point import Point
from geometry.circle import Circle
from geometry.arc import Arc
from geometry.rectangle import Rectangle
from geometry.ellipse import Ellipse
from geometry.polygon import Polygon
from geometry.spline import Spline


class ObjectSnapManager:
    """Менеджер поиска ближайших точек объектной привязки."""

    SNAP_RADIUS = 10
    EPSILON = 1e-9
    INTERSECTION_TOLERANCE = 0.01
    DUPLICATE_TOLERANCE = 1e-6

    SNAP_TYPE_ALIASES = {
        "endpoint": "endpoint",
        "corner": "endpoint",
        "vertex": "endpoint",
        "control_point": "control_point",
        "midpoint": "midpoint",
        "center": "center",
        "quadrant": "quadrant"
    }

    def __init__(self, snap_radius=None):
        self.snap_radius = (
            snap_radius
            if snap_radius is not None
            else self.SNAP_RADIUS
        )
        self.current_snap = None

    def find_snap(self, primitives, mouse_x, mouse_y, world_to_screen):
        """Ищет ближайшую точку обычной привязки или пересечения."""

        nearest_snap = None
        min_distance = self.snap_radius

        # Сначала ищем обычные точки привязки.
        for primitive in primitives:
            for snap_type, point in primitive.get_snap_points():
                normalized_type = self.SNAP_TYPE_ALIASES.get(snap_type)

                if normalized_type is None:
                    continue

                if not isinstance(point, Point):
                    continue

                screen_x, screen_y = world_to_screen(point)

                distance = math.hypot(
                    screen_x - mouse_x,
                    screen_y - mouse_y
                )

                if distance < min_distance:
                    min_distance = distance
                    nearest_snap = {
                        "type": normalized_type,
                        "point": point,
                        "primitive": primitive,
                        "distance": distance
                    }

        # Затем ищем пересечения между примитивами.
        for i in range(len(primitives)):
            for j in range(i + 1, len(primitives)):
                first = primitives[i]
                second = primitives[j]

                intersections = self.find_intersections(
                    first,
                    second
                )

                for point in intersections:
                    screen_x, screen_y = world_to_screen(point)

                    distance = math.hypot(
                        screen_x - mouse_x,
                        screen_y - mouse_y
                    )

                    if distance < min_distance:
                        min_distance = distance
                        nearest_snap = {
                            "type": "intersection",
                            "point": point,
                            "primitive": None,
                            "primitives": (first, second),
                            "distance": distance
                        }

        self.current_snap = nearest_snap
        return nearest_snap

    def find_intersections(self, first, second):
        """
        Находит пересечения двух примитивов через их
        аппроксимированные контуры.
        """

        first_segments = first.get_intersection_segments(
            tolerance=self.INTERSECTION_TOLERANCE
        )

        second_segments = second.get_intersection_segments(
            tolerance=self.INTERSECTION_TOLERANCE
        )

        intersections = []

        # Проверяем каждую пару отрезков двух примитивов.
        for first_start, first_end in first_segments:
            for second_start, second_end in second_segments:

                points = self.segment_segment_intersection(
                    first_start,
                    first_end,
                    second_start,
                    second_end
                )

                for point in points:
                    self.add_unique_point(intersections, point)

        return intersections

    def segment_segment_intersection(
        self,
        first_start,
        first_end,
        second_start,
        second_end
    ):
        """Находит пересечение двух отрезков по их конечным точкам."""

        p = first_start
        q = second_start

        rx = first_end.x - first_start.x
        ry = first_end.y - first_start.y

        sx = second_end.x - second_start.x
        sy = second_end.y - second_start.y

        denominator = self.cross(rx, ry, sx, sy)

        qpx = q.x - p.x
        qpy = q.y - p.y

        # Параллельные или совпадающие отрезки.
        if abs(denominator) < self.EPSILON:
            return []

        t = self.cross(qpx, qpy, sx, sy) / denominator
        u = self.cross(qpx, qpy, rx, ry) / denominator

        if (
            -self.EPSILON <= t <= 1 + self.EPSILON
            and -self.EPSILON <= u <= 1 + self.EPSILON
        ):
            return [
                Point(
                    p.x + t * rx,
                    p.y + t * ry
                )
            ]

        return []

    def add_unique_point(self, points, new_point):
        """Добавляет точку, если такой точки ещё нет в списке."""

        for point in points:
            distance = math.hypot(
                point.x - new_point.x,
                point.y - new_point.y
            )

            if distance <= self.DUPLICATE_TOLERANCE:
                return

        points.append(new_point)

    @staticmethod
    def cross(ax, ay, bx, by):
        """Векторное произведение двух двумерных векторов."""

        return ax * by - ay * bx

    def clear(self):
        """Сбрасывает текущую найденную привязку."""

        self.current_snap = None
        
    def project_point_on_segment(self, point, start, end):
        """Находит проекцию точки на отрезок."""

        dx = end.x - start.x
        dy = end.y - start.y

        length_squared = dx * dx + dy * dy

        if length_squared < self.EPSILON:
            return Point(start.x, start.y)

        t = (
            (point.x - start.x) * dx
            + (point.y - start.y) * dy
        ) / length_squared

        # Ограничиваем проекцию границами отрезка.
        t = max(0.0, min(1.0, t))

        return Point(
            start.x + t * dx,
            start.y + t * dy
        )
    
    def perpendicular_point_on_circle(self, point, circle):
        """Находит ближайшую перпендикулярную точку на окружности."""

        dx = point.x - circle.center.x
        dy = point.y - circle.center.y

        distance = math.hypot(dx, dy)

        # Если исходная точка совпадает с центром,
        # направление перпендикуляра определить нельзя.
        if distance < self.EPSILON:
            return None

        return Point(
            circle.center.x + circle.radius * dx / distance,
            circle.center.y + circle.radius * dy / distance
        )
        
    def angle_belongs_to_arc(self, angle, arc):
        """Проверяет, принадлежит ли угол диапазону дуги."""

        full_circle = 2 * math.pi

        if arc.sweep_angle >= 0:
            difference = (angle - arc.start_angle) % full_circle
        else:
            difference = (arc.start_angle - angle) % full_circle

        return difference <= abs(arc.sweep_angle) + self.EPSILON


    def perpendicular_point_on_arc(self, point, arc):
        """Находит ближайшую перпендикулярную точку на дуге."""

        dx = point.x - arc.center.x
        dy = point.y - arc.center.y

        distance = math.hypot(dx, dy)

        if distance < self.EPSILON:
            return None

        # Два возможных направления на окружности.
        candidate_angles = [
            math.atan2(dy, dx),
            math.atan2(dy, dx) + math.pi
        ]

        candidates = []

        for angle in candidate_angles:
            if not self.angle_belongs_to_arc(angle, arc):
                continue

            candidate = Point(
                arc.center.x + arc.radius * math.cos(angle),
                arc.center.y + arc.radius * math.sin(angle)
            )

            candidates.append(candidate)

        if not candidates:
            return None

        # Выбираем ближайшую к исходной точке.
        return min(
            candidates,
            key=lambda candidate: math.hypot(
                candidate.x - point.x,
                candidate.y - point.y
            )
        )
        
    
    def perpendicular_point_on_ellipse(self, point, ellipse):
        """Находит ближайшую перпендикулярную точку на эллипсе."""

        rx = ellipse.radius_x
        ry = ellipse.radius_y

        if rx < self.EPSILON or ry < self.EPSILON:
            return None

        cx = ellipse.center.x
        cy = ellipse.center.y

        def ellipse_point(angle):
            return Point(
                cx + rx * math.cos(angle),
                cy + ry * math.sin(angle)
            )

        def distance_squared(angle):
            candidate = ellipse_point(angle)

            dx = candidate.x - point.x
            dy = candidate.y - point.y

            return dx * dx + dy * dy

        # Разбиваем полный эллипс на небольшие интервалы.
        steps = 360
        step_angle = 2 * math.pi / steps

        best_angle = 0.0
        best_distance = float("inf")

        for i in range(steps):
            angle = i * step_angle
            current_distance = distance_squared(angle)

            if current_distance < best_distance:
                best_distance = current_distance
                best_angle = angle

        # Уточняем найденный угол методом золотого сечения.
        left = best_angle - step_angle
        right = best_angle + step_angle

        golden_ratio = (math.sqrt(5) - 1) / 2

        x1 = right - golden_ratio * (right - left)
        x2 = left + golden_ratio * (right - left)

        for _ in range(50):
            if distance_squared(x1) < distance_squared(x2):
                right = x2
                x2 = x1
                x1 = right - golden_ratio * (right - left)
            else:
                left = x1
                x1 = x2
                x2 = left + golden_ratio * (right - left)

        return ellipse_point((left + right) / 2)

    
    def perpendicular_points_on_segments(self, point, primitive):
        """
        Находит все допустимые перпендикулярные проекции
        исходной точки на отрезки контура примитива.
        """

        segments = primitive.get_intersection_segments()

        perpendicular_points = []

        for start, end in segments:
            dx = end.x - start.x
            dy = end.y - start.y

            length_squared = dx * dx + dy * dy

            # Пропускаем вырожденные отрезки.
            if length_squared < self.EPSILON:
                continue

            # Вычисляем положение проекции на прямой.
            t = (
                (point.x - start.x) * dx
                + (point.y - start.y) * dy
            ) / length_squared

            # Проекция должна находиться строго внутри отрезка.
            # Концы обрабатываются обычной привязкой.
            if t <= self.EPSILON or t >= 1.0 - self.EPSILON:
                continue

            projection = Point(
                start.x + t * dx,
                start.y + t * dy
            )

            # Нулевая длина перпендикуляра не имеет смысла.
            distance = math.hypot(
                point.x - projection.x,
                point.y - projection.y
            )

            if distance < self.EPSILON:
                continue

            self.add_unique_point(
                perpendicular_points,
                projection
            )

        return perpendicular_points

    
    def find_perpendicular_snap(
        self,
        point,
        primitives,
        mouse_x,
        mouse_y,
        world_to_screen,
        source_primitive=None
    ):
        """
        Ищет ближайшую перпендикулярную точку
        в радиусе привязки от курсора.
        """

        nearest_snap = None
        min_distance = self.snap_radius

        for primitive in primitives:

            # Не ищем перпендикуляр к самому исходному примитиву.
            if primitive is source_primitive:
                continue

            candidates = []

            # Окружность.
            if isinstance(primitive, Circle):
                result = self.perpendicular_point_on_circle(
                    point,
                    primitive
                )

                if result is not None:
                    candidates.append(result)

            # Дуга.
            elif isinstance(primitive, Arc):
                result = self.perpendicular_point_on_arc(
                    point,
                    primitive
                )

                if result is not None:
                    candidates.append(result)

            # Эллипс.
            elif isinstance(primitive, Ellipse):
                result = self.perpendicular_point_on_ellipse(
                    point,
                    primitive
                )

                if result is not None:
                    candidates.append(result)

            # Отрезок, прямоугольник, многоугольник, сплайн.
            else:
                candidates = self.perpendicular_points_on_segments(
                    point,
                    primitive
                )

            # Проверяем каждую найденную точку.
            for candidate in candidates:

                screen_x, screen_y = world_to_screen(candidate)

                distance = math.hypot(
                    screen_x - mouse_x,
                    screen_y - mouse_y
                )

                if distance < min_distance:
                    min_distance = distance

                    nearest_snap = {
                        "type": "perpendicular",
                        "point": candidate,
                        "primitive": primitive,
                        "distance": distance
                    }

        return nearest_snap
    
    
    def tangent_points_on_circle(self, point, circle):
        """Находит точки касания касательных, проведённых из точки к окружности."""

        dx = point.x - circle.center.x
        dy = point.y - circle.center.y

        distance = math.hypot(dx, dy)
        radius = circle.radius

        # Если точка внутри окружности, касательные не существуют.
        if distance < radius - self.EPSILON:
            return []

        # Если точка лежит на окружности, касательная одна.
        if math.isclose(
            distance,
            radius,
            rel_tol=0.0,
            abs_tol=self.EPSILON
        ):
            return [Point(point.x, point.y)]

        # Угол направления от центра к исходной точке.
        direction_angle = math.atan2(dy, dx)

        # Угол между направлением на исходную точку
        # и радиусом, проведённым в точку касания.
        tangent_angle = math.acos(radius / distance)

        return [
            Point(
                circle.center.x + radius * math.cos(
                    direction_angle + tangent_angle
                ),
                circle.center.y + radius * math.sin(
                    direction_angle + tangent_angle
                )
            ),
            Point(
                circle.center.x + radius * math.cos(
                    direction_angle - tangent_angle
                ),
                circle.center.y + radius * math.sin(
                    direction_angle - tangent_angle
                )
            )
        ]
        
        
    def tangent_points_on_arc(self, point, arc):
        """Находит точки касания, принадлежащие дуге."""

        # Сначала находим точки касания полной окружности.
        circle = Circle(
            arc.center,
            arc.radius
        )

        candidates = self.tangent_points_on_circle(
            point,
            circle
        )

        valid_points = []

        for candidate in candidates:
            angle = math.atan2(
                candidate.y - arc.center.y,
                candidate.x - arc.center.x
            )

            if self.angle_belongs_to_arc(angle, arc):
                self.add_unique_point(
                    valid_points,
                    candidate
                )

        return valid_points
    
    
    def tangent_points_on_ellipse(self, point, ellipse):
        """Находит точки касания касательных, проведённых из точки к эллипсу."""

        dx = point.x - ellipse.center.x
        dy = point.y - ellipse.center.y

        # Нормализованные координаты исходной точки.
        a = dx / ellipse.radius_x
        b = dy / ellipse.radius_y

        distance = math.hypot(a, b)

        # Точка находится внутри эллипса.
        if distance < 1.0 - self.EPSILON:
            return []

        # Точка лежит на эллипсе.
        if math.isclose(
            distance,
            1.0,
            rel_tol=0.0,
            abs_tol=self.EPSILON
        ):
            return [Point(point.x, point.y)]

        # Угол направления на исходную точку.
        direction_angle = math.atan2(b, a)

        # Угол между направлением и радиусом в точку касания.
        tangent_angle = math.acos(1.0 / distance)

        angles = [
            direction_angle + tangent_angle,
            direction_angle - tangent_angle
        ]

        points = []

        for angle in angles:
            candidate = Point(
                ellipse.center.x + ellipse.radius_x * math.cos(angle),
                ellipse.center.y + ellipse.radius_y * math.sin(angle)
            )

            self.add_unique_point(points, candidate)

        return points

        
    def find_tangent_snap(
        self,
        point,
        primitives,
        mouse_x,
        mouse_y,
        world_to_screen,
        source_primitive=None
    ):
        """Находит ближайшую точку касания в пределах радиуса захвата."""

        best_result = None
        best_distance = self.snap_radius

        for primitive in primitives:

            # Исключаем исходный примитив.
            if primitive is source_primitive:
                continue

            # Получаем возможные точки касания.
            if isinstance(primitive, Circle):
                candidates = self.tangent_points_on_circle(
                    point, primitive
                )

            elif isinstance(primitive, Arc):
                candidates = self.tangent_points_on_arc(
                    point, primitive
                )

            elif isinstance(primitive, Ellipse):
                candidates = self.tangent_points_on_ellipse(
                    point, primitive
                )

            elif isinstance(primitive, Spline):
                candidates = self.tangent_points_on_spline(
                    point, primitive
                )

            else:
                continue

            # Проверяем расстояние от точки касания до курсора.
            for candidate in candidates:
                screen_x, screen_y = world_to_screen(candidate)

                distance = math.hypot(
                    screen_x - mouse_x,
                    screen_y - mouse_y
                )

                if distance < best_distance:
                    best_distance = distance

                    best_result = {
                        "type": "tangent",
                        "point": candidate,
                        "primitive": primitive,
                        "distance": distance
                    }

        return best_result


    def tangent_points_on_spline(self, point, spline):
        """Находит приближённые точки касания касательных к сплайну."""

        valid_points = []
        points = spline.control_points

        # Каждый участок сплайна задаётся четырьмя контрольными точками.
        for i in range(len(points) - 1):
            p0 = points[max(0, i - 1)]
            p1 = points[i]
            p2 = points[i + 1]
            p3 = points[min(len(points) - 1, i + 2)]

            def evaluate(t):
                """Вычисляет точку и производную участка сплайна."""

                t2 = t * t
                t3 = t2 * t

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

                dx = 0.5 * (
                    -p0.x + p2.x
                    + 2 * (2 * p0.x - 5 * p1.x + 4 * p2.x - p3.x) * t
                    + 3 * (-p0.x + 3 * p1.x - 3 * p2.x + p3.x) * t2
                )

                dy = 0.5 * (
                    -p0.y + p2.y
                    + 2 * (2 * p0.y - 5 * p1.y + 4 * p2.y - p3.y) * t
                    + 3 * (-p0.y + 3 * p1.y - 3 * p2.y + p3.y) * t2
                )

                return x, y, dx, dy

            def tangent_condition(t):
                """Проверяет, проходит ли касательная через исходную точку."""

                x, y, dx, dy = evaluate(t)

                return (
                    (point.x - x) * dy
                    - (point.y - y) * dx
                )

            # Ищем корни условия касания на всём участке.
            divisions = 100
            step = 1.0 / divisions

            previous_t = 0.0
            previous_value = tangent_condition(previous_t)

            for j in range(1, divisions + 1):
                current_t = j * step
                current_value = tangent_condition(current_t)

                # Проверяем попадание непосредственно в корень.
                if abs(previous_value) <= self.EPSILON:
                    x, y, dx, dy = evaluate(previous_t)

                    if math.hypot(dx, dy) > self.EPSILON:
                        self.add_unique_point(
                            valid_points,
                            Point(x, y)
                        )

                # Если знаки различаются, внутри интервала есть корень.
                if previous_value * current_value < 0:
                    left = previous_t
                    right = current_t
                    left_value = previous_value

                    # Уточняем корень методом бисекции.
                    for _ in range(50):
                        middle = (left + right) / 2
                        middle_value = tangent_condition(middle)

                        if abs(middle_value) <= self.EPSILON:
                            left = middle
                            right = middle
                            break

                        if left_value * middle_value < 0:
                            right = middle
                        else:
                            left = middle
                            left_value = middle_value

                    root = (left + right) / 2

                    x, y, dx, dy = evaluate(root)

                    if math.hypot(dx, dy) > self.EPSILON:
                        self.add_unique_point(
                            valid_points,
                            Point(x, y)
                        )

                previous_t = current_t
                previous_value = current_value

            # Проверяем последний конец участка.
            if abs(previous_value) <= self.EPSILON:
                x, y, dx, dy = evaluate(1.0)

                if math.hypot(dx, dy) > self.EPSILON:
                    self.add_unique_point(
                        valid_points,
                        Point(x, y)
                    )

        return valid_points


