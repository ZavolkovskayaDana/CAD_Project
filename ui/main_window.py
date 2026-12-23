
import math

from PySide6.QtGui import QColor, QShortcut, QKeySequence, QGuiApplication, QIcon
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QFormLayout,
    QLabel,
    QTabWidget,
    QToolButton,
    QMenu,
    QLineEdit,
    QComboBox,
    QPushButton,
    QMessageBox,
    QSpinBox,
    QColorDialog,
    QGroupBox,
    QStackedWidget,
    QDoubleSpinBox,
    QCheckBox,
    QScrollArea,
    QSizePolicy,
)

from app.controller import Controller
from ui.tool_panel import ToolPanel
from ui.drawarea import DrawingArea

from geometry.point import Point
from geometry.circle import Circle
from geometry.arc import Arc
from geometry.rectangle import Rectangle
from geometry.ellipse import Ellipse
from geometry.polygon import Polygon
from geometry.spline import Spline

from geometry.segment import Segment
from geometry.coordinates import polar_to_cartesian
from PySide6.QtCore import Qt, Signal
from ui.navigation_panel import NavigationPanel
from styles.line_styles import LineStyleManager
from ui.line_style_dialog import LineStyleDialog, LineStylePreview

class MainWindow(QMainWindow):
    """Главное окно приложения САПР."""

    def __init__(self):
        super().__init__()

        self.controller = Controller()
        # Единый менеджер стилей линий для всего приложения.
        self.line_style_manager = LineStyleManager()

        # Текущий стиль для создания новых отрезков.
        self.current_style_id = "continuous_main"
        
        # Последний отрезок, параметры которого отображаются.
        #self.current_segment = None
        # Текущий примитив, параметры которого отображаются.
        self.current_primitive = None
        self.setWindowTitle("CAD — САПР")
        self.resize(1200, 800)

        # Основной контейнер окна.
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        # Верхняя панель.
        top_bar = self.create_top_bar()
        main_layout.addWidget(top_bar)


        # Основная область окна.
        content_layout = QHBoxLayout()
        main_layout.addLayout(content_layout)

        # Левая колонка с информацией и настройками.
        # Вся колонка помещена в область прокрутки, чтобы
        # элементы не сжимались при нехватке высоты окна.
        self.side_panel = self.create_side_panel()

        self.side_scroll_area = QScrollArea()
        self.side_scroll_area.setWidgetResizable(True)

        self.side_scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.side_scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.side_scroll_area.setFixedWidth(380)
        self.side_scroll_area.setWidget(self.side_panel)

        content_layout.addWidget(self.side_scroll_area)

        # Панель инструментов редактирования.
        self.tool_panel = ToolPanel(self.controller)
        self.tool_panel.hide()
        content_layout.addWidget(self.tool_panel)

        # Правая область: навигация и чертёж.
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(4)

        # Панель навигации.
        self.navigation_panel = NavigationPanel()
        # Заполняем список стилей на панели инструментов.
        self.navigation_panel.set_line_styles(
            self.line_style_manager.get_all_styles(),
            self.current_style_id
        )
        right_layout.addWidget(self.navigation_panel)

        # Рабочая область.
        #self.drawing_area = DrawingArea()
        self.drawing_area = DrawingArea(
            style_manager=self.line_style_manager
        )
        
        
        # self.drawing_area.add_primitive(
        #     Circle(
        #         center=Point(0, 0),
        #         radius=20
        #     )
        # )
        
        # self.drawing_area.add_primitive(
        #     Arc(
        #         center=Point(100, 0),
        #         radius=50,
        #         start_angle=0,
        #         end_angle=math.pi / 2
        #     )
        # )
        
        # self.drawing_area.add_primitive(
        #     Rectangle(
        #         first_point=Point(200, 0),
        #         second_point=Point(260, 40)
        #     )
        # )
        # self.drawing_area.add_primitive(
        #     Ellipse(
        #         center=Point(80, 0),
        #         axis_x_point=Point(100, 0),
        #         axis_y_point=Point(80, 12)
        #     )
        # )
        # self.drawing_area.add_primitive(
        #     Polygon(
        #         center=Point(120, 0),
        #         radius=15,
        #         sides=5
        #     )
        # )
        
        # self.drawing_area.add_primitive(
        #     Spline(
        #         control_points=[
        #             Point(180, 0),
        #             Point(190, 20),
        #             Point(210, 10),
        #             Point(220, 30)
        #         ]
        #     )
        # )
                        
        
        # Получаем уведомления об изменении выделения.
        self.drawing_area.selection_changed.connect(
            self.update_properties_panel
        )
        self.drawing_area.selection_changed.connect(
            self.update_selection_info
        )
        assert self.drawing_area.style_manager is self.line_style_manager
        print("Менеджер стилей успешно передан в DrawingArea")
        right_layout.addWidget(self.drawing_area, 1)
        
        # Обновление мировых координат курсора.
        self.drawing_area.cursor_position_changed.connect(
            self.update_cursor_info
        )

        # Обновление масштаба и угла поворота.
        self.drawing_area.view_changed.connect(
            self.update_view_info
        )

        # Подключение команд контекстного меню.
        self.drawing_area.hand_tool_requested.connect(
            self.activate_hand_tool
        )

        self.drawing_area.reset_view_requested.connect(
            self.reset_view
        )

        content_layout.addWidget(right_panel, 1)

        # Подключаем команды панели навигации.
        self.navigation_panel.hand_clicked.connect(
            self.activate_hand_tool
        )
        # Изменение текущего стиля через основную панель инструментов.
        self.navigation_panel.line_style_changed.connect(
            self.change_current_style_from_toolbar
        )
        self.navigation_panel.zoom_in_clicked.connect(
            self.zoom_in
        )
        self.navigation_panel.zoom_out_clicked.connect(
            self.zoom_out
        )
        self.navigation_panel.fit_all_clicked.connect(
            self.drawing_area.fit_all
        )
        self.navigation_panel.rotate_left_clicked.connect(
            self.rotate_left
        )
        self.navigation_panel.rotate_right_clicked.connect(
            self.rotate_right
        )
        self.navigation_panel.reset_view_clicked.connect(
            self.reset_view
        )

        
        # Подключаем Fit All.
        self.fit_all_action.triggered.connect(self.drawing_area.fit_all)

        # Отображаем актуальные цвета на кнопках.
        self.update_color_buttons()
        
        # Создаём горячие клавиши для поворота рабочей области.
        self.create_shortcuts()

    # Связываем инструменты с рабочей областью.
        self.tool_panel.tool_changed.connect(
            self.activate_edit_tool
        )
        self.tool_panel.creation_method_changed.connect(
            self.activate_creation_method
        )

        # Обновляем информацию при построении мышью.
        self.drawing_area.segment_created.connect(
            self.update_segment_info
        )

        # Обновляем информацию после удаления.
        self.drawing_area.segment_deleted.connect(
            self.update_info_after_deletion
        )

        # Синхронизируем начальный шаг сетки.
        self.change_grid_step(
            self.grid_step_input.value()
        )

    def create_top_bar(self):
        top_bar = QWidget()
        top_bar.setObjectName("topBar")

        layout = QHBoxLayout(top_bar)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(8)

        # Меню File.
        file_button = QToolButton()
        file_button.setText("File")
        file_button.setPopupMode(
            QToolButton.ToolButtonPopupMode.InstantPopup
        )

        file_menu = QMenu(file_button)
        file_menu.addAction("New")
        file_menu.addAction("Open")
        file_menu.addAction("Save")

        file_menu.addSeparator()

        exit_action = file_menu.addAction("Exit")
        exit_action.triggered.connect(self.close)

        file_button.setMenu(file_menu)

        # Кнопка включения режима редактирования.
        self.edit_button = QToolButton()
        self.edit_button.setText("Edit")
        self.edit_button.setCheckable(True)

        self.edit_button.toggled.connect(
            self.set_edit_mode
        )
        
        
        #Кнопка View
        view_button = QToolButton()
        view_button.setText("View")
        #self.edit_button.setCheckable(True)
        view_button.setPopupMode(
            QToolButton.ToolButtonPopupMode.InstantPopup
        )

        view_menu = QMenu(view_button)
        
        
        hand_action = view_menu.addAction("Hand")
        hand_action.triggered.connect(self.activate_hand_tool)
        
   
        rotate_menu = QMenu("Rotate", view_button)
        rotate_left_action = rotate_menu.addAction("Rotate Left")
        rotate_right_action = rotate_menu.addAction("Rotate Right")
        
        # Подключаем поворот рабочей области.
        rotate_left_action.triggered.connect(self.rotate_left)
        rotate_right_action.triggered.connect(self.rotate_right)
        view_menu.addMenu(rotate_menu)
        
        
        #view_menu.addAction("Zoom")
           
        zoom_menu = QMenu("Zoom", view_button)
        zoom_plus_action = zoom_menu.addAction("Zoom +")
        zoom_minus_action = zoom_menu.addAction("Zoom -")
        
        # Подключаем масштабирование рабочей области.
        zoom_plus_action.triggered.connect(self.zoom_in)
        zoom_minus_action.triggered.connect(self.zoom_out)
        view_menu.addMenu(zoom_menu)
        
        self.fit_all_action = view_menu.addAction("Fit All")
                              
        view_menu.addSeparator()

        view_button.setMenu(view_menu)
        
        # Меню управления стилями линий.
        styles_button = QToolButton()
        styles_button.setText("Line Styles")

        styles_button.clicked.connect(
            self.open_line_style_dialog
        )


        layout.addWidget(file_button)
        layout.addWidget(self.edit_button)
        layout.addWidget(view_button)
        layout.addWidget(styles_button)
        layout.addStretch()

        return top_bar
    
    
    def open_line_style_dialog(self):
        """Открывает окно управления стилями линий."""

        dialog = LineStyleDialog(
            self.line_style_manager,
            self,
            get_segments=lambda: self.drawing_area.segments
        )

        dialog.exec()

        # Обновляем список стилей после закрытия окна.
        self.refresh_line_style_combo()
        self.refresh_properties_style_combo()
        
    def refresh_line_style_combo(self):
        """Обновляет список доступных стилей в построении."""

        current_style_id = self.current_style_id

        self.line_style_combo.blockSignals(True)
        
        self.line_style_combo.clear()

        for style in self.line_style_manager.get_all_styles():
            self.line_style_combo.addItem(
                style.name,
                style.id
            )

        index = self.line_style_combo.findData(current_style_id)

        if index < 0:
            index = self.line_style_combo.findData("continuous_main")

        self.line_style_combo.setCurrentIndex(index)

        self.line_style_combo.blockSignals(False)
        self.navigation_panel.set_line_styles(
            self.line_style_manager.get_all_styles(),
            self.current_style_id
        )
            
    
    def update_properties_panel(self, selected_segments):
        """Обновляет панель свойств выделенных объектов."""

        # Если ничего не выделено, скрываем панель.
        if not selected_segments:
            self.clear_geometry_properties()
            self.geometry_properties_widget.hide()
            self.properties_panel.hide()
            return

        self.properties_panel.show()

        # Отображаем количество выделенных объектов.
        self.selected_objects_info.setText(
            str(len(selected_segments))
        )

        # Запоминаем стиль первого выделенного объекта.
        first_style_id = selected_segments[0].style_id

        # Проверяем, одинаковый ли стиль у всех объектов.
        same_style = all(
            segment.style_id == first_style_id
            for segment in selected_segments
        )

        # Заполняем список доступных стилей.
        self.selected_style_combo.blockSignals(True)
        self.selected_style_combo.clear()

        if not same_style:
            self.selected_style_combo.addItem("Разные", None)

        for style in self.line_style_manager.get_all_styles():

            # Создаём визуальное превью стиля.
            preview = LineStylePreview(style)
            preview.resize(90, 24)
            preview.ensurePolished()

            icon = QIcon(preview.grab())

            self.selected_style_combo.addItem(
                icon,
                style.name,
                style.id
            )

        # Устанавливаем текущий стиль выделенных объектов.
        if same_style:
            index = self.selected_style_combo.findData(
                first_style_id
            )
        else:
            index = 0

        self.selected_style_combo.setCurrentIndex(index)

        self.selected_style_combo.blockSignals(False)
        # Геометрические параметры доступны только
        # при выделении одного объекта.
        if len(selected_segments) == 1:
            self.create_geometry_properties(selected_segments[0])
        else:
            self.clear_geometry_properties()
            self.geometry_properties_widget.hide()


    def apply_style_to_selection(self, index):
        """Назначает выбранный стиль всем выделенным примитивам."""

        style_id = self.selected_style_combo.itemData(index)

        # Элемент «Разные» не является стилем.
        if style_id is None:
            return

        # Получаем все выделенные геометрические примитивы.
        selected_primitives = self.drawing_area.selected_primitives

        if not selected_primitives:
            return

        # Назначаем новый стиль каждому выделенному примитиву.
        for primitive in selected_primitives:
            primitive.style_id = style_id

        # Перерисовываем рабочую область.
        self.drawing_area.update()

        # Обновляем информацию в панели свойств.
        self.update_properties_panel(selected_primitives)

    def refresh_properties_style_combo(self):
        """Обновляет список стилей в панели свойств."""

        if self.drawing_area.selected_primitives:
            self.update_properties_panel(
                self.drawing_area.selected_primitives
            )

    def create_side_panel(self):
        """Создаёт левую панель с вкладками и информацией об отрезке."""

        # Главный контейнер левой колонки.
        side_panel = QWidget()

        # Располагаем элементы вертикально:
        # сначала вкладки, затем информация.
        side_layout = QVBoxLayout(side_panel)
        side_layout.setContentsMargins(5, 5, 5, 5)
        side_layout.setSpacing(8)

        # -------------------------------------------------
        # Вкладки построения и настроек.
        # -------------------------------------------------

        tabs = QTabWidget()

        # -------------------------------------------------
        # Вкладка построения отрезка.
        # -------------------------------------------------

        build_tab = QWidget()
        build_layout = QVBoxLayout(build_tab)

        # Область точного ввода. Каждая форма хранится на отдельной
        # странице; поля не удаляются и не создаются повторно.
        self.creation_form_widget = QStackedWidget()
        build_layout.addWidget(self.creation_form_widget)

        # Форма отрезка — исходные поля сохранены.
        self.segment_form_page = QWidget()
        self.creation_form = QFormLayout(self.segment_form_page)
        self.x1_input = QLineEdit("0")
        self.y1_input = QLineEdit("0")
        self.creation_form.addRow("X₁:", self.x1_input)
        self.creation_form.addRow("Y₁:", self.y1_input)

        self.coordinate_mode = QComboBox()
        self.coordinate_mode.addItems(["Декартовы", "Полярные"])
        self.creation_form.addRow("Конечная точка:", self.coordinate_mode)

        self.x2_input = QLineEdit("3")
        self.y2_input = QLineEdit("4")
        self.x2_label = QLabel("X₂:")
        self.y2_label = QLabel("Y₂:")
        self.creation_form.addRow(self.x2_label, self.x2_input)
        self.creation_form.addRow(self.y2_label, self.y2_input)
        self.creation_form_widget.addWidget(self.segment_form_page)

        # Форма окружности: центр и радиус/диаметр.
        self.circle_form_page = QWidget()
        self.circle_form = QFormLayout(self.circle_form_page)
        self.circle_x_input = QLineEdit("0")
        self.circle_y_input = QLineEdit("0")
        self.circle_size_input = QLineEdit("5")
        self.circle_size_label = QLabel("Радиус:")
        self.circle_form.addRow("X центра:", self.circle_x_input)
        self.circle_form.addRow("Y центра:", self.circle_y_input)
        self.circle_form.addRow(self.circle_size_label, self.circle_size_input)
        self.creation_form_widget.addWidget(self.circle_form_page)

        # Окружность: две точки задают концы диаметра.
        self.circle_two_points_page = QWidget()
        self.circle_two_points_form = QFormLayout(self.circle_two_points_page)
        self.circle_two_x1_input = QLineEdit("0")
        self.circle_two_y1_input = QLineEdit("0")
        self.circle_two_x2_input = QLineEdit("10")
        self.circle_two_y2_input = QLineEdit("0")
        self.circle_two_points_form.addRow("X первой точки:", self.circle_two_x1_input)
        self.circle_two_points_form.addRow("Y первой точки:", self.circle_two_y1_input)
        self.circle_two_points_form.addRow("X второй точки:", self.circle_two_x2_input)
        self.circle_two_points_form.addRow("Y второй точки:", self.circle_two_y2_input)
        self.creation_form_widget.addWidget(self.circle_two_points_page)

        # Окружность: три точки на окружности.
        self.circle_three_points_page = QWidget()
        self.circle_three_points_form = QFormLayout(self.circle_three_points_page)
        self.circle_three_x1_input = QLineEdit("0")
        self.circle_three_y1_input = QLineEdit("0")
        self.circle_three_x2_input = QLineEdit("5")
        self.circle_three_y2_input = QLineEdit("5")
        self.circle_three_x3_input = QLineEdit("10")
        self.circle_three_y3_input = QLineEdit("0")
        self.circle_three_points_form.addRow("X первой точки:", self.circle_three_x1_input)
        self.circle_three_points_form.addRow("Y первой точки:", self.circle_three_y1_input)
        self.circle_three_points_form.addRow("X второй точки:", self.circle_three_x2_input)
        self.circle_three_points_form.addRow("Y второй точки:", self.circle_three_y2_input)
        self.circle_three_points_form.addRow("X третьей точки:", self.circle_three_x3_input)
        self.circle_three_points_form.addRow("Y третьей точки:", self.circle_three_y3_input)
        self.creation_form_widget.addWidget(self.circle_three_points_page)

        # Дуга: три точки.
        self.arc_three_points_page = QWidget()
        self.arc_three_points_form = QFormLayout(self.arc_three_points_page)
        self.arc_x1_input = QLineEdit("0")
        self.arc_y1_input = QLineEdit("0")
        self.arc_x2_input = QLineEdit("5")
        self.arc_y2_input = QLineEdit("5")
        self.arc_x3_input = QLineEdit("10")
        self.arc_y3_input = QLineEdit("0")
        self.arc_three_points_form.addRow("X начальной точки:", self.arc_x1_input)
        self.arc_three_points_form.addRow("Y начальной точки:", self.arc_y1_input)
        self.arc_three_points_form.addRow("X второй точки:", self.arc_x2_input)
        self.arc_three_points_form.addRow("Y второй точки:", self.arc_y2_input)
        self.arc_three_points_form.addRow("X конечной точки:", self.arc_x3_input)
        self.arc_three_points_form.addRow("Y конечной точки:", self.arc_y3_input)
        self.creation_form_widget.addWidget(self.arc_three_points_page)

        # Дуга: центр, радиус и углы. Радиус необходим, чтобы задать размер дуги.
        self.arc_center_angles_page = QWidget()
        self.arc_center_angles_form = QFormLayout(self.arc_center_angles_page)
        self.arc_center_x_input = QLineEdit("0")
        self.arc_center_y_input = QLineEdit("0")
        self.arc_radius_input = QLineEdit("5")
        self.arc_start_angle_input = QLineEdit("0")
        self.arc_end_angle_input = QLineEdit("90")
        self.arc_center_angles_form.addRow("X центра:", self.arc_center_x_input)
        self.arc_center_angles_form.addRow("Y центра:", self.arc_center_y_input)
        self.arc_center_angles_form.addRow("Радиус:", self.arc_radius_input)
        self.arc_center_angles_form.addRow("Начальный угол:", self.arc_start_angle_input)
        self.arc_center_angles_form.addRow("Конечный угол:", self.arc_end_angle_input)
        self.creation_form_widget.addWidget(self.arc_center_angles_page)

        # Прямоугольник: две противоположные точки.
        self.rectangle_two_points_page = QWidget()
        self.rectangle_two_points_form = QFormLayout(self.rectangle_two_points_page)
        self.rect_x1_input = QLineEdit("0")
        self.rect_y1_input = QLineEdit("0")
        self.rect_x2_input = QLineEdit("10")
        self.rect_y2_input = QLineEdit("5")
        self.rectangle_two_points_form.addRow("X₁:", self.rect_x1_input)
        self.rectangle_two_points_form.addRow("Y₁:", self.rect_y1_input)
        self.rectangle_two_points_form.addRow("X₂:", self.rect_x2_input)
        self.rectangle_two_points_form.addRow("Y₂:", self.rect_y2_input)
        self.creation_form_widget.addWidget(self.rectangle_two_points_page)

        # Прямоугольник: точка, ширина и высота.
        self.rectangle_point_size_page = QWidget()
        self.rectangle_point_size_form = QFormLayout(self.rectangle_point_size_page)
        self.rect_point_x_input = QLineEdit("0")
        self.rect_point_y_input = QLineEdit("0")
        self.rect_point_width_input = QLineEdit("10")
        self.rect_point_height_input = QLineEdit("5")
        self.rectangle_point_size_form.addRow("X точки:", self.rect_point_x_input)
        self.rectangle_point_size_form.addRow("Y точки:", self.rect_point_y_input)
        self.rectangle_point_size_form.addRow("Ширина:", self.rect_point_width_input)
        self.rectangle_point_size_form.addRow("Высота:", self.rect_point_height_input)
        self.creation_form_widget.addWidget(self.rectangle_point_size_page)

        # Прямоугольник: центр, ширина и высота.
        self.rectangle_center_size_page = QWidget()
        self.rectangle_center_size_form = QFormLayout(self.rectangle_center_size_page)
        self.rect_center_x_input = QLineEdit("0")
        self.rect_center_y_input = QLineEdit("0")
        self.rect_center_width_input = QLineEdit("10")
        self.rect_center_height_input = QLineEdit("5")
        self.rectangle_center_size_form.addRow("X центра:", self.rect_center_x_input)
        self.rectangle_center_size_form.addRow("Y центра:", self.rect_center_y_input)
        self.rectangle_center_size_form.addRow("Ширина:", self.rect_center_width_input)
        self.rectangle_center_size_form.addRow("Высота:", self.rect_center_height_input)
        self.creation_form_widget.addWidget(self.rectangle_center_size_page)

        # Прямоугольник: фаска и скругление.
        self.rectangle_chamfer_page = QWidget()
        self.rectangle_chamfer_form = QFormLayout(self.rectangle_chamfer_page)
        self.rect_chamfer_x_input = QLineEdit("0")
        self.rect_chamfer_y_input = QLineEdit("0")
        self.rect_chamfer_width_input = QLineEdit("10")
        self.rect_chamfer_height_input = QLineEdit("5")
        self.rect_chamfer_size_input = QLineEdit("1")
        self.rect_rounding_size_input = QLineEdit("0")
        self.rectangle_chamfer_form.addRow("X первой точки:", self.rect_chamfer_x_input)
        self.rectangle_chamfer_form.addRow("Y первой точки:", self.rect_chamfer_y_input)
        self.rectangle_chamfer_form.addRow("Ширина:", self.rect_chamfer_width_input)
        self.rectangle_chamfer_form.addRow("Высота:", self.rect_chamfer_height_input)
        self.rectangle_chamfer_form.addRow("Размер фаски:", self.rect_chamfer_size_input)
        self.rectangle_chamfer_form.addRow("Радиус скругления:", self.rect_rounding_size_input)
        self.creation_form_widget.addWidget(self.rectangle_chamfer_page)

        # -------------------------------------------------
        # Выбор текущего стиля линии.
        # -------------------------------------------------

        self.line_style_combo = QComboBox()

        # Заполняем список стилями из централизованного менеджера.
        for style in self.line_style_manager.get_all_styles():
            self.line_style_combo.addItem(
                style.name,
                style.id
            )

        # Устанавливаем стиль по умолчанию.
        current_index = self.line_style_combo.findData(
            self.current_style_id
        )

        if current_index >= 0:
            self.line_style_combo.setCurrentIndex(current_index)
        style_form = QFormLayout()
        build_layout.addLayout(style_form)
        style_form.addRow(
            "Стиль линии:",
            self.line_style_combo
        )

        # Обрабатываем изменение выбранного стиля.
        self.line_style_combo.currentIndexChanged.connect(
            self.change_current_line_style
        )

        self.build_button = QPushButton("Построить отрезок")

        self.build_button.clicked.connect(
            self.create_current_primitive
        )

        build_layout.addWidget(self.build_button)
        build_layout.addStretch()

        self.coordinate_mode.currentTextChanged.connect(
            self.update_coordinate_labels
        )

        # -------------------------------------------------
        # Вкладка настроек.
        # -------------------------------------------------

        settings_tab = QWidget()
        settings_layout = QFormLayout(settings_tab)

        # Единицы измерения угла.
        self.angle_unit_combo = QComboBox()
        self.angle_unit_combo.addItems(
            ["Градусы", "Радианы"]
        )

        settings_layout.addRow(
            "Единицы угла:",
            self.angle_unit_combo
        )

        # Настройка шага сетки.
        self.grid_step_input = QSpinBox()
        self.grid_step_input.setRange(1, 10)
        self.grid_step_input.setSingleStep(1)
        self.grid_step_input.setValue(1)

        settings_layout.addRow(
            "Шаг сетки:",
            self.grid_step_input
        )

        self.grid_step_input.valueChanged.connect(
            self.change_grid_step
        )

        # Обновляем информацию при изменении единиц угла.
        self.angle_unit_combo.currentTextChanged.connect(
            self.refresh_segment_info
        )

        # Цвет фона.
        self.background_color_button = QPushButton(
            "Выбрать цвет фона"
        )

        self.background_color_button.clicked.connect(
            self.choose_background_color
        )

        settings_layout.addRow(
            "Цвет фона:",
            self.background_color_button
        )

        # Цвет сетки.
        self.grid_color_button = QPushButton(
            "Выбрать цвет сетки"
        )

        self.grid_color_button.clicked.connect(
            self.choose_grid_color
        )

        settings_layout.addRow(
            "Цвет сетки:",
            self.grid_color_button
        )

        # Цвет отрезков.
        self.segment_color_button = QPushButton(
            "Выбрать цвет отрезков"
        )

        self.segment_color_button.clicked.connect(
            self.choose_segment_color
        )

        settings_layout.addRow(
            "Цвет отрезков:",
            self.segment_color_button
        )

        # Добавляем две вкладки.
        tabs.addTab(build_tab, "Построение")
        tabs.addTab(settings_tab, "Настройки")

        # Вкладки занимают свободное пространство.
        side_layout.addWidget(tabs, 1)
        
        # -------------------------------------------------
        # Панель свойств выделенного объекта.
        # -------------------------------------------------

        self.properties_panel = QGroupBox("Свойства объекта")
        properties_layout = QFormLayout(self.properties_panel)

        # Информация о количестве выделенных объектов.
        self.selected_objects_info = QLabel("Выделено объектов: 0")

        properties_layout.addRow(
            "Объекты:",
            self.selected_objects_info
        )

        # Выпадающий список стилей линий.
        self.selected_style_combo = QComboBox()

        properties_layout.addRow(
            "Стиль линии:",
            self.selected_style_combo
        )

        # Изменение стиля выделенных объектов.
        self.selected_style_combo.currentIndexChanged.connect(
            self.apply_style_to_selection
        )
        
        # -------------------------------------------------
        # Геометрические параметры выбранного примитива.
        # -------------------------------------------------

        self.geometry_properties_widget = QWidget()
        self.geometry_properties_layout = QFormLayout(
            self.geometry_properties_widget
        )

        properties_layout.addRow(
            self.geometry_properties_widget
        )

        # Область геометрических параметров изначально скрыта.
        self.geometry_properties_widget.hide()

        # Панель скрыта, пока объекты не выделены.
        self.properties_panel.hide()

        side_layout.addWidget(self.properties_panel)

        # -------------------------------------------------
        # Нижняя информационная панель.
        # -------------------------------------------------

        info_panel = QGroupBox("Информация")
        info_layout = QVBoxLayout(info_panel)

        # Параметры текущего отрезка.
        # Параметры текущего геометрического примитива.
        self.primitive_type_info = QLabel("Тип объекта: —")
        self.point1_info = QLabel("Параметр 1: —")
        self.point2_info = QLabel("Параметр 2: —")
        self.length_info = QLabel("Параметр 3: —")
        self.angle_info = QLabel("Параметр 4: —")
        
        # Параметры текущего вида.
        self.cursor_info = QLabel("Координаты курсора: X: —, Y: —")
        self.zoom_info = QLabel("Масштаб: 1.00×")
        self.rotation_info = QLabel("Угол поворота: 0°")
        self.tool_info = QLabel("Активный инструмент: Нет")

        info_layout.addWidget(self.primitive_type_info)
        info_layout.addWidget(self.point1_info)
        info_layout.addWidget(self.point2_info)
        info_layout.addWidget(self.length_info)
        info_layout.addWidget(self.angle_info)
        
        # Информация о рабочей области.
        info_layout.addSpacing(10)

        info_layout.addWidget(self.cursor_info)
        info_layout.addWidget(self.zoom_info)
        info_layout.addWidget(self.rotation_info)
        info_layout.addWidget(self.tool_info)

        # Добавляем информационную панель внизу.
        side_layout.addWidget(info_panel)

        return side_panel
    
    
    def clear_geometry_properties(self):
        """Очищает поля геометрических параметров."""

        while self.geometry_properties_layout.count():
            item = self.geometry_properties_layout.takeAt(0)

            widget = item.widget()
            if widget is not None:
                widget.deleteLater()


    def add_geometry_double_field(
        self,
        label,
        value,
        callback,
        decimals=3,
        minimum=-1000000.0,
        maximum=1000000.0
    ):
        """Добавляет числовое поле для геометрического параметра."""

        field = QDoubleSpinBox()
        field.setDecimals(decimals)
        field.setRange(minimum, maximum)
        field.setValue(float(value))
        field.valueChanged.connect(callback)

        self.geometry_properties_layout.addRow(label, field)

        return field


    def add_geometry_int_field(
        self,
        label,
        value,
        callback,
        minimum=3,
        maximum=1000
    ):
        """Добавляет целочисленное поле для геометрического параметра."""

        field = QSpinBox()
        field.setRange(minimum, maximum)
        field.setValue(int(value))
        field.valueChanged.connect(callback)

        self.geometry_properties_layout.addRow(label, field)

        return field


    def add_geometry_checkbox(self, label, value, callback):
        """Добавляет переключатель геометрического параметра."""

        field = QCheckBox()
        field.setChecked(bool(value))
        field.toggled.connect(callback)

        self.geometry_properties_layout.addRow(label, field)

        return field
    
    def create_geometry_properties(self, primitive):
        """Создаёт поля геометрических параметров выбранного объекта."""

        self.clear_geometry_properties()
        self.geometry_properties_widget.show()

        primitive_type = type(primitive).__name__

        # -------------------------------------------------
        # Отрезок.
        # -------------------------------------------------

        if primitive_type == "Segment":

            self.add_geometry_double_field(
                "Начало X:",
                primitive.start.x,
                lambda value: self.update_point_coordinate(
                    primitive.start, "x", value
                )
            )

            self.add_geometry_double_field(
                "Начало Y:",
                primitive.start.y,
                lambda value: self.update_point_coordinate(
                    primitive.start, "y", value
                )
            )

            self.add_geometry_double_field(
                "Конец X:",
                primitive.end.x,
                lambda value: self.update_point_coordinate(
                    primitive.end, "x", value
                )
            )

            self.add_geometry_double_field(
                "Конец Y:",
                primitive.end.y,
                lambda value: self.update_point_coordinate(
                    primitive.end, "y", value
                )
            )

        # -------------------------------------------------
        # Окружность.
        # -------------------------------------------------

        elif primitive_type == "Circle":

            self.add_geometry_double_field(
                "Центр X:",
                primitive.center.x,
                lambda value: self.update_point_coordinate(
                    primitive.center, "x", value
                )
            )

            self.add_geometry_double_field(
                "Центр Y:",
                primitive.center.y,
                lambda value: self.update_point_coordinate(
                    primitive.center, "y", value
                )
            )

            # Радиус и диаметр можно редактировать независимо.
            # При изменении одного значения второе синхронизируется.
            self.circle_radius_field = self.add_geometry_double_field(
                "Радиус:",
                primitive.radius,
                lambda value: self.update_circle_size(
                    primitive, "radius", value
                ),
                minimum=0.001
            )

            self.circle_diameter_field = self.add_geometry_double_field(
                "Диаметр:",
                primitive.diameter,
                lambda value: self.update_circle_size(
                    primitive, "diameter", value
                ),
                minimum=0.002
            )

        # -------------------------------------------------
        # Дуга.
        # -------------------------------------------------

        elif primitive_type == "Arc":

            self.add_geometry_double_field(
                "Центр X:",
                primitive.center.x,
                lambda value: self.update_point_coordinate(
                    primitive.center, "x", value
                )
            )

            self.add_geometry_double_field(
                "Центр Y:",
                primitive.center.y,
                lambda value: self.update_point_coordinate(
                    primitive.center, "y", value
                )
            )

            self.add_geometry_double_field(
                "Радиус:",
                primitive.radius,
                lambda value: self.update_primitive_attribute(
                    primitive, "radius", value
                ),
                minimum=0.001
            )

            self.add_geometry_double_field(
                "Начальный угол (°):",
                math.degrees(primitive.start_angle),
                lambda value: self.update_primitive_attribute(
                    primitive, "start_angle", math.radians(value)
                )
            )

            self.add_geometry_double_field(
                "Конечный угол (°):",
                math.degrees(primitive.end_angle),
                lambda value: self.update_primitive_attribute(
                    primitive, "end_angle", math.radians(value)
                )
            )

            self.add_geometry_checkbox(
                "По часовой стрелке:",
                primitive.clockwise,
                lambda value: self.update_primitive_attribute(
                    primitive, "clockwise", value
                )
            )

        # -------------------------------------------------
        # Прямоугольник.
        # -------------------------------------------------

        elif primitive_type == "Rectangle":

            self.rectangle_width_field = self.add_geometry_double_field(
                "Ширина:",
                primitive.width,
                lambda value: self.update_rectangle_size(
                    primitive, "width", value
                ),
                minimum=0.001
            )

            self.rectangle_height_field = self.add_geometry_double_field(
                "Высота:",
                primitive.height,
                lambda value: self.update_rectangle_size(
                    primitive, "height", value
                ),
                minimum=0.001
            )

            max_corner = min(primitive.width, primitive.height) / 2

            self.rectangle_chamfer_field = self.add_geometry_double_field(
                "Фаска:",
                primitive.chamfer,
                lambda value: self.update_rectangle_corner(
                    primitive, "chamfer", value
                ),
                minimum=0.0,
                maximum=max_corner
            )

            self.rectangle_rounding_field = self.add_geometry_double_field(
                "Скругление:",
                primitive.corner_radius,
                lambda value: self.update_rectangle_corner(
                    primitive, "corner_radius", value
                ),
                minimum=0.0,
                maximum=max_corner
            )

        # -------------------------------------------------
        # Эллипс.
        # -------------------------------------------------

        elif primitive_type == "Ellipse":

            self.add_geometry_double_field(
                "Центр X:",
                primitive.center.x,
                lambda value: self.update_point_coordinate(
                    primitive.center, "x", value
                )
            )

            self.add_geometry_double_field(
                "Центр Y:",
                primitive.center.y,
                lambda value: self.update_point_coordinate(
                    primitive.center, "y", value
                )
            )

            # В интерфейсе задаётся полная длина оси,
            # а в объекте хранятся полуоси.
            self.add_geometry_double_field(
                "Длина оси X:",
                primitive.radius_x * 2,
                lambda value: self.update_ellipse_axis(
                    primitive, "radius_x", value
                ),
                minimum=0.002
            )

            self.add_geometry_double_field(
                "Длина оси Y:",
                primitive.radius_y * 2,
                lambda value: self.update_ellipse_axis(
                    primitive, "radius_y", value
                ),
                minimum=0.002
            )

        # -------------------------------------------------
        # Многоугольник.
        # -------------------------------------------------

        elif primitive_type == "Polygon":

            self.add_geometry_double_field(
                "Центр X:",
                primitive.center.x,
                lambda value: self.update_point_coordinate(
                    primitive.center, "x", value
                )
            )

            self.add_geometry_double_field(
                "Центр Y:",
                primitive.center.y,
                lambda value: self.update_point_coordinate(
                    primitive.center, "y", value
                )
            )

            self.add_geometry_double_field(
                "Радиус:",
                primitive.radius,
                lambda value: self.update_primitive_attribute(
                    primitive, "radius", value
                ),
                minimum=0.001
            )

            self.add_geometry_int_field(
                "Количество сторон:",
                primitive.sides,
                lambda value: self.update_primitive_attribute(
                    primitive, "sides", value
                )
            )

            variant_field = QComboBox()
            variant_field.addItems(["Вписанный", "Описанный"])
            variant_field.setCurrentIndex(
                0 if primitive.inscribed else 1
            )
            variant_field.currentIndexChanged.connect(
                lambda index: self.update_primitive_attribute(
                    primitive, "inscribed", index == 0
                )
            )
            self.geometry_properties_layout.addRow(
                "Вариант построения:",
                variant_field
            )

            self.add_geometry_double_field(
                "Угол поворота (°):",
                math.degrees(primitive.rotation_angle),
                lambda value: self.update_primitive_attribute(
                    primitive, "rotation_angle", math.radians(value)
                )
            )

        # -------------------------------------------------
        # Сплайн.
        # -------------------------------------------------

        elif primitive_type == "Spline":

            for index, point in enumerate(primitive.control_points):

                self.add_geometry_double_field(
                    f"Точка {index + 1} X:",
                    point.x,
                    lambda value, point=point:
                        self.update_point_coordinate(point, "x", value)
                )

                self.add_geometry_double_field(
                    f"Точка {index + 1} Y:",
                    point.y,
                    lambda value, point=point:
                        self.update_point_coordinate(point, "y", value)
                )

                remove_button = QPushButton(
                    f"Удалить точку {index + 1}"
                )
                remove_button.setEnabled(
                    len(primitive.control_points) > 2
                )
                remove_button.clicked.connect(
                    lambda checked=False, point_index=index:
                        self.remove_spline_control_point(
                            primitive, point_index
                        )
                )
                self.geometry_properties_layout.addRow(remove_button)

            add_point_button = QPushButton(
                "Добавить контрольную точку"
            )
            add_point_button.clicked.connect(
                lambda checked=False:
                    self.add_spline_control_point(primitive)
            )
            self.geometry_properties_layout.addRow(add_point_button)

    def update_point_coordinate(self, point, coordinate, value):
        """Изменяет координату точки."""

        setattr(point, coordinate, value)
        self.drawing_area.update()


    def update_primitive_attribute(self, primitive, attribute, value):
        """Изменяет атрибут геометрического объекта."""

        setattr(primitive, attribute, value)
        self.drawing_area.update()


    def update_circle_size(self, primitive, dimension, value):
        """Изменяет радиус или диаметр окружности."""

        if dimension == "diameter":
            primitive.radius = value / 2
        else:
            primitive.radius = value

        # Синхронизируем оба поля, не вызывая повторные обработчики.
        self.circle_radius_field.blockSignals(True)
        self.circle_radius_field.setValue(primitive.radius)
        self.circle_radius_field.blockSignals(False)

        self.circle_diameter_field.blockSignals(True)
        self.circle_diameter_field.setValue(primitive.diameter)
        self.circle_diameter_field.blockSignals(False)

        self.drawing_area.update()


    def update_ellipse_axis(self, primitive, attribute, value):
        """Изменяет полную длину одной из осей эллипса."""

        setattr(primitive, attribute, value / 2)
        self.drawing_area.update()


    def update_rectangle_size(self, primitive, dimension, value):
        """Изменяет размеры прямоугольника."""

        if dimension == "width":
            primitive.top_right.x = primitive.bottom_left.x + value
        else:
            primitive.top_right.y = primitive.bottom_left.y + value

        max_corner = min(primitive.width, primitive.height) / 2

        primitive.chamfer = min(primitive.chamfer, max_corner)
        primitive.corner_radius = min(
            primitive.corner_radius, max_corner
        )

        # После изменения размеров обновляем допустимые значения фаски
        # и скругления, а также сами поля ввода.
        self.rectangle_chamfer_field.blockSignals(True)
        self.rectangle_chamfer_field.setMaximum(max_corner)
        self.rectangle_chamfer_field.setValue(primitive.chamfer)
        self.rectangle_chamfer_field.blockSignals(False)

        self.rectangle_rounding_field.blockSignals(True)
        self.rectangle_rounding_field.setMaximum(max_corner)
        self.rectangle_rounding_field.setValue(primitive.corner_radius)
        self.rectangle_rounding_field.blockSignals(False)

        self.drawing_area.update()


    def update_rectangle_corner(self, primitive, attribute, value):
        """Изменяет фаску или скругление прямоугольника."""

        max_corner = min(primitive.width, primitive.height) / 2
        value = min(value, max_corner)

        if attribute == "chamfer":
            primitive.chamfer = value
            if value > 0:
                primitive.corner_radius = 0.0
        else:
            primitive.corner_radius = value
            if value > 0:
                primitive.chamfer = 0.0

        # Фаска и скругление взаимоисключающие параметры.
        self.rectangle_chamfer_field.blockSignals(True)
        self.rectangle_chamfer_field.setValue(primitive.chamfer)
        self.rectangle_chamfer_field.blockSignals(False)

        self.rectangle_rounding_field.blockSignals(True)
        self.rectangle_rounding_field.setValue(primitive.corner_radius)
        self.rectangle_rounding_field.blockSignals(False)

        self.drawing_area.update()


    def add_spline_control_point(self, primitive):
        """Добавляет новую контрольную точку в конец сплайна."""

        points = primitive.control_points

        if len(points) >= 2:
            previous = points[-2]
            last = points[-1]
            new_point = Point(
                last.x + (last.x - previous.x),
                last.y + (last.y - previous.y)
            )
        elif points:
            new_point = Point(points[-1].x + 1.0, points[-1].y)
        else:
            new_point = Point(0.0, 0.0)

        primitive.control_points.append(new_point)

        self.create_geometry_properties(primitive)
        self.drawing_area.update()


    def remove_spline_control_point(self, primitive, index):
        """Удаляет выбранную контрольную точку сплайна."""

        if len(primitive.control_points) <= 2:
            QMessageBox.information(
                self,
                "Удаление точки",
                "У сплайна должно оставаться не менее двух контрольных точек."
            )
            return

        if 0 <= index < len(primitive.control_points):
            primitive.control_points.pop(index)

        self.create_geometry_properties(primitive)
        self.drawing_area.update()

    # -------------------------------------------------
    # Координаты
    # -------------------------------------------------

    def update_coordinate_labels(self, mode):
        """Меняет подписи полей конечной точки."""

        if mode == "Полярные":
            self.x2_label.setText("r₂:")
            self.y2_label.setText("θ₂:")
        else:
            self.x2_label.setText("X₂:")
            self.y2_label.setText("Y₂:")

    def change_grid_step(self, value):
        """Изменяет шаг сетки рабочей области."""

        self.drawing_area.grid_step = value
        self.drawing_area.update()

    # -------------------------------------------------
    # Выбор цветов
    # -------------------------------------------------

    def choose_background_color(self):
        """Открывает диалог выбора цвета фона."""

        color = QColorDialog.getColor(
            QColor(self.drawing_area.background_color),
            self,
            "Выбор цвета фона",
        )

        # Если пользователь отменил выбор,
        # оставляем прежний цвет.
        if not color.isValid():
            return

        self.drawing_area.background_color = color.name()

        self.update_color_buttons()
        self.drawing_area.update()

    def choose_grid_color(self):
        """Открывает диалог выбора цвета сетки."""

        color = QColorDialog.getColor(
            QColor(self.drawing_area.grid_color),
            self,
            "Выбор цвета сетки",
        )

        if not color.isValid():
            return

        self.drawing_area.grid_color = color.name()

        # Обновляем и основные линии сетки.
        self.drawing_area.major_grid_color = color.name()

        self.update_color_buttons()
        self.drawing_area.update()

    def choose_segment_color(self):
        """Открывает диалог выбора цвета отрезков."""

        color = QColorDialog.getColor(
            QColor(self.drawing_area.segment_color),
            self,
            "Выбор цвета отрезков",
        )

        if not color.isValid():
            return

        self.drawing_area.segment_color = color.name()

        self.update_color_buttons()
        self.drawing_area.update()

    def update_color_buttons(self):
        """Показывает текущие цвета на кнопках."""

        self.background_color_button.setStyleSheet(
            "QPushButton { "
            f"background-color: "
            f"{self.drawing_area.background_color}; "
            "}"
        )

        self.grid_color_button.setStyleSheet(
            "QPushButton { "
            f"background-color: "
            f"{self.drawing_area.grid_color}; "
            "}"
        )

        self.segment_color_button.setStyleSheet(
            "QPushButton { "
            f"background-color: "
            f"{self.drawing_area.segment_color}; "
            "}"
        )

    # -------------------------------------------------
    # Построение отрезка
    # -------------------------------------------------


    def create_segment(self):
        """Создаёт отрезок по декартовым или полярным координатам."""

        try:
            # Считываем координаты начальной точки.
            x1 = float(
                self.x1_input.text().strip().replace(",", ".")
            )
            y1 = float(
                self.y1_input.text().strip().replace(",", ".")
            )

            # Считываем значения конечной точки.
            value1 = float(
                self.x2_input.text().strip().replace(",", ".")
            )
            value2 = float(
                self.y2_input.text().strip().replace(",", ".")
            )

            # По умолчанию исходного полярного угла нет.
            input_angle = None
            input_angle_degrees = None

            if self.coordinate_mode.currentText() == "Полярные":
                radius = value1
                theta = value2

                if radius < 0:
                    raise ValueError(
                        "Радиус не может быть отрицательным"
                    )

                # Определяем единицу ввода угла.
                degrees = (
                    self.angle_unit_combo.currentText()
                    == "Градусы"
                )

                # Строим конечную точку относительно начальной.
                x2, y2 = polar_to_cartesian(
                    radius,
                    theta,
                    degrees=degrees,
                    x1=x1,
                    y1=y1,
                )

                # Сохраняем исходный угол пользователя.
                input_angle = theta
                input_angle_degrees = degrees

            else:
                # При декартовом вводе конечная точка задана напрямую.
                x2 = value1
                y2 = value2

            # Создаём геометрические объекты.
            point1 = Point(x1, y1)
            point2 = Point(x2, y2)

            segment = Segment(
                point1,
                point2,
                input_angle=input_angle,
                input_angle_degrees=input_angle_degrees,
                style_id=self.current_style_id
            )

            # Добавляем отрезок на рабочую область.
            self.drawing_area.add_segment(segment)

            # Обновляем информацию.
            self.update_segment_info(segment)

        except (ValueError, TypeError) as error:
            QMessageBox.warning(
                self,
                "Ошибка ввода",
                f"Проверьте введённые координаты.\n{error}",
            )
    
    def change_current_line_style(self, index):
        """Изменяет текущий стиль для новых отрезков."""

        style_id = self.line_style_combo.itemData(index)

        if style_id is None:
            return

        self.current_style_id = style_id

        # Передаём выбранный стиль в рабочую область.
        self.drawing_area.set_current_line_style(style_id)

        # Синхронизируем список на основной панели инструментов.
        self.navigation_panel.line_style_combo.blockSignals(True)

        toolbar_index = self.navigation_panel.line_style_combo.findData(
            style_id
        )

        if toolbar_index >= 0:
            self.navigation_panel.line_style_combo.setCurrentIndex(
                toolbar_index
            )

        self.navigation_panel.line_style_combo.blockSignals(False)
        
    def change_current_style_from_toolbar(self, style_id):
        """Изменяет текущий стиль через основную панель инструментов."""

        if style_id is None:
            return

        self.current_style_id = style_id

        # Передаём выбранный стиль в рабочую область.
        self.drawing_area.set_current_line_style(style_id)

        # Синхронизируем список во вкладке «Построение».
        self.line_style_combo.blockSignals(True)

        index = self.line_style_combo.findData(style_id)

        if index >= 0:
            self.line_style_combo.setCurrentIndex(index)

        self.line_style_combo.blockSignals(False)

    def update_selection_info(self, selected_primitives):
        """Обновляет информацию о выделенных геометрических объектах."""

        if not selected_primitives:
            self.current_primitive = None
            self.clear_primitive_info()
            return

        if len(selected_primitives) > 1:
            self.current_primitive = None

            self.primitive_type_info.setText("Тип объекта: Несколько объектов")
            self.point1_info.setText("Выделено объектов: " + str(len(selected_primitives)))
            self.point2_info.setText("Параметр 2: —")
            self.length_info.setText("Параметр 3: —")
            self.angle_info.setText("Параметр 4: —")
            return

        self.update_primitive_info(selected_primitives[0])


    def update_primitive_info(self, primitive):
        """Отображает геометрические параметры выбранного примитива."""

        self.current_primitive = primitive

        # Отрезок.
        if isinstance(primitive, Segment):

            self.primitive_type_info.setText("Тип объекта: Отрезок")

            self.point1_info.setText(
                f"Начало: ({primitive.start.x:.3f}, {primitive.start.y:.3f})"
            )

            self.point2_info.setText(
                f"Конец: ({primitive.end.x:.3f}, {primitive.end.y:.3f})"
            )

            self.length_info.setText(
                f"Длина: {primitive.length:.3f}"
            )

            radians = primitive.angle
            degrees = math.degrees(radians)

            if self.angle_unit_combo.currentText() == "Градусы":
                angle_text = f"{degrees:.3f}° ({radians:.3f} рад)"
            else:
                angle_text = f"{radians:.3f} рад ({degrees:.3f}°)"

            self.angle_info.setText(f"Угол: {angle_text}")

        # Окружность.
        elif isinstance(primitive, Circle):

            self.primitive_type_info.setText("Тип объекта: Окружность")

            self.point1_info.setText(
                f"Центр: ({primitive.center.x:.3f}, {primitive.center.y:.3f})"
            )

            self.point2_info.setText(
                f"Радиус: {primitive.radius:.3f}"
            )

            self.length_info.setText(
                f"Диаметр: {primitive.diameter:.3f}"
            )

            self.angle_info.setText(
                f"Длина окружности: {2 * math.pi * primitive.radius:.3f}"
            )

        # Дуга.
        elif isinstance(primitive, Arc):

            self.primitive_type_info.setText("Тип объекта: Дуга")

            self.point1_info.setText(
                f"Центр: ({primitive.center.x:.3f}, {primitive.center.y:.3f})"
            )

            self.point2_info.setText(
                f"Радиус: {primitive.radius:.3f}"
            )

            self.length_info.setText(
                f"Начальный угол: {math.degrees(primitive.start_angle):.3f}°"
            )

            self.angle_info.setText(
                f"Конечный угол: {math.degrees(primitive.end_angle):.3f}°"
            )

        # Прямоугольник.
        elif isinstance(primitive, Rectangle):

            self.primitive_type_info.setText("Тип объекта: Прямоугольник")

            self.point1_info.setText(
                f"Ширина: {primitive.width:.3f}"
            )

            self.point2_info.setText(
                f"Высота: {primitive.height:.3f}"
            )

            self.length_info.setText(
                f"Площадь: {primitive.width * primitive.height:.3f}"
            )

            self.angle_info.setText(
                f"Периметр: {2 * (primitive.width + primitive.height):.3f}"
            )

        # Эллипс.
        elif isinstance(primitive, Ellipse):

            self.primitive_type_info.setText("Тип объекта: Эллипс")

            self.point1_info.setText(
                f"Центр: ({primitive.center.x:.3f}, {primitive.center.y:.3f})"
            )

            self.point2_info.setText(
                f"Полуось X: {primitive.radius_x:.3f}"
            )

            self.length_info.setText(
                f"Полуось Y: {primitive.radius_y:.3f}"
            )

            self.angle_info.setText(
                f"Площадь: {math.pi * primitive.radius_x * primitive.radius_y:.3f}"
            )

        # Многоугольник.
        elif isinstance(primitive, Polygon):

            self.primitive_type_info.setText("Тип объекта: Многоугольник")

            self.point1_info.setText(
                f"Центр: ({primitive.center.x:.3f}, {primitive.center.y:.3f})"
            )

            self.point2_info.setText(
                f"Количество сторон: {primitive.sides}"
            )

            self.length_info.setText(
                f"Радиус: {primitive.radius:.3f}"
            )

            self.angle_info.setText(
                "Тип построения: "
                + ("Вписанный" if primitive.inscribed else "Описанный")
            )

        # Сплайн.
        elif isinstance(primitive, Spline):

            self.primitive_type_info.setText("Тип объекта: Сплайн")

            points = primitive.control_points

            self.point1_info.setText(
                f"Начальная точка: ({points[0].x:.3f}, {points[0].y:.3f})"
            )

            self.point2_info.setText(
                f"Конечная точка: ({points[-1].x:.3f}, {points[-1].y:.3f})"
            )

            self.length_info.setText(
                f"Количество управляющих точек: {len(points)}"
            )

            curve_points = primitive.get_curve_points()
            curve_length = sum(
                math.hypot(
                    curve_points[i + 1].x - curve_points[i].x,
                    curve_points[i + 1].y - curve_points[i].y
                )
                for i in range(len(curve_points) - 1)
            )

            self.angle_info.setText(
                f"Приблизительная длина: {curve_length:.3f}"
            )


    def clear_primitive_info(self):
        """Очищает информацию о геометрическом примитиве."""

        self.primitive_type_info.setText("Тип объекта: —")
        self.point1_info.setText("Параметр 1: —")
        self.point2_info.setText("Параметр 2: —")
        self.length_info.setText("Параметр 3: —")
        self.angle_info.setText("Параметр 4: —")


    def update_segment_info(self, segment):
        """Сохраняет совместимость с существующим сигналом создания отрезка."""

        self.update_primitive_info(segment)


    def refresh_segment_info(self, *_):
        """Обновляет информацию при изменении единиц измерения угла."""

        if self.current_primitive is not None:
            self.update_primitive_info(self.current_primitive)


    def update_info_after_deletion(self):
        """Обновляет информацию после удаления отрезка."""

        if self.drawing_area.segments:
            # Показываем последний оставшийся отрезок.
            segment = self.drawing_area.segments[-1]
            self.update_segment_info(segment)
        else:
            # Если отрезков больше нет, очищаем информацию.
            self.current_segment = None

            self.point1_info.setText("Точка 1: —")
            self.point2_info.setText("Точка 2: —")
            self.length_info.setText("Длина: —")
            self.angle_info.setText("Угол: —")

    # -------------------------------------------------
    # Режим редактирования
    # -------------------------------------------------

    # def set_edit_mode(self, enabled):
    #     """Включает или выключает режим редактирования."""

    #     # Передаём изменение режима контроллеру.
    #     self.controller.set_edit_mode(enabled)

    #     # Показываем или скрываем панель инструментов.
    #     self.tool_panel.setVisible(enabled)

    #     # Передаём текущий инструмент рабочей области.
    #     self.drawing_area.set_tool(
    #         self.controller.current_tool
    #     )
    #     self.update_active_tool_info()
    

    def set_edit_mode(self, enabled):
        """Включает или выключает режим редактирования."""

        self.controller.set_edit_mode(enabled)
        self.tool_panel.setVisible(enabled)
        # При включении режима редактирования снимаем выделение.
        if enabled:
            self.drawing_area.selected_primitives.clear()
            self.drawing_area.selection_changed.emit([])
            self.drawing_area.update()
        if enabled:
            selected_tool = self.tool_panel.get_current_tool()
            if selected_tool is None:
                selected_tool = "segment"
                self.tool_panel.set_current_tool(selected_tool)
            self.controller.set_tool(selected_tool)
            self.update_creation_fields(
                self.controller.current_tool,
                self.controller.current_creation_method
            )
        else:
            # При выключении редактирования возвращаем форму отрезка.
            self.update_creation_fields("segment", "two_points")

        self.drawing_area.set_tool(self.controller.current_tool)
        self.update_active_tool_info()

        # Обновляем свойства выбранных объектов при смене режима.
        # self.update_properties_panel(
        #     self.drawing_area.selected_primitives
        # )
        
        print("Инструмент контроллера:", self.controller.current_tool)
        print("Режим редактирования:", self.controller.is_editing)


    def activate_hand_tool(self):
        """Включает или выключает инструмент Hand."""

        # Проверяем, выбран ли уже Hand.
        if self.controller.current_view_tool == "hand":

            # Если выбран, отключаем.
            self.controller.set_view_tool(None)

        else:
            # Если не выбран, активируем.
            self.controller.set_view_tool("hand")

        # Передаём актуальное состояние навигации в DrawingArea.
        self.drawing_area.set_navigation_tool(
            self.controller.current_view_tool
        )
        self.navigation_panel.set_hand_active(
            self.controller.current_view_tool == "hand"
        )
        self.update_active_tool_info()
            
    def activate_creation_method(self, tool_name, method_name):
        """Активирует выбранный способ создания примитива."""

        if not self.controller.set_tool(
            tool_name,
            creation_method=method_name
        ):
            return

        self.drawing_area.set_tool(tool_name)
        self.drawing_area.set_creation_method(method_name)
        self.update_creation_fields(tool_name, method_name)
        self.update_active_tool_info()

        print("Выбран инструмент:", self.controller.current_tool)
        print("Выбран способ:", self.controller.current_creation_method)
        print("Способ в DrawingArea:", self.drawing_area.current_creation_method)

    def activate_edit_tool(self, tool_name):
        """Активирует инструмент редактирования."""

        if self.controller.set_tool(tool_name):
            self.controller.set_view_tool(None)
            self.drawing_area.set_navigation_tool(None)
            self.drawing_area.set_tool(tool_name)
            self.update_creation_fields(
                tool_name,
                self.controller.current_creation_method
            )

        self.update_active_tool_info()
        print("Выбран инструмент:", self.controller.current_tool)
        print("Выбран способ:", self.controller.current_creation_method)

    def update_creation_fields(self, tool_name, method_name):
        """Переключает страницу формы точного ввода."""

        page = None
        button_text = None

        if tool_name in (None, "segment"):
            page = self.segment_form_page
            button_text = "Построить отрезок"

        elif tool_name == "circle":
            circle_pages = {
                "center_radius": self.circle_form_page,
                "center_diameter": self.circle_form_page,
                "two_points": self.circle_two_points_page,
                "three_points": self.circle_three_points_page,
            }
            page = circle_pages.get(method_name, self.circle_form_page)
            button_text = "Построить окружность"
            self.circle_size_label.setText(
                "Диаметр:" if method_name == "center_diameter" else "Радиус:"
            )

        elif tool_name == "arc":
            page = (
                self.arc_center_angles_page
                if method_name == "center_angles"
                else self.arc_three_points_page
            )
            button_text = "Построить дугу"

        elif tool_name == "rectangle":
            pages = {
                "two_points": self.rectangle_two_points_page,
                "point_size": self.rectangle_point_size_page,
                "center_size": self.rectangle_center_size_page,
                "chamfer_rounding": self.rectangle_chamfer_page,
            }
            page = pages.get(method_name, self.rectangle_two_points_page)
            button_text = "Построить прямоугольник"

        if page is None:
            self.creation_form_widget.hide()
            self.build_button.hide()
            return

        self.creation_form_widget.setCurrentWidget(page)
        self.creation_form_widget.show()
        self.build_button.setText(button_text)
        self.build_button.show()

    def _read_number(self, field, field_name):
        """Считывает конечное вещественное число из поля."""

        value = float(field.text().strip().replace(",", "."))
        if not math.isfinite(value):
            raise ValueError(
                f"Поле «{field_name}» должно содержать конечное число."
            )
        return value

    def create_current_primitive(self):
        """Запускает построение активного примитива по введённым значениям."""

        tool_name = self.controller.current_tool

        if tool_name in (None, "segment"):
            self.create_segment()
        elif tool_name == "circle":
            self.create_circle()
        elif tool_name == "arc":
            self.create_arc()
        elif tool_name == "rectangle":
            self.create_rectangle()

    def create_circle(self):
        """Создаёт окружность выбранным способом точного ввода."""

        try:
            method = self.controller.current_creation_method

            if method in ("two_points", "three_points"):
                if method == "two_points":
                    p1 = Point(
                        self._read_number(self.circle_two_x1_input, "X первой точки"),
                        self._read_number(self.circle_two_y1_input, "Y первой точки")
                    )
                    p2 = Point(
                        self._read_number(self.circle_two_x2_input, "X второй точки"),
                        self._read_number(self.circle_two_y2_input, "Y второй точки")
                    )
                    center_x = (p1.x + p2.x) / 2
                    center_y = (p1.y + p2.y) / 2
                    radius = math.hypot(p2.x - p1.x, p2.y - p1.y) / 2
                else:
                    p1 = Point(
                        self._read_number(self.circle_three_x1_input, "X первой точки"),
                        self._read_number(self.circle_three_y1_input, "Y первой точки")
                    )
                    p2 = Point(
                        self._read_number(self.circle_three_x2_input, "X второй точки"),
                        self._read_number(self.circle_three_y2_input, "Y второй точки")
                    )
                    p3 = Point(
                        self._read_number(self.circle_three_x3_input, "X третьей точки"),
                        self._read_number(self.circle_three_y3_input, "Y третьей точки")
                    )

                    determinant = 2 * (
                        p1.x * (p2.y - p3.y)
                        + p2.x * (p3.y - p1.y)
                        + p3.x * (p1.y - p2.y)
                    )
                    if abs(determinant) < 1e-12:
                        raise ValueError(
                            "Три точки не должны лежать на одной прямой."
                        )

                    p1_sq = p1.x ** 2 + p1.y ** 2
                    p2_sq = p2.x ** 2 + p2.y ** 2
                    p3_sq = p3.x ** 2 + p3.y ** 2

                    center_x = (
                        p1_sq * (p2.y - p3.y)
                        + p2_sq * (p3.y - p1.y)
                        + p3_sq * (p1.y - p2.y)
                    ) / determinant
                    center_y = (
                        p1_sq * (p3.x - p2.x)
                        + p2_sq * (p1.x - p3.x)
                        + p3_sq * (p2.x - p1.x)
                    ) / determinant
                    radius = math.hypot(p1.x - center_x, p1.y - center_y)

            else:
                center_x = self._read_number(self.circle_x_input, "X центра")
                center_y = self._read_number(self.circle_y_input, "Y центра")
                size = self._read_number(self.circle_size_input, "Радиус/диаметр")
                if size <= 0:
                    raise ValueError("Радиус или диаметр должны быть больше нуля.")
                radius = size / 2 if method == "center_diameter" else size

            if radius <= 0 or not math.isfinite(radius):
                raise ValueError("Радиус окружности должен быть больше нуля.")

            circle = Circle(
                center=Point(center_x, center_y),
                radius=radius,
                style_id=self.current_style_id
            )
            self.drawing_area.add_primitive(circle)
            self.drawing_area.update()

        except (ValueError, TypeError) as error:
            QMessageBox.warning(
                self,
                "Ошибка ввода",
                f"Проверьте введённые параметры окружности.\\n{error}"
            )

    def create_arc(self):
        """Создаёт дугу по трём точкам или по центру, радиусу и углам."""

        try:
            if self.controller.current_creation_method == "center_angles":
                center_x = self._read_number(self.arc_center_x_input, "X центра")
                center_y = self._read_number(self.arc_center_y_input, "Y центра")
                radius = self._read_number(self.arc_radius_input, "Радиус")
                start_angle = self._read_number(
                    self.arc_start_angle_input, "Начальный угол"
                )
                end_angle = self._read_number(
                    self.arc_end_angle_input, "Конечный угол"
                )

                if radius <= 0:
                    raise ValueError("Радиус дуги должен быть больше нуля.")

                if self.angle_unit_combo.currentText() == "Градусы":
                    start_angle = math.radians(start_angle)
                    end_angle = math.radians(end_angle)

                arc = Arc(
                    center=Point(center_x, center_y),
                    radius=radius,
                    start_angle=start_angle,
                    end_angle=end_angle,
                    style_id=self.current_style_id
                )
            else:
                start = Point(
                    self._read_number(self.arc_x1_input, "X начальной точки"),
                    self._read_number(self.arc_y1_input, "Y начальной точки")
                )
                middle = Point(
                    self._read_number(self.arc_x2_input, "X второй точки"),
                    self._read_number(self.arc_y2_input, "Y второй точки")
                )
                end = Point(
                    self._read_number(self.arc_x3_input, "X конечной точки"),
                    self._read_number(self.arc_y3_input, "Y конечной точки")
                )
                arc = Arc.from_three_points(start, middle, end)
                arc.style_id = self.current_style_id

            self.drawing_area.add_primitive(arc)
            self.drawing_area.update()

        except (ValueError, TypeError, ZeroDivisionError) as error:
            QMessageBox.warning(
                self,
                "Ошибка ввода",
                f"Проверьте введённые параметры дуги.\\n{error}"
            )

    def create_rectangle(self):
        """Создаёт прямоугольник выбранным способом точного ввода."""

        try:
            method = self.controller.current_creation_method
            chamfer = 0.0
            corner_radius = 0.0

            if method == "two_points":
                first = Point(
                    self._read_number(self.rect_x1_input, "X₁"),
                    self._read_number(self.rect_y1_input, "Y₁")
                )
                second = Point(
                    self._read_number(self.rect_x2_input, "X₂"),
                    self._read_number(self.rect_y2_input, "Y₂")
                )

            elif method == "center_size":
                center_x = self._read_number(self.rect_center_x_input, "X центра")
                center_y = self._read_number(self.rect_center_y_input, "Y центра")
                width = self._read_number(
                    self.rect_center_width_input, "Ширина"
                )
                height = self._read_number(
                    self.rect_center_height_input, "Высота"
                )
                if width <= 0 or height <= 0:
                    raise ValueError("Ширина и высота должны быть больше нуля.")
                first = Point(center_x - width / 2, center_y - height / 2)
                second = Point(center_x + width / 2, center_y + height / 2)

            elif method == "chamfer_rounding":
                x = self._read_number(self.rect_chamfer_x_input, "X первой точки")
                y = self._read_number(self.rect_chamfer_y_input, "Y первой точки")
                width = self._read_number(
                    self.rect_chamfer_width_input, "Ширина"
                )
                height = self._read_number(
                    self.rect_chamfer_height_input, "Высота"
                )
                chamfer = self._read_number(
                    self.rect_chamfer_size_input, "Размер фаски"
                )
                corner_radius = self._read_number(
                    self.rect_rounding_size_input, "Радиус скругления"
                )
                if width <= 0 or height <= 0:
                    raise ValueError("Ширина и высота должны быть больше нуля.")
                if chamfer < 0 or corner_radius < 0:
                    raise ValueError("Фаска и радиус скругления не могут быть отрицательными.")
                first = Point(x, y)
                second = Point(x + width, y + height)

            else:  # point_size
                x = self._read_number(self.rect_point_x_input, "X точки")
                y = self._read_number(self.rect_point_y_input, "Y точки")
                width = self._read_number(
                    self.rect_point_width_input, "Ширина"
                )
                height = self._read_number(
                    self.rect_point_height_input, "Высота"
                )
                if width <= 0 or height <= 0:
                    raise ValueError("Ширина и высота должны быть больше нуля.")
                first = Point(x, y)
                second = Point(x + width, y + height)

            if first.x == second.x or first.y == second.y:
                raise ValueError(
                    "Противоположные точки должны задавать ненулевую ширину и высоту."
                )

            rectangle = Rectangle(
                first_point=first,
                second_point=second,
                chamfer=chamfer,
                corner_radius=corner_radius,
                style_id=self.current_style_id
            )
            self.drawing_area.add_primitive(rectangle)
            self.drawing_area.update()

        except (ValueError, TypeError) as error:
            QMessageBox.warning(
                self,
                "Ошибка ввода",
                f"Проверьте введённые параметры прямоугольника.\\n{error}"
            )

    def rotate_left(self):
        self.drawing_area.rotate_view(-15)

    def rotate_right(self):
        self.drawing_area.rotate_view(15)
        
    def rotate_left_90(self):
        self.drawing_area.rotate_view(-90)

    def rotate_right_90(self):
        self.drawing_area.rotate_view(90)
        
    def snap_left(self):
        self.drawing_area.snap_rotation(-1)

    def snap_right(self):
        self.drawing_area.snap_rotation(1)
        
    def zoom_in(self):
        self.drawing_area.zoom_view(1.15)


    def zoom_out(self):
        self.drawing_area.zoom_view(1 / 1.15)


    def create_shortcuts(self):
        """Создаёт горячие клавиши для поворота рабочей области."""

        # Поворот налево на 15 градусов.
        self.rotate_left_shortcut = QShortcut(
            QKeySequence("Left"), self
        )
        self.rotate_left_shortcut.activated.connect(self.rotate_left)

        # Поворот направо на 15 градусов.
        self.rotate_right_shortcut = QShortcut(
            QKeySequence("Right"), self
        )
        self.rotate_right_shortcut.activated.connect(self.rotate_right)

        # Поворот налево на 90 градусов.
        self.rotate_left_90_shortcut = QShortcut(
            QKeySequence("Shift+Alt+Left"), self
        )
        self.rotate_left_90_shortcut.activated.connect(self.rotate_left_90)

        # Поворот направо на 90 градусов.
        self.rotate_right_90_shortcut = QShortcut(
            QKeySequence("Shift+Alt+Right"), self
        )
        self.rotate_right_90_shortcut.activated.connect(self.rotate_right_90)
        
        # Привязка налево к углу 90°.
        self.rotate_left_90_shortcut = QShortcut(
            QKeySequence("Shift+Left"), self
        )
        self.rotate_left_90_shortcut.activated.connect(self.snap_left)

        # Привязка направо к углу 90°.
        self.rotate_right_90_shortcut = QShortcut(
            QKeySequence("Shift+Right"), self
        )
        self.rotate_right_90_shortcut.activated.connect(self.snap_right)
        
        self.zoom_in_shortcut = QShortcut(
            QKeySequence("Ctrl++"), self
        )
        self.zoom_in_shortcut.activated.connect(self.zoom_in)

        self.zoom_out_shortcut = QShortcut(
            QKeySequence("Ctrl+-"), self
        )
        self.zoom_out_shortcut.activated.connect(self.zoom_out)
        
    def reset_view(self):
        """Возвращает рабочую область к исходному виду."""

        self.drawing_area.zoom = 1.0
        self.drawing_area.view_rotation = 0.0

        self.drawing_area.origin_x = (
            self.drawing_area.width() / 2
        )
        self.drawing_area.origin_y = (
            self.drawing_area.height() / 2
        )

        self.drawing_area.update()
        self.drawing_area.view_changed.emit()
        
    def update_cursor_info(self, x, y):
        """Отображает мировые координаты курсора."""

        self.cursor_info.setText(
            f"Координаты курсора: X: {x:.3f}, Y: {y:.3f}"
        )


    def update_view_info(self):
        """Обновляет масштаб и угол поворота."""

        self.zoom_info.setText(
            f"Масштаб: {self.drawing_area.zoom:.2f}×"
        )

        self.rotation_info.setText(
            f"Угол поворота: {self.drawing_area.view_rotation:.1f}°"
        )


    def update_active_tool_info(self):
        """Отображает название активного инструмента."""

        if self.controller.current_view_tool == "hand":
            tool_name = "Рука"

        elif self.controller.current_tool == "segment":
            tool_name = "Отрезок"

        elif self.controller.current_tool == "delete":
            tool_name = "Удаление"

        else:
            tool_name = "Нет"

        self.tool_info.setText(
            f"Активный инструмент: {tool_name}"
        )