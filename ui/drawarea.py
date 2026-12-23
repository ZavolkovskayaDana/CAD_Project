from PySide6.QtCore import Qt, Signal, QPointF
from PySide6.QtGui import QPainter, QPen, QColor,  QPainterPath
from PySide6.QtWidgets import QWidget, QMenu

from geometry.point import Point
from geometry.segment import Segment
import math
from geometry.base_primitive import GeometryPrimitive
from geometry.circle import Circle
import math

from PySide6.QtCore import QRectF
from geometry.arc import Arc
from geometry.rectangle import Rectangle
from geometry.ellipse import Ellipse
from geometry.spline import Spline
from geometry.polygon import Polygon
from geometry.object_snap import ObjectSnapManager

class DrawingArea(QWidget):
    """Рабочая область для построения и удаления отрезков."""

    # Сигнал отправляется после создания отрезка.
    segment_created = Signal(object)

    # Сигнал отправляется после удаления отрезка.
    segment_deleted = Signal()
    
    # Изменение мировых координат курсора.
    cursor_position_changed = Signal(float, float)

    # Изменение масштаба или угла поворота.
    view_changed = Signal()

    # Запрос на включение инструмента «Рука».
    hand_tool_requested = Signal()

    # Запрос на сброс вида.
    reset_view_requested = Signal()
    
    # Сигнал отправляется при изменении выделения отрезков.
    selection_changed = Signal(object)

    def __init__(self, parent=None, style_manager=None):
        super().__init__(parent)
        
        # Единый менеджер стилей линий.
        self.style_manager = style_manager
        if self.style_manager is None:
            raise ValueError(
                "DrawingArea не получила менеджер стилей линий"
            )
            
        self.style_manager.subscribe(
            self.on_styles_changed
        )
                    
        # Текущий стиль для новых отрезков.
        self.current_style_id = "continuous_main"

        # Цвет фона рабочей области.
        self.background_color = "#F5F7FA"

        # Цвет обычных линий сетки.
        self.grid_color = "#DDE2E8"

        # Цвет основных линий сетки.
        self.major_grid_color = "#C5CDD6"

        # Цвет координатных осей.
        self.axis_color = "#64748B"

        # Цвет отрезков.
        self.segment_color = "#E63946"

        # Цвет предварительного отрезка.
        self.preview_color = "#2563EB"

        # Расстояние между линиями сетки в пикселях.
        # Масштаб: количество пикселей на одну координатную единицу.
        self.pixels_per_unit = 25

        # Расстояние между линиями сетки в координатных единицах.
        self.grid_step = 1

        # Масштабирование рабочей области.
        self.zoom = 1.0
        
        # Текущий угол поворота рабочей области в градусах.
        self.view_rotation = 0.0

        # Начало координат на экране.
        self.origin_x = None
        self.origin_y = None

        # Список созданных отрезков.
        #self.segments = []
        # Общий список всех геометрических примитивов.
        self.primitives = []
        
        # Список выделенных отрезков.
        #self.selected_segments = []
        # Список выделенных геометрических примитивов.
        self.selected_primitives = []

        # Название активного инструмента.
        self.current_tool = None
        
        # Активный инструмент навигации.
        self.navigation_tool = None
        # Текущий способ создания примитива.
        self.current_creation_method = None

        # Первая точка при построении мышью.
        self.start_point = None

        # Текущая позиция курсора для предпросмотра.
        self.mouse_position = None
        # Точки, временно сохраняемые при построении примитивов.
        self.creation_points = []
        # Менеджер объектных привязок.
        self.snap_manager = ObjectSnapManager()

        # Текущая найденная точка привязки.
        self.current_snap = None

        # Состояние перемещения рабочей области.
        self.is_panning = False
        self.last_mouse_pos = None
        
        # Кнопка, которой началось перемещение.
        self.pan_button = None

        # Минимальный размер рабочей области.
        self.setMinimumSize(400, 300)

        # Получаем события движения мыши, даже без нажатия кнопки.
        self.setMouseTracking(True)
        
    @property
    def segments(self):
        """Возвращает только отрезки из общего списка примитивов."""

        return [
            primitive
            for primitive in self.primitives
            if isinstance(primitive, Segment)
        ]
            
    def set_current_line_style(self, style_id):
        """Устанавливает стиль для создаваемых отрезков."""

        if self.style_manager.get_style(style_id) is None:
            raise ValueError(f"Стиль '{style_id}' не найден.")

        self.current_style_id = style_id
        
    def on_styles_changed(self):
        """Обновляет отображение после изменения палитры стилей."""
        self.update()
        
    def set_tool(self, tool_name):
        """Устанавливает активный инструмент."""

        self.current_tool = tool_name

        # При переключении инструмента отменяем незавершённый отрезок.
        self.start_point = None
        self.mouse_position = None
        self.current_snap = None
        self.snap_manager.clear()
        
        if self.navigation_tool == "hand":
            self.setCursor(Qt.CursorShape.OpenHandCursor)
        elif tool_name == "segment":
            self.setCursor(Qt.CursorShape.CrossCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

        self.update()
        
    def create_circle_from_three_points(self, first, second, third):
        """Создаёт окружность, проходящую через три точки."""

        x1, y1 = first.x, first.y
        x2, y2 = second.x, second.y
        x3, y3 = third.x, third.y

        # Определитель. Если он равен нулю,
        # точки лежат на одной прямой.
        determinant = 2 * (
            x1 * (y2 - y3)
            + x2 * (y3 - y1)
            + x3 * (y1 - y2)
        )

        if abs(determinant) < 1e-9:
            return None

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

        radius = math.hypot(
            x1 - center_x,
            y1 - center_y
        )

        return Circle(
            center,
            radius,
            style_id=self.current_style_id
        )
     
    def set_creation_method(self, method_name):
        """Устанавливает способ создания примитива."""

        self.current_creation_method = method_name

        # Сбрасываем незавершённое построение,
        # чтобы новый способ начинался с чистого состояния.
        self.start_point = None
        self.creation_points.clear()
        self.mouse_position = None
        self.current_snap = None

        self.update()
        print(
            "Способ построения в DrawingArea:",
            self.current_creation_method
        )
            
    def set_navigation_tool(self, tool_name):
        """Устанавливает инструмент навигации."""

        self.navigation_tool = tool_name

        # Отменяем незавершённое построение отрезка.
        self.start_point = None
        self.mouse_position = None
        self.current_snap = None
        self.snap_manager.clear()

        if tool_name == "hand":
            self.setCursor(Qt.CursorShape.OpenHandCursor)

        elif self.current_tool == "segment":
            self.setCursor(Qt.CursorShape.CrossCursor)

        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

        self.update()

    # def add_segment(self, segment):
    #     """Добавляет готовый отрезок на рабочую область."""

    #     if not isinstance(segment, Segment):
    #         raise TypeError("Ожидался объект Segment")

    #     self.segments.append(segment)
    #     self.update()
    
    def add_primitive(self, primitive):
        """Добавляет геометрический примитив в общую рабочую область."""

        if not isinstance(primitive, GeometryPrimitive):
            raise TypeError("Ожидался объект GeometryPrimitive")

        self.primitives.append(primitive)

        print("Вызван add_primitive()")
        print("Список примитивов:", self.primitives)

        self.update()


    def add_segment(self, segment):
        """Добавляет отрезок с сохранением."""

        if not isinstance(segment, Segment):
            raise TypeError("Ожидался объект Segment")

        self.add_primitive(segment)


    def paintEvent(self, event):
        """Перерисовывает рабочую область с учётом поворота."""

        painter = QPainter(self)

        try:
            painter.setRenderHint(
                QPainter.RenderHint.Antialiasing
            )

            # Рисуем фон. Он не должен поворачиваться.
            painter.fillRect(
                self.rect(),
                QColor(self.background_color)
            )

            # При первом отображении помещаем начало координат в центр.
            if self.origin_x is None or self.origin_y is None:
                self.origin_x = self.width() / 2
                self.origin_y = self.height() / 2

            # Сохраняем исходное состояние Painter.
            painter.save()

            # Определяем центр рабочей области.
            center_x = self.width() / 2
            center_y = self.height() / 2

            # Переносим начало системы координат в центр.
            painter.translate(center_x, center_y)

            # Поворачиваем систему координат.
            painter.rotate(self.view_rotation)

            # Возвращаем начало системы координат обратно.
            painter.translate(-center_x, -center_y)

            # Рисуем все элементы в единой системе координат.
            self.draw_grid(
                painter,
                self.origin_x,
                self.origin_y
            )

            self.draw_axes(
                painter,
                self.origin_x,
                self.origin_y
            )

            #self.draw_segments(painter)
            #self.draw_circles(painter)
            self.draw_primitives(painter)
            self.draw_preview(painter)
            self.draw_snap_marker(painter)

            # Возвращаем исходное состояние Painter.
            painter.restore()

        finally:
            if painter.isActive():
                painter.end()


    def draw_grid(self, painter, origin_x, origin_y):
        """Рисует масштабируемую координатную сетку."""

        step = (
            self.grid_step
            * self.pixels_per_unit
            * self.zoom
        )

        if step <= 0:
            return

        # Определяем запас, достаточный для покрытия углов.
        radius = math.hypot(
            self.width(),
            self.height()
        )

        left = -radius
        right = self.width() + radius
        top = -radius
        bottom = self.height() + radius

        # Номера крайних линий по горизонтали.
        first_column = int((left - origin_x) // step) - 1
        last_column = int((right - origin_x) // step) + 1

        # Номера крайних линий по вертикали.
        first_row = int((top - origin_y) // step) - 1
        last_row = int((bottom - origin_y) // step) + 1

        # Вертикальные линии.
        for i in range(first_column, last_column + 1):
            x = origin_x + i * step

            color = (
                self.major_grid_color
                if i % 5 == 0
                else self.grid_color
            )

            painter.setPen(QPen(QColor(color), 1))

            painter.drawLine(
                round(x), round(top),
                round(x), round(bottom)
            )

        # Горизонтальные линии.
        for i in range(first_row, last_row + 1):
            y = origin_y + i * step

            color = (
                self.major_grid_color
                if i % 5 == 0
                else self.grid_color
            )

            painter.setPen(QPen(QColor(color), 1))

            painter.drawLine(
                round(left), round(y),
                round(right), round(y)
            )
        
    def draw_axes(self, painter, origin_x, origin_y):
        """Рисует оси X и Y и начало координат."""

        painter.setPen(
            QPen(QColor(self.axis_color), 2)
        )

        # Вычисляем длину осей, достаточную для покрытия экрана при повороте.
        #radius = math.hypot(self.width(), self.height())
        # Расстояние от начала координат до центра рабочей области.
        distance_to_center = math.hypot(
            origin_x - self.width() / 2,
            origin_y - self.height() / 2
        )

        # Радиус, достаточный для покрытия всей рабочей области.
        radius = distance_to_center + math.hypot(
            self.width(), self.height()
        ) / 2

        # Ось X.
        painter.drawLine(
            round(origin_x - radius), round(origin_y),
            round(origin_x + radius), round(origin_y)
        )

        # Ось Y.
        painter.drawLine(
            round(origin_x), round(origin_y - radius),
            round(origin_x), round(origin_y + radius)
        )

        # Подписи осей.
        painter.drawText(
            self.width() - 22,
            round(origin_y) - 8,
            "X"
        )

        painter.drawText(
            round(origin_x) + 8,
            18,
            "Y"
        )

        # Маркер начала координат.
        painter.setBrush(QColor(self.axis_color))

        painter.drawEllipse(
            round(origin_x) - 4,
            round(origin_y) - 4,
            8,
            8
        )

        painter.drawText(
            round(origin_x) + 9,
            round(origin_y) + 18,
            "O (0, 0)"
        )
    def rotate_screen_point(self, x, y, angle):
        """Логика Rotate.Поворачивает экранную точку вокруг центра рабочей области."""

        # Находим геометрический центр рабочей области.
        center_x = self.width() / 2
        center_y = self.height() / 2

        # Переводим координаты точки относительно центра.
        dx = x - center_x
        dy = y - center_y

        # Переводим угол из градусов в радианы.
        angle_rad = math.radians(angle)

        # Вычисляем координаты после поворота.
        rotated_x = (
            center_x
            + dx * math.cos(angle_rad)
            - dy * math.sin(angle_rad)
        )

        rotated_y = (
            center_y
            + dx * math.sin(angle_rad)
            + dy * math.cos(angle_rad)
        )

        return rotated_x, rotated_y
    
    def world_to_screen(self, point):
        """Преобразует координаты чертежа в экранные."""
        scale = self.pixels_per_unit * self.zoom
        #self.origin_x экранная координата
        #point.x * scale смещение оси в пикселях
        x = self.origin_x + point.x * scale
        y = self.origin_y - point.y * scale

        return x, y


    def world_to_rotated_screen(self, point):
        """Преобразует мировые координаты в экранные с учётом поворота."""

        # Сначала преобразуем точку без учёта поворота.
        x, y = self.world_to_screen(point)

        # Затем поворачиваем её так же, как рабочую область.
        return self.rotate_screen_point(
            x,
            y,
            self.view_rotation
        )
        
        
    
    def update_object_snap(self, mouse_x, mouse_y):
        """Обновляет ближайшую объектную привязку."""

        # Сначала ищем обычные привязки и пересечения.
        nearest_snap = self.snap_manager.find_snap(
            self.primitives,
            mouse_x,
            mouse_y,
            self.world_to_rotated_screen
        )

        # Дополнительные привязки доступны только
        # после задания первой точки отрезка.
        if (
            self.current_tool == "segment"
            and self.start_point is not None
        ):
            # Ищем перпендикулярную привязку.
            perpendicular_snap = (
                self.snap_manager.find_perpendicular_snap(
                    self.start_point,
                    self.primitives,
                    mouse_x,
                    mouse_y,
                    self.world_to_rotated_screen
                )
            )

            if (
                perpendicular_snap is not None
                and (
                    nearest_snap is None
                    or perpendicular_snap["distance"]
                    < nearest_snap["distance"]
                )
            ):
                nearest_snap = perpendicular_snap

            # Ищем касательную привязку.
            tangent_snap = self.snap_manager.find_tangent_snap(
                self.start_point,
                self.primitives,
                mouse_x,
                mouse_y,
                self.world_to_rotated_screen
            )

            if (
                tangent_snap is not None
                and (
                    nearest_snap is None
                    or tangent_snap["distance"]
                    < nearest_snap["distance"]
                )
            ):
                nearest_snap = tangent_snap

        self.current_snap = nearest_snap
        return self.current_snap

    def screen_to_world(self, x, y):
        """Преобразует экранные координаты в мировые."""

        # Отменяем поворот рабочей области.
        x, y = self.rotate_screen_point(
            x,
            y,
            -self.view_rotation
        )

        # Вычисляем масштаб.
        scale = self.pixels_per_unit * self.zoom

        # Переводим экранные координаты в мировые.
        world_x = (x - self.origin_x) / scale
        world_y = (self.origin_y - y) / scale

        return Point(world_x, world_y)


    
   
    # def draw_segments(self, painter):
    #     """Отображает все созданные отрезки с учётом их стилей."""

    #     print("Вызван draw_segments(), количество:", len(self.segments))

    #     for segment in self.segments:

    #         # Получаем стиль текущего отрезка по его идентификатору.
    #         style = self.style_manager.get_style(segment.style_id)

    #         # Если стиль не найден, используем основной стандартный стиль.
    #         if style is None:
    #             style = self.style_manager.get_style("continuous_main")

    #         if style is None:
    #             continue

    #         # Переводим обе точки в экранные координаты.
    #         x1, y1 = self.world_to_screen(segment.start)
    #         x2, y2 = self.world_to_screen(segment.end)

    #         # Проверяем, выделен ли текущий отрезок.
    #         is_selected = segment in self.selected_segments

    #         # Если отрезок выделен, сначала рисуем синюю подсветку.
    #         if is_selected:
    #             selection_pen = QPen(QColor("#3984E8"))
    #             selection_pen.setWidthF(5.0)
    #             selection_pen.setCapStyle(Qt.PenCapStyle.RoundCap)

    #             painter.setPen(selection_pen)
    #             painter.drawLine(
    #                 round(x1),
    #                 round(y1),
    #                 round(x2),
    #                 round(y2)
    #             )

    #         # Создаём перо с параметрами настоящего стиля.
    #         pen = self.create_style_pen(style, painter)
    #         painter.setPen(pen)

    #         # Волнистая линия.
    #         if style.render_mode == "wavy":
    #             self.draw_wavy_segment(
    #                 painter,
    #                 x1, y1,
    #                 x2, y2
    #             )

    #         elif style.render_mode == "break":
    #             self.draw_break_segment(
    #                 painter,
    #                 x1, y1,
    #                 x2, y2
    #             )

    #         # Остальные типы линий.
    #         else:
    #             painter.drawLine(
    #                 round(x1),
    #                 round(y1),
    #                 round(x2),
    #                 round(y2)
    #             )
                
    
    
    # def draw_circles(self, painter):
    #     """Отображает все окружности с учётом их стилей."""

    #     for circle in self.primitives:

    #         if not isinstance(circle, Circle):
    #             continue

    #         # Получаем стиль окружности.
    #         style = self.style_manager.get_style(circle.style_id)

    #         # Если стиль не найден, используем основной стандартный стиль.
    #         if style is None:
    #             style = self.style_manager.get_style("continuous_main")

    #         if style is None:
    #             continue

    #         # Переводим центр окружности в экранные координаты.
    #         center_x, center_y = self.world_to_screen(circle.center)

    #         # Учитываем масштаб рабочей области.
    #         radius = circle.radius * self.scale

    #         # Если окружность выделена, сначала рисуем подсветку.
    #         is_selected = circle in self.selected_segments

    #         if is_selected:
    #             selection_pen = QPen(QColor("#3984E8"))
    #             selection_pen.setWidthF(5.0)

    #             painter.setPen(selection_pen)
    #             painter.drawEllipse(
    #                 round(center_x - radius),
    #                 round(center_y - radius),
    #                 round(radius * 2),
    #                 round(radius * 2)
    #             )

    #         # Создаём перо с параметрами настоящего стиля.
    #         pen = self.create_style_pen(style, painter)
    #         painter.setPen(pen)

    #         painter.drawEllipse(
    #             round(center_x - radius),
    #             round(center_y - radius),
    #             round(radius * 2),
    #             round(radius * 2)
    #         )
    
    
    def draw_primitives(self, painter):
        """Отображает все геометрические примитивы с учётом их стилей."""

        print(
            "Вызван draw_primitives(), количество:",
            len(self.primitives)
        )

        for primitive in self.primitives:

            # Получаем стиль текущего примитива.
            style = self.style_manager.get_style(primitive.style_id)

            # Если стиль не найден, используем основной стандартный стиль.
            if style is None:
                style = self.style_manager.get_style("continuous_main")

            if style is None:
                continue

            # Проверяем, выделен ли текущий примитив.
            is_selected = primitive in self.selected_primitives

            # Если объект выделен, сначала рисуем синюю подсветку.
            if is_selected:
                selection_pen = QPen(QColor("#3984E8"))
                selection_pen.setWidthF(5.0)
                selection_pen.setCapStyle(Qt.PenCapStyle.RoundCap)

                painter.setPen(selection_pen)

                self.draw_primitive_geometry(
                    painter,
                    primitive
                )

            # Создаём перо с параметрами настоящего стиля.
            pen = self.create_style_pen(style, painter)
            painter.setPen(pen)

            # Специальные режимы отображения отрезков.
            if isinstance(primitive, Segment):

                x1, y1 = self.world_to_screen(primitive.start)
                x2, y2 = self.world_to_screen(primitive.end)

                # Волнистая линия.
                if style.render_mode == "wavy":
                    self.draw_wavy_segment(
                        painter,
                        x1, y1,
                        x2, y2
                    )

                elif style.render_mode == "break":
                    self.draw_break_segment(
                        painter,
                        x1, y1,
                        x2, y2
                    )

                else:
                    self.draw_primitive_geometry(
                        painter,
                        primitive
                    )

            else:
                self.draw_primitive_geometry(
                    painter,
                    primitive
                )


    def draw_primitive_geometry(self, painter, primitive):
        """Отображает геометрию конкретного примитива."""

        if isinstance(primitive, Segment):

            # Переводим обе точки в экранные координаты.
            x1, y1 = self.world_to_screen(primitive.start)
            x2, y2 = self.world_to_screen(primitive.end)

            painter.drawLine(
                round(x1),
                round(y1),
                round(x2),
                round(y2)
            )
        #Отрисовка окружностей
        elif isinstance(primitive, Circle):

            # Переводим центр окружности в экранные координаты.
            center_x, center_y = self.world_to_screen(
                primitive.center
            )

            # Получаем текущий масштаб рабочей области.
            scale = self.pixels_per_unit * self.zoom

            # Переводим радиус из мировых координат в экранные.
            screen_radius = primitive.radius * scale

            # Сохраняем состояние Painter.
            painter.save()

            # Отключаем заливку.
            painter.setBrush(Qt.BrushStyle.NoBrush)

            # Рисуем только контур окружности.
            painter.drawEllipse(
                QPointF(center_x, center_y),
                screen_radius,
                screen_radius
            )

            # Восстанавливаем состояние Painter.
            painter.restore()
            
        #Отрисовка дуг
        elif isinstance(primitive, Arc):

            # Переводим центр дуги в экранные координаты.
            center_x, center_y = self.world_to_screen(
                primitive.center
            )

            # Получаем текущий масштаб рабочей области.
            scale = self.pixels_per_unit * self.zoom

            # Переводим радиус дуги в экранные координаты.
            screen_radius = primitive.radius * scale

            # Определяем прямоугольник, описывающий окружность дуги.
            arc_rect = QRectF(
                center_x - screen_radius,
                center_y - screen_radius,
                screen_radius * 2,
                screen_radius * 2
            )

            # Переводим углы из радиан в градусы.
            start_angle = math.degrees(primitive.start_angle)
            sweep_angle = math.degrees(primitive.sweep_angle)

            # Создаём путь для отрисовки дуги.
            path = QPainterPath()

            # Указываем начальную точку дуги.
            path.arcMoveTo(
                arc_rect,
                start_angle
            )

            # Строим дугу с учётом направления.
            path.arcTo(
                arc_rect,
                start_angle,
                sweep_angle
            )

            # Сохраняем состояние Painter.
            painter.save()

            # Отключаем заливку.
            painter.setBrush(Qt.BrushStyle.NoBrush)

            # Отображаем дугу.
            painter.drawPath(path)

            # Восстанавливаем состояние Painter.
            painter.restore()
        #Отрисовка прямоугольников
        elif isinstance(primitive, Rectangle):

            # Получаем точки контура прямоугольника.
            outline_points = primitive.get_outline_points()

            # Создаём путь для отрисовки контура.
            path = QPainterPath()

            # Переводим первую точку в экранные координаты.
            first_x, first_y = self.world_to_screen(
                outline_points[0]
            )

            # Начинаем построение контура.
            path.moveTo(first_x, first_y)

            # Последовательно соединяем остальные точки.
            for point in outline_points[1:]:

                x, y = self.world_to_screen(point)

                path.lineTo(x, y)

            # Замыкаем контур.
            path.closeSubpath()

            # Сохраняем состояние Painter.
            painter.save()

            # Отключаем заливку.
            painter.setBrush(Qt.BrushStyle.NoBrush)

            # Рисуем прямоугольник.
            painter.drawPath(path)

            # Восстанавливаем состояние Painter.
            painter.restore()
        #отрисовка эллипсов
        elif isinstance(primitive, Ellipse):

            # Переводим центр эллипса в экранные координаты.
            center_x, center_y = self.world_to_screen(
                primitive.center
            )

            # Получаем текущий масштаб рабочей области.
            scale = self.pixels_per_unit * self.zoom

            # Переводим полуоси эллипса в экранные координаты.
            radius_x = primitive.radius_x * scale
            radius_y = primitive.radius_y * scale

            # Создаём прямоугольник, описывающий эллипс.
            ellipse_rect = QRectF(
                center_x - radius_x,
                center_y - radius_y,
                radius_x * 2,
                radius_y * 2
            )

            # Сохраняем состояние Painter.
            painter.save()

            # Отключаем заливку.
            painter.setBrush(Qt.BrushStyle.NoBrush)

            # Рисуем эллипс.
            painter.drawEllipse(ellipse_rect)

            # Восстанавливаем состояние Painter.
            painter.restore()
        #отрисовка многоугольников
        elif isinstance(primitive, Polygon):

            # Получаем вершины многоугольника.
            vertices = primitive.vertices

            if not vertices:
                return

            # Создаём путь для отрисовки.
            path = QPainterPath()

            # Переводим первую вершину в экранные координаты.
            first_x, first_y = self.world_to_screen(vertices[0])

            # Начинаем построение контура.
            path.moveTo(first_x, first_y)

            # Последовательно соединяем остальные вершины.
            for point in vertices[1:]:

                x, y = self.world_to_screen(point)

                path.lineTo(x, y)

            # Замыкаем контур.
            path.closeSubpath()

            # Сохраняем состояние Painter.
            painter.save()

            # Отключаем заливку.
            painter.setBrush(Qt.BrushStyle.NoBrush)

            # Рисуем многоугольник.
            painter.drawPath(path)

            # Восстанавливаем состояние Painter.
            painter.restore()
            
        elif isinstance(primitive, Spline):

            # Получаем точки построенной кривой.
            curve_points = primitive.get_curve_points()

            if len(curve_points) < 2:
                return

            # Создаём путь для отрисовки.
            path = QPainterPath()

            # Переводим первую точку в экранные координаты.
            first_x, first_y = self.world_to_screen(
                curve_points[0]
            )

            # Начинаем построение кривой.
            path.moveTo(first_x, first_y)

            # Последовательно соединяем точки кривой.
            for point in curve_points[1:]:

                x, y = self.world_to_screen(point)

                path.lineTo(x, y)

            # Сохраняем состояние Painter.
            painter.save()

            # Отключаем заливку.
            painter.setBrush(Qt.BrushStyle.NoBrush)

            # Отображаем сплайн.
            painter.drawPath(path)

            # Восстанавливаем состояние Painter.
            painter.restore()




    def draw_break_segment(self, painter, x1, y1, x2, y2):
        """Отображает сплошную тонкую линию с изломами."""

        # Определяем длину исходного отрезка.
        dx = x2 - x1
        dy = y2 - y1
        length = math.hypot(dx, dy)

        if length == 0:
            return

        # Определяем направление отрезка.
        direction_x = dx / length
        direction_y = dy / length

        # Определяем перпендикулярное направление.
        normal_x = -direction_y
        normal_y = direction_x

        # Переводим параметры из миллиметров в пиксели.
        dpi = painter.device().logicalDpiX()

        amplitude = 1.0 * dpi / 25.4
        period = 12.0 * dpi / 25.4

        # Определяем количество повторяющихся изломов.
        break_count = max(1, round(length / period))

        # Создаём путь линии.
        path = QPainterPath()
        path.moveTo(x1, y1)

        # Чередуем смещение вверх и вниз.
        for i in range(1, break_count * 2):

            t = i / (break_count * 2)

            distance = t * length

            if i % 2 == 1:
                offset = amplitude
            else:
                offset = -amplitude

            x = (
                x1
                + direction_x * distance
                + normal_x * offset
            )

            y = (
                y1
                + direction_y * distance
                + normal_y * offset
            )

            path.lineTo(x, y)

        # Завершаем линию в конечной точке отрезка.
        path.lineTo(x2, y2)

        # Рисуем только контур, без заливки.
        painter.save()
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)
        painter.restore()
            
    def draw_wavy_segment(self, painter, x1, y1, x2, y2):
        """Отображает сплошную волнистую линию."""

        # Определяем длину исходного отрезка в экранных координатах.
        dx = x2 - x1
        dy = y2 - y1
        length = math.hypot(dx, dy)

        if length == 0:
            return

        # Определяем единичный вектор направления отрезка.
        direction_x = dx / length
        direction_y = dy / length

        # Определяем перпендикулярное направление.
        normal_x = -direction_y
        normal_y = direction_x

        # Переводим параметры волны из миллиметров в пиксели.
        dpi = painter.device().logicalDpiX()

        amplitude = 0.8 * dpi / 25.4
        wavelength = 6.0 * dpi / 25.4

        # Подбираем количество полных волн по длине отрезка.
        wave_count = max(1, round(length / wavelength))

        # Создаём путь волнистой линии.
        path = QPainterPath()
        path.moveTo(x1, y1)

        # Чем больше точек на одну волну, тем плавнее линия.
        points_per_wave = 24
        total_points = wave_count * points_per_wave

        for i in range(1, total_points + 1):

            t = i / total_points

            # Положение точки вдоль исходного отрезка.
            distance = t * length

            # Смещение относительно прямой по синусоиде.
            offset = amplitude * math.sin(
                2 * math.pi * wave_count * t
            )

            # Получаем координаты очередной точки волны.
            x = (
                x1
                + direction_x * distance
                + normal_x * offset
            )

            y = (
                y1
                + direction_y * distance
                + normal_y * offset
            )

            path.lineTo(x, y)

        # Отображаем полученную линию.
        # Сохраняем текущие настройки художника.
        painter.save()

        # Запрещаем заливку области под волнистой линией.
        painter.setBrush(Qt.BrushStyle.NoBrush)

        # Отображаем только контур волнистой линии.
        painter.drawPath(path)

        # Восстанавливаем предыдущие настройки художника.
        painter.restore()
        
    
    def create_style_pen(self, style, painter):
        """Создаёт QPen на основе параметров стиля линии."""

        # Получаем DPI устройства, на котором выполняется отрисовка.
        # Получаем DPI устройства, на котором выполняется отрисовка.
        dpi = painter.device().logicalDpiX()
        
        # Переводим толщину линии из миллиметров в пиксели.
        thickness_px = style.thickness * dpi / 25.4

        pen = QPen(QColor(self.segment_color))

        # Устанавливаем толщину линии.
        pen.setWidthF(thickness_px)

        # Толщина пера не должна зависеть от преобразований Painter.
        pen.setCosmetic(True)

        # Используем плоские окончания линий.
        pen.setCapStyle(Qt.PenCapStyle.FlatCap)

        # Сплошная линия.
        if style.render_mode == "solid":
            pen.setStyle(Qt.PenStyle.SolidLine)

        # Штриховая, штрихпунктирная и штрихпунктирная
        # с двумя точками.
        elif style.render_mode in (
            "dashed",
            "dash_dot",
            "dash_dot_dot"
        ):
            pattern = []

            # Переводим длины штрихов и промежутков
            # из миллиметров в единицы ширины пера.
            for value in style.dash_pattern:
                pattern.append(
                    (value * dpi / 25.4) / thickness_px
                )

            pen.setStyle(Qt.PenStyle.CustomDashLine)
            pen.setDashPattern(pattern)

        # Волнистая линия и линия с изломами
        # будут реализованы отдельной геометрической отрисовкой.
        elif style.render_mode in ("wavy", "break"):
            pen.setStyle(Qt.PenStyle.SolidLine)

        return pen

    
    def draw_snap_marker(self, painter):
        """Отображает маркер найденной объектной привязки."""

        if self.current_snap is None:
            return

        point = self.current_snap["point"]
        snap_type = self.current_snap["type"]

        # Переводим точку в экранные координаты.
        # Поворот уже применяется самим Painter в paintEvent().
        x, y = self.world_to_screen(point)

        painter.save()

        pen = QPen(QColor("#F59E0B"), 2)
        painter.setPen(pen)
        painter.setBrush(QColor("#FFFFFF"))

        # Конечная точка — квадрат.
        if snap_type == "endpoint":
            painter.drawRect(
                round(x - 5),
                round(y - 5),
                10,
                10
            )

        # Середина — треугольник.
        elif snap_type == "midpoint":
            path = QPainterPath()
            path.moveTo(x, y - 6)
            path.lineTo(x + 6, y + 5)
            path.lineTo(x - 6, y + 5)
            path.closeSubpath()

            painter.drawPath(path)

        # Центр — ромб.
        elif snap_type == "center":
            path = QPainterPath()
            path.moveTo(x, y - 7)
            path.lineTo(x + 7, y)
            path.lineTo(x, y + 7)
            path.lineTo(x - 7, y)
            path.closeSubpath()

            painter.drawPath(path)

        # Квадрант — окружность.
        elif snap_type == "quadrant":
            painter.drawEllipse(
                QPointF(x, y),
                5,
                5
            )

        # Контрольная точка сплайна — крестик.
        elif snap_type == "control_point":
            painter.drawLine(
                round(x - 5), round(y),
                round(x + 5), round(y)
            )
            painter.drawLine(
                round(x), round(y - 5),
                round(x), round(y + 5)
            )
        # Пересечение — крестик с диагональными линиями.
        elif snap_type == "intersection":
            painter.drawLine(
                round(x - 6), round(y - 6),
                round(x + 6), round(y + 6)
            )
            painter.drawLine(
                round(x - 6), round(y + 6),
                round(x + 6), round(y - 6)
            )
            
        # Перпендикуляр — квадрат с точкой внутри.
        elif snap_type == "perpendicular":
            painter.drawRect(
                round(x - 6),
                round(y - 6),
                12,
                12
            )
            painter.drawPoint(
                QPointF(x, y)
            )
            
        
        # Касательная — крестик с боковыми штрихами.
        elif snap_type == "tangent":
            painter.drawLine(
                round(x - 5), round(y - 5),
                round(x + 5), round(y + 5)
            )
            painter.drawLine(
                round(x - 5), round(y + 5),
                round(x + 5), round(y - 5)
            )

            painter.drawLine(
                round(x - 8), round(y),
                round(x - 5), round(y)
            )
            painter.drawLine(
                round(x + 5), round(y),
                round(x + 8), round(y)
            )


        painter.restore()

        
    def draw_preview(self, painter):
        """Рисует предварительное изображение создаваемого примитива."""

        if self.mouse_position is None:
            return

        # Получаем текущую точку курсора с учётом привязки.
        if self.current_snap is not None:
            current_point = self.current_snap["point"]
        else:
            current_point = self.screen_to_world(
                self.mouse_position.x(),
                self.mouse_position.y()
            )

        # Пунктирное перо предварительной отрисовки.
        pen = QPen(
            QColor(self.preview_color),
            2,
            Qt.PenStyle.DashLine
        )
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        # Преобразование мировой точки в экранную.
        def to_screen(point):
            x, y = self.world_to_screen(point)
            return QPointF(x, y)

        # -----------------------------------------------
        # Отрезок.
        # -----------------------------------------------
        if self.current_tool == "segment" and self.start_point is not None:
            painter.drawLine(
                to_screen(self.start_point),
                to_screen(current_point)
            )

        # -----------------------------------------------
        # Окружность.
        # -----------------------------------------------
        elif self.current_tool == "circle":

            method = (
                self.current_creation_method
                or "center_radius"
            )

            preview_circle = None

            # Центр и радиус.
            if method == "center_radius" and self.start_point is not None:

                radius = math.hypot(
                    current_point.x - self.start_point.x,
                    current_point.y - self.start_point.y
                )

                preview_circle = Circle(
                    self.start_point,
                    radius
                )

            # Центр и диаметр.
            elif method == "center_diameter" and self.start_point is not None:

                diameter = math.hypot(
                    current_point.x - self.start_point.x,
                    current_point.y - self.start_point.y
                )

                preview_circle = Circle(
                    self.start_point,
                    diameter / 2
                )

            # Две точки — концы диаметра.
            elif method == "two_points":

                if len(self.creation_points) == 1:
                    first = self.creation_points[0]

                    center = Point(
                        (first.x + current_point.x) / 2,
                        (first.y + current_point.y) / 2
                    )

                    radius = math.hypot(
                        current_point.x - first.x,
                        current_point.y - first.y
                    ) / 2

                    preview_circle = Circle(center, radius)

            # Три точки на окружности.
            elif method == "three_points":

                if len(self.creation_points) == 2:
                    preview_circle = self.create_circle_from_three_points(
                        self.creation_points[0],
                        self.creation_points[1],
                        current_point
                    )

            if preview_circle is not None:
                center_screen = to_screen(preview_circle.center)

                radius_screen = (
                    preview_circle.radius
                    * self.pixels_per_unit
                    * self.zoom
                )

                painter.drawEllipse(
                    center_screen,
                    radius_screen,
                    radius_screen
                )

        # -----------------------------------------------
        # Прямоугольник.
        # -----------------------------------------------
        elif self.current_tool == "rectangle" and self.start_point is not None:
            first = to_screen(self.start_point)
            second = to_screen(current_point)

            painter.drawRect(
                QRectF(first, second).normalized()
            )

        # -----------------------------------------------
        # Эллипс.
        # -----------------------------------------------
        elif self.current_tool == "ellipse":
            if len(self.creation_points) == 1:
                center = self.creation_points[0]

                radius_x = abs(current_point.x - center.x)
                radius_x_screen = (
                    radius_x * self.pixels_per_unit * self.zoom
                )

                center_screen = to_screen(center)

                painter.drawEllipse(
                    center_screen,
                    radius_x_screen,
                    2
                )

            elif len(self.creation_points) == 2:
                center = self.creation_points[0]
                axis_x = self.creation_points[1]

                radius_x = abs(axis_x.x - center.x)
                radius_y = abs(current_point.y - center.y)

                center_screen = to_screen(center)

                painter.drawEllipse(
                    center_screen,
                    radius_x * self.pixels_per_unit * self.zoom,
                    radius_y * self.pixels_per_unit * self.zoom
                )

        # -----------------------------------------------
        # Дуга.
        # -----------------------------------------------
        elif self.current_tool == "arc":
            if len(self.creation_points) == 1:
                # Пока показываем отрезок от первой точки до курсора.
                painter.drawLine(
                    to_screen(self.creation_points[0]),
                    to_screen(current_point)
                )

            elif len(self.creation_points) == 2:
                # Показываем предварительную дугу через три точки.
                try:
                    preview_arc = Arc.from_three_points(
                        self.creation_points[0],
                        self.creation_points[1],
                        current_point
                    )

                    if preview_arc is not None:
                        points = preview_arc.get_intersection_segments()

                        for start, end in points:
                            painter.drawLine(
                                to_screen(start),
                                to_screen(end)
                            )

                except (ValueError, ZeroDivisionError):
                    pass

        # -----------------------------------------------
        # Многоугольник.
        # -----------------------------------------------
        elif self.current_tool == "polygon" and self.start_point is not None:
            radius = math.hypot(
                current_point.x - self.start_point.x,
                current_point.y - self.start_point.y
            )

            if radius > 0:
                preview_polygon = Polygon(
                    self.start_point,
                    radius,
                    sides=5
                )

                vertices = preview_polygon.vertices

                for index in range(len(vertices)):
                    start = vertices[index]
                    end = vertices[(index + 1) % len(vertices)]

                    painter.drawLine(
                        to_screen(start),
                        to_screen(end)
                    )

        # -----------------------------------------------
        # Сплайн.
        # -----------------------------------------------
        elif self.current_tool == "spline" and self.creation_points:
            preview_points = list(self.creation_points)
            preview_points.append(current_point)

            if len(preview_points) >= 2:
                preview_spline = Spline(preview_points)

                curve_points = preview_spline.get_curve_points()

                for index in range(len(curve_points) - 1):
                    painter.drawLine(
                        to_screen(curve_points[index]),
                        to_screen(curve_points[index + 1])
                    )
        
    def mousePressEvent(self, event):
        """Обрабатывает щелчки мыши."""

        # Средняя кнопка мыши работает всегда.
        # Левая кнопка работает при выбранном Hand.
        if (
            event.button() == Qt.MouseButton.MiddleButton
            or (
                event.button() == Qt.MouseButton.LeftButton
                and self.navigation_tool == "hand"
            )
        ):
            self.is_panning = True
            self.last_mouse_pos = event.position()
            self.pan_button = event.button()

            self.setCursor(Qt.CursorShape.ClosedHandCursor)

            event.accept()
            return

        # Инструменты реагируют только на левую кнопку.
        if event.button() != Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)
            return

        # Получаем точку с учётом объектной привязки.
        self.update_object_snap(
            event.position().x(),
            event.position().y()
        )

        if self.current_snap is not None:
            point = self.current_snap["point"]
        else:
            point = self.screen_to_world(
                event.position().x(),
                event.position().y()
            )

        # -----------------------------------------------
        # Инструмент «Отрезок».
        # -----------------------------------------------
        if self.current_tool == "segment":

            if self.start_point is None:
                self.start_point = point
                self.mouse_position = event.position()
            else:
                segment = Segment(
                    self.start_point,
                    point,
                    style_id=self.current_style_id
                )

                self.add_segment(segment)

                self.start_point = None
                self.mouse_position = None

                self.segment_created.emit(segment)

            self.update()
            event.accept()
            return

                # -----------------------------------------------
        # Инструмент «Окружность».
        # -----------------------------------------------
        if self.current_tool == "circle":

            method = (
                self.current_creation_method
                or "center_radius"
            )

            # -------------------------------------------
            # Центр и радиус.
            # Центр + точка на окружности.
            # -------------------------------------------
            if method == "center_radius":

                if self.start_point is None:
                    self.start_point = point
                    self.mouse_position = event.position()

                else:
                    radius = math.hypot(
                        point.x - self.start_point.x,
                        point.y - self.start_point.y
                    )

                    if radius > 0:
                        circle = Circle(
                            self.start_point,
                            radius,
                            style_id=self.current_style_id
                        )
                        self.add_primitive(circle)

                    self.start_point = None
                    self.mouse_position = None

            # -------------------------------------------
            # Центр и диаметр.
            # -------------------------------------------
            elif method == "center_diameter":

                if self.start_point is None:
                    self.start_point = point
                    self.mouse_position = event.position()

                else:
                    diameter = math.hypot(
                        point.x - self.start_point.x,
                        point.y - self.start_point.y
                    )

                    radius = diameter / 2

                    if radius > 0:
                        circle = Circle(
                            self.start_point,
                            radius,
                            style_id=self.current_style_id
                        )
                        self.add_primitive(circle)

                    self.start_point = None
                    self.mouse_position = None

            # -------------------------------------------
            # Две точки — концы диаметра.
            # -------------------------------------------
            elif method == "two_points":

                self.creation_points.append(point)
                self.mouse_position = event.position()

                if len(self.creation_points) == 2:
                    first = self.creation_points[0]
                    second = self.creation_points[1]

                    center = Point(
                        (first.x + second.x) / 2,
                        (first.y + second.y) / 2
                    )

                    radius = math.hypot(
                        second.x - first.x,
                        second.y - first.y
                    ) / 2

                    if radius > 0:
                        circle = Circle(
                            center,
                            radius,
                            style_id=self.current_style_id
                        )
                        self.add_primitive(circle)

                    self.creation_points.clear()
                    self.mouse_position = None

            # -------------------------------------------
            # Три точки на окружности.
            # -------------------------------------------
            elif method == "three_points":

                self.creation_points.append(point)
                self.mouse_position = event.position()

                if len(self.creation_points) == 3:
                    circle = self.create_circle_from_three_points(
                        self.creation_points[0],
                        self.creation_points[1],
                        self.creation_points[2]
                    )

                    if circle is not None:
                        self.add_primitive(circle)

                    self.creation_points.clear()
                    self.mouse_position = None

            self.current_snap = None
            self.update()
            event.accept()
            return
        # -----------------------------------------------
        # Инструмент «Прямоугольник».
        # Две противоположные вершины.
        # -----------------------------------------------
        if self.current_tool == "rectangle":

            if self.start_point is None:
                self.start_point = point
                self.mouse_position = event.position()
            else:
                rectangle = Rectangle(
                    self.start_point,
                    point,
                    style_id=self.current_style_id
                )

                self.add_primitive(rectangle)

                self.start_point = None
                self.mouse_position = None
                self.current_snap = None

            self.update()
            event.accept()
            return

        # -----------------------------------------------
        # Инструмент «Эллипс».
        # Центр, радиус X, радиус Y.
        # -----------------------------------------------
        if self.current_tool == "ellipse":

            if len(self.creation_points) == 0:
                # Первый щелчок задаёт центр.
                self.creation_points.append(point)

            elif len(self.creation_points) == 1:
                # Второй щелчок задаёт горизонтальную полуось.
                center = self.creation_points[0]

                axis_x_point = Point(
                    point.x,
                    center.y
                )

                self.creation_points.append(axis_x_point)

            elif len(self.creation_points) == 2:
                # Третий щелчок задаёт вертикальную полуось.
                center = self.creation_points[0]

                axis_y_point = Point(
                    center.x,
                    point.y
                )

                ellipse = Ellipse(
                    center,
                    self.creation_points[1],
                    axis_y_point,
                    style_id=self.current_style_id
                )

                self.add_primitive(ellipse)

                self.creation_points.clear()
                self.mouse_position = None
                self.current_snap = None

            self.update()
            event.accept()
            return
        # -----------------------------------------------
        # Инструмент «Дуга».
        # Три точки: начало, промежуточная, конец.
        # -----------------------------------------------
        if self.current_tool == "arc":

            self.creation_points.append(point)
            self.mouse_position = event.position()

            if len(self.creation_points) == 3:
                arc = Arc.from_three_points(
                    self.creation_points[0],
                    self.creation_points[1],
                    self.creation_points[2],
                    style_id=self.current_style_id
                )

                if arc is not None:
                    self.add_primitive(arc)

                self.creation_points.clear()
                self.mouse_position = None
                self.current_snap = None

            self.update()
            event.accept()
            return

        # -----------------------------------------------
        # Инструмент «Многоугольник».
        # Центр и точка, задающая радиус.
        # Пока используется пятиугольник.
        # -----------------------------------------------
        if self.current_tool == "polygon":

            if self.start_point is None:
                self.start_point = point
                self.mouse_position = event.position()
            else:
                radius = math.hypot(
                    point.x - self.start_point.x,
                    point.y - self.start_point.y
                )

                if radius > 0:
                    polygon = Polygon(
                        self.start_point,
                        radius,
                        sides=5,
                        style_id=self.current_style_id
                    )

                    self.add_primitive(polygon)

                self.start_point = None
                self.mouse_position = None
                self.current_snap = None

            self.update()
            event.accept()
            return

        # -----------------------------------------------
        # Инструмент «Сплайн».
        # Точки добавляются последовательными щелчками.
        # Завершение — двойным щелчком.
        # -----------------------------------------------
        if self.current_tool == "spline":

            self.creation_points.append(point)
            self.mouse_position = event.position()

            self.update()
            event.accept()
            return

        # -----------------------------------------------
        # Инструмент «Удалить».
        # -----------------------------------------------
        if self.current_tool == "delete":

            deleted = self.delete_primitive_at(
                event.position().x(),
                event.position().y()
            )

            if deleted:
                self.segment_deleted.emit()

            event.accept()
            return

        # -----------------------------------------------
        # Выделение примитивов.
        # -----------------------------------------------
        # add_to_selection = bool(
        #     event.modifiers()
        #     & Qt.KeyboardModifier.ShiftModifier
        # )

        # self.select_primitive_at(
        #     event.position().x(),
        #     event.position().y(),
        #     add_to_selection
        # )

        # event.accept()

        if self.current_tool is None:
            add_to_selection = bool(
                event.modifiers()
                & Qt.KeyboardModifier.ShiftModifier
            )

            self.select_primitive_at(
                event.position().x(),
                event.position().y(),
                add_to_selection
            )

        event.accept()
        
    def mouseDoubleClickEvent(self, event):
        """Завершает построение сплайна двойным щелчком."""

        if (
            self.current_tool == "spline"
            and event.button() == Qt.MouseButton.LeftButton
        ):
            if len(self.creation_points) >= 2:
                spline = Spline(
                    self.creation_points,
                    style_id=self.current_style_id
                )

                self.add_primitive(spline)

            self.creation_points.clear()
            self.mouse_position = None
            self.current_snap = None

            self.update()
            event.accept()
            return

        super().mouseDoubleClickEvent(event)

    def mouseMoveEvent(self, event):
        """Обрабатывает движение мыши и перемещение рабочей области."""

        # Перемещение рабочей области.
        if (
            self.is_panning
            and self.last_mouse_pos is not None
        ):
            delta = event.position() - self.last_mouse_pos

            angle_rad = math.radians(-self.view_rotation)

            delta_x = (
                delta.x() * math.cos(angle_rad)
                - delta.y() * math.sin(angle_rad)
            )

            delta_y = (
                delta.x() * math.sin(angle_rad)
                + delta.y() * math.cos(angle_rad)
            )

            self.origin_x += delta_x
            self.origin_y += delta_y

            world_point = self.screen_to_world(
                event.position().x(),
                event.position().y()
            )

            self.cursor_position_changed.emit(
                world_point.x,
                world_point.y
            )

            self.last_mouse_pos = event.position()

            self.current_snap = None
            self.snap_manager.clear()

            self.update()
            event.accept()
            return

        # Инструменты, которым нужны объектные привязки.
        drawing_tools = (
            "segment",
            "circle",
            "arc",
            "rectangle",
            "ellipse",
            "polygon",
            "spline"
        )

        if (
            self.current_tool in drawing_tools
            and self.navigation_tool != "hand"
        ):
            self.update_object_snap(
                event.position().x(),
                event.position().y()
            )
        else:
            self.current_snap = None
            self.snap_manager.clear()

        # Обновляем положение курсора для предварительного построения.
        if (
            self.current_tool in drawing_tools
            and (
                self.start_point is not None
                or self.creation_points
            )
        ):
            self.mouse_position = event.position()

        self.update()

        world_point = self.screen_to_world(
            event.position().x(),
            event.position().y()
        )

        self.cursor_position_changed.emit(
            world_point.x,
            world_point.y
        )

        super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event):
        """Завершает перемещение рабочей области."""

        # Проверяем, отпущена ли кнопка, которой начали перемещение.
        if (
            self.is_panning
            and event.button() == self.pan_button
        ):
            self.is_panning = False
            self.last_mouse_pos = None
            self.pan_button = None

            # Возвращаем курсор в зависимости от активного инструмента.
            if self.navigation_tool == "hand":
                self.setCursor(Qt.CursorShape.OpenHandCursor)

            elif self.current_tool == "segment":
                self.setCursor(Qt.CursorShape.CrossCursor)

            else:
                self.setCursor(Qt.CursorShape.ArrowCursor)

            event.accept()
            return

        super().mouseReleaseEvent(event)


    def delete_primitive_at(self, mouse_x, mouse_y):
        """Удаляет ближайший к курсору геометрический примитив."""

        # Переводим координаты курсора обратно в систему
        # координат до поворота вида.
        mouse_x, mouse_y = self.rotate_screen_point(
            mouse_x,
            mouse_y,
            -self.view_rotation
        )

        # Переводим координаты курсора в мировые координаты.
        point = self.screen_to_world(mouse_x, mouse_y)

        # Допустимое расстояние от курсора до контура.
        tolerance = 8 / (self.pixels_per_unit * self.zoom)

        # Ищем примитив, начиная с последнего нарисованного.
        for primitive in reversed(self.primitives):

            if primitive.contains(point, tolerance):

                # Удаляем найденный примитив.
                self.primitives.remove(primitive)

                # Убираем его из списка выделенных объектов.
                if primitive in self.selected_primitives:
                    self.selected_primitives.remove(primitive)

                    self.selection_changed.emit(
                        list(self.selected_primitives)
                    )

                self.update()
                return True

        return False
        
    def select_primitive_at(self, mouse_x, mouse_y, add_to_selection=False):
        """Выделяет геометрический примитив, на который нажал пользователь."""

        # Переводим координаты курсора обратно в систему
        # координат до поворота вида.
        mouse_x, mouse_y = self.rotate_screen_point(
            mouse_x,
            mouse_y,
            -self.view_rotation
        )

        # Переводим координаты курсора в мировые координаты.
        point = self.screen_to_world(mouse_x, mouse_y)

        # Допустимое расстояние от курсора до контура в мировых единицах.
        tolerance = 8 / (self.pixels_per_unit * self.zoom)

        nearest_primitive = None

        # Ищем примитив, на который попал курсор.
        # Проверяем в обратном порядке, чтобы сначала выбирать
        # объекты, нарисованные поверх остальных.
        for primitive in reversed(self.primitives):

            if primitive.contains(point, tolerance):
                nearest_primitive = primitive
                break

        # Если курсор не попал ни в один примитив.
        if nearest_primitive is None:

            if not add_to_selection and self.selected_primitives:
                self.selected_primitives.clear()
                self.selection_changed.emit([])

            self.update()
            return

        # Shift + щелчок: добавляем или убираем примитив.
        if add_to_selection:

            if nearest_primitive in self.selected_primitives:
                self.selected_primitives.remove(nearest_primitive)
            else:
                self.selected_primitives.append(nearest_primitive)

        # Обычный щелчок: оставляем выделенным только один примитив.
        else:
            self.selected_primitives = [nearest_primitive]

        self.selection_changed.emit(
            list(self.selected_primitives)
        )

        self.update()
    
    @staticmethod
    def point_to_segment_distance(
        px, py, x1, y1, x2, y2
    ):
        """Вычисляет расстояние от курсора до отрезка."""

        dx = x2 - x1
        dy = y2 - y1

        length_squared = dx * dx + dy * dy

        # Если отрезок вырожден в точку.
        if length_squared == 0:
            return (
                (px - x1) ** 2 + (py - y1) ** 2
            ) ** 0.5

        # Находим положение ближайшей точки на отрезке.
        t = (
            (px - x1) * dx + (py - y1) * dy
        ) / length_squared

        # Ограничиваем точку концами отрезка.
        t = max(0.0, min(1.0, t))

        closest_x = x1 + t * dx
        closest_y = y1 + t * dy

        # Возвращаем расстояние от курсора до ближайшей точки.
        return (
            (px - closest_x) ** 2
            + (py - closest_y) ** 2
        ) ** 0.5
        
    #self — обращение к текущему объекту DrawingArea.
    #factor — коэффициент изменения масштаба.
    #center_x — координата X точки, относительно которой масштабируем.
    #center_y — координата Y этой точки.
    def zoom_view(self, factor, center_x=None, center_y=None): #получает координаты курсора
        """Изменяет масштаб рабочей области относительно заданной точки."""
        #проверяем если центр рабочей области
        if self.origin_x is None or self.origin_y is None:
            self.origin_x = self.width() / 2
            self.origin_y = self.height() / 2

        # Если точка масштабирования не задана,
        # используем центр рабочей области.
        if center_x is None or center_y is None:
            center_x = self.width() / 2
            center_y = self.height() / 2

        # Учитываем поворот рабочей области.
        mouse_x, mouse_y = self.rotate_screen_point(
            center_x,
            center_y,
            -self.view_rotation
        )

        # Ограничиваем масштаб.
        new_zoom = max(0.1, min(5.0, self.zoom * factor))

        if new_zoom == self.zoom:
            return

        actual_factor = new_zoom / self.zoom

        # Компенсируем смещение относительно точки масштабирования.
        self.origin_x = (
            mouse_x - (mouse_x - self.origin_x) * actual_factor
        )

        self.origin_y = (
            mouse_y - (mouse_y - self.origin_y) * actual_factor
        )

        self.zoom = new_zoom
        self.update()
        self.view_changed.emit()
        
    def wheelEvent(self, event):
        """Обрабатывает прокручивание: перемещение или масштабирование."""

        if self.origin_x is None or self.origin_y is None:
            self.origin_x = self.width() / 2
            self.origin_y = self.height() / 2

        # Если выбран Hand, прокручивание перемещает рабочую область.
        if self.navigation_tool == "hand":

            # Получаем смещение от тачпада или колёсика.
            delta = event.pixelDelta()

            # Если пиксельного смещения нет, используем угловое.
            if delta.isNull():
                delta = event.angleDelta() / 2

            # Перемещаем рабочую область.
            self.origin_x += delta.x()
            self.origin_y += delta.y()

            self.update()
            self.view_changed.emit()
            event.accept()
            return

        # Если Hand не выбран, выполняем масштабирование.
        if event.angleDelta().y() > 0:
            factor = 1.15
        else:
            factor = 1 / 1.15

        # Масштабируем относительно положения курсора.
        self.zoom_view(
            factor,
            event.position().x(),
            event.position().y()
        )

        event.accept()
        
    def rotate_view(self, angle):
        """Непосредственно функция Rotate. Поворачивает рабочую область на заданный угол."""

        # Изменяем текущий угол поворота.
        self.view_rotation += angle

        # Ограничиваем значение угла диапазоном от 0 до 360.
        self.view_rotation %= 360

        # Запрашиваем перерисовку рабочей области.
        self.update()
        self.view_changed.emit()
    
    def snap_rotation(self, direction):
        """Привязывает угол поворота к ближайшему углу 90° с учётом направления."""

        # Получаем текущий угол в диапазоне от 0 до 360°.
        angle = self.view_rotation % 360

        # Поворот направо — к следующему углу, кратному 90°.
        if direction > 0:
            target_angle = (math.floor(angle / 90) + 1) * 90

        # Поворот налево — к предыдущему углу, кратному 90°.
        else:
            target_angle = (math.ceil(angle / 90) - 1) * 90

        self.view_rotation = target_angle % 360
        self.update()
        
    # def keyPressEvent(self, event):
    #     """Обрабатывает нажатие клавиш."""

    #     if event.key() == Qt.Key.Key_Shift:
    #         self.snap_rotation()

    #     else:
    #         super().keyPressEvent(event)


    # def keyReleaseEvent(self, event):
    #     """Обрабатывает отпускание клавиш."""

    #     super().keyReleaseEvent(event)
    def fit_all(self):
        """Подбирает масштаб и положение для отображения всех примитивов."""

        # Если примитивов нет, ничего не делаем.
        if not self.primitives:
            return

        # Общий список точек для определения границ чертежа.
        points = []

        # Собираем точки каждого геометрического примитива.
        for primitive in self.primitives:

            # Отрезок.
            if isinstance(primitive, Segment):
                points.extend([
                    primitive.start,
                    primitive.end
                ])

            # Окружность.
            elif isinstance(primitive, Circle):
                points.extend(primitive.get_snap_points())

            # Дуга.
            elif isinstance(primitive, Arc):

                # Получаем точки вдоль дуги.
                # Это позволяет учитывать её реальные границы.
                segments_count = 100

                for i in range(segments_count + 1):

                    angle = (
                        primitive.start_angle
                        + primitive.sweep_angle * i / segments_count
                    )

                    points.append(
                        Point(
                            primitive.center.x
                            + primitive.radius * math.cos(angle),
                            primitive.center.y
                            + primitive.radius * math.sin(angle)
                        )
                    )

            # Прямоугольник.
            elif isinstance(primitive, Rectangle):
                points.extend(primitive.get_outline_points())

            # Эллипс.
            elif isinstance(primitive, Ellipse):
                points.extend(primitive.get_snap_points())

            # Многоугольник.
            elif isinstance(primitive, Polygon):
                points.extend(primitive.vertices)

            # Сплайн.
            elif isinstance(primitive, Spline):
                points.extend(primitive.get_curve_points())

        # Если точки не удалось получить, завершаем выполнение.
        if not points:
            return
        
        # for point in points:
        #     if not isinstance(point, Point):
        #         print("Необычный формат точки:", repr(point))
        # Приводим все координаты к объектам Point.
        # Приводим все элементы к объектам Point.
        normalized_points = []

        for point in points:

            if isinstance(point, Point):
                normalized_points.append(point)

            elif (
                isinstance(point, tuple)
                and len(point) == 2
                and isinstance(point[1], Point)
            ):
                # Формат привязки: (название привязки, Point).
                normalized_points.append(point[1])

            elif isinstance(point, (tuple, list)) and len(point) == 2:
                # Формат координат: (x, y).
                normalized_points.append(Point(point[0], point[1]))

        points = normalized_points
        # Находим границы чертежа.
        min_x = min(point.x for point in points)
        max_x = max(point.x for point in points)

        min_y = min(point.y for point in points)
        max_y = max(point.y for point in points)

        # Находим центр чертежа.
        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2

        # Переводим угол поворота в радианы.
        angle = math.radians(self.view_rotation)

        cos_angle = math.cos(angle)
        sin_angle = math.sin(angle)

        # Определяем границы чертежа с учётом поворота.
        rotated_points = []

        for point in points:

            dx = point.x - center_x
            dy = -(point.y - center_y)

            rotated_x = dx * cos_angle - dy * sin_angle
            rotated_y = dx * sin_angle + dy * cos_angle

            rotated_points.append((rotated_x, rotated_y))

        # Находим ширину и высоту повёрнутого чертежа.
        min_rotated_x = min(point[0] for point in rotated_points)
        max_rotated_x = max(point[0] for point in rotated_points)

        min_rotated_y = min(point[1] for point in rotated_points)
        max_rotated_y = max(point[1] for point in rotated_points)

        drawing_width = max_rotated_x - min_rotated_x
        drawing_height = max_rotated_y - min_rotated_y

        # Оставляем отступы от краёв рабочей области.
        margin = 60

        available_width = self.width() - 2 * margin
        available_height = self.height() - 2 * margin

        # Вычисляем подходящий масштаб.
        zoom_values = []

        if drawing_width > 0:
            zoom_values.append(
                available_width / (
                    drawing_width * self.pixels_per_unit
                )
            )

        if drawing_height > 0:
            zoom_values.append(
                available_height / (
                    drawing_height * self.pixels_per_unit
                )
            )

        # Если все точки совпадают, сохраняем текущий масштаб.
        if zoom_values:
            new_zoom = min(zoom_values)
        else:
            new_zoom = self.zoom

        # Учитываем допустимые пределы масштаба.
        self.zoom = max(0.01, min(5.0, new_zoom))

        # Центрируем чертёж.
        self.origin_x = (
            self.width() / 2
            - center_x * self.pixels_per_unit * self.zoom
        )

        self.origin_y = (
            self.height() / 2
            + center_y * self.pixels_per_unit * self.zoom
        )

        # Обновляем отображение.
        self.update()  
        
    def contextMenuEvent(self, event):
        """Создаёт контекстное меню навигации."""

        menu = QMenu(self)

        # Масштабирование.
        zoom_in_action = menu.addAction("Увеличить масштаб")
        zoom_out_action = menu.addAction("Уменьшить масштаб")

        menu.addSeparator()

        # Перемещение и отображение чертежа.
        hand_action = menu.addAction("Рука")
        fit_all_action = menu.addAction("Показать всё")
        reset_action = menu.addAction("Сбросить вид")

        menu.addSeparator()

        # Поворот рабочей области.
        rotate_left_action = menu.addAction("Повернуть влево")
        rotate_right_action = menu.addAction("Повернуть вправо")

        # Подключаем команды.
        zoom_in_action.triggered.connect(
            lambda: self.zoom_view(1.15)
        )

        zoom_out_action.triggered.connect(
            lambda: self.zoom_view(1 / 1.15)
        )

        hand_action.triggered.connect(
            self.hand_tool_requested.emit
        )

        fit_all_action.triggered.connect(self.fit_all)

        reset_action.triggered.connect(
            self.reset_view_requested.emit
        )

        rotate_left_action.triggered.connect(
            lambda: self.rotate_view(-15)
        )

        rotate_right_action.triggered.connect(
            lambda: self.rotate_view(15)
        )

        # Показываем меню в месте нажатия ПКМ.
        menu.exec(event.globalPos())