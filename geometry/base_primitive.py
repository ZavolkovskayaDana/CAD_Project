
class GeometryPrimitive:
    """Базовый класс для всех геометрических примитивов САПР."""

    DEFAULT_STYLE_ID = "continuous_main"

    def __init__(self, style_id=DEFAULT_STYLE_ID):
        # Идентификатор стиля линии.
        self.style_id = style_id

    def move(self, dx, dy):
        """Перемещает объект через его контрольные точки."""

        control_points = self.get_control_points()

        # Исключаем повторное перемещение одной и той же точки.
        moved_points = set()

        for point in control_points:
            point_id = id(point)

            if point_id in moved_points:
                continue

            point.x += dx
            point.y += dy

            moved_points.add(point_id)

    def get_control_points(self):
        """Возвращает контрольные точки объекта."""

        raise NotImplementedError(
            "Метод get_control_points() должен быть "
            "реализован в дочернем классе"
        )

    def get_snap_points(self):
        """Возвращает характерные точки для объектных привязок."""

        raise NotImplementedError(
            "Метод get_snap_points() должен быть "
            "реализован в дочернем классе"
        )

    def contains(self, point, tolerance=5.0):
        """Проверяет попадание точки в область объекта."""

        raise NotImplementedError(
            "Метод contains() должен быть "
            "реализован в дочернем классе"
        )
        
    def get_intersection_segments(self, tolerance=0.5):
        """
        Возвращает список отрезков, представляющих контур примитива.

        tolerance — допустимая погрешность аппроксимации
        криволинейных примитивов в мировых координатах.

        Каждый элемент списка — пара точек:
        (начальная_точка, конечная_точка).
        """
        raise NotImplementedError(
            "Метод get_intersection_segments() "
            "должен быть реализован в дочернем классе"
        )
