from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QToolButton,
    QButtonGroup,
    QMenu,
    QGraphicsSceneContextMenuEvent
)


class ToolPanel(QFrame):
    """Вертикальная панель инструментов САПР."""

    # Сигнал передаёт название выбранного инструмента.
    tool_changed = Signal(str)
    creation_method_changed = Signal(str, str)
    # Способы создания геометрических примитивов.
    CREATION_METHODS = {
        "circle": {
            "center_radius": "Центр и радиус",
            "center_diameter": "Центр и диаметр",
            "two_points": "Две точки",
            "three_points": "Три точки на окружности",
        },

        "arc": {
            "three_points": "Три точки",
            "center_angles": "Центр, начальный и конечный углы",
        },

        "rectangle": {
            "two_points": "Две противоположные точки",
            "point_size": "Точка, ширина и высота",
            "center_size": "Центр, ширина и высота",
            "chamfer_rounding": "С фасками и скруглениями",
        },
    }
    def __init__(self, controller):
        super().__init__()

        # Сохраняем ссылку на контроллер приложения.
        self.controller = controller

        # Настраиваем внешний вид панели.
        self.setFixedWidth(80)
        self.setFrameShape(QFrame.Shape.StyledPanel)

        # Создаём вертикальное расположение элементов.
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(6)

        # Группа обеспечивает выбор только одной кнопки.
        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)

        # Сохраняем кнопки по названиям инструментов.
        self.buttons = {}

        # Создаём только необходимые инструменты.
        # Создаём инструменты построения.
        self.create_tool_button(
            layout, "segment", "Отрезок"
        )
        self.create_tool_button(
            layout, "circle", "Окружность",
            self.CREATION_METHODS.get("circle")
        )

        self.create_tool_button(
            layout, "arc", "Дуга",
            self.CREATION_METHODS.get("arc")
        )

        self.create_tool_button(
            layout, "rectangle", "Прямоугольник",
            self.CREATION_METHODS.get("rectangle")
        )
        self.create_tool_button(
            layout, "ellipse", "Эллипс"
        )
        self.create_tool_button(
            layout, "polygon", "Многоугольник"
        )
        self.create_tool_button(
            layout, "spline", "Сплайн"
        )

        # Инструменты редактирования.
        self.create_tool_button(
            layout, "delete", "Удалить"
        )
        print("Состояние кнопок:")
        for name, button in self.buttons.items():
            print(name, button.isChecked())

        # Оставшееся место занимает пустое пространство.
        layout.addStretch()

    
    def create_tool_button(
        self,
        layout,
        tool_name,
        title,
        creation_methods=None
    ):
        """Создаёт кнопку и подключает её к контроллеру."""

        button = QToolButton()
        button.setText(title)
        button.setCheckable(True)
        button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextUnderIcon
        )

        self.button_group.addButton(button)
        self.buttons[tool_name] = button

        button.setStyleSheet("""...""")

        if creation_methods:
            # Создаём меню способов построения.
            menu = QMenu(button)

            for method_name, method_title in creation_methods.items():
                action = menu.addAction(method_title)

                action.triggered.connect(
                    lambda checked=False,
                    name=tool_name,
                    method=method_name:
                        self.select_creation_method(name, method)
                )

            button.setMenu(menu)
            button.setPopupMode(
                QToolButton.ToolButtonPopupMode.MenuButtonPopup
            )

            # Основная часть кнопки выбирает инструмент.
            button.clicked.connect(
                lambda checked=False, name=tool_name:
                    self.select_tool(name)
            )

        else:
            button.clicked.connect(
                lambda checked=False, name=tool_name:
                    self.select_tool(name)
            )

        layout.addWidget(button)


    def select_creation_method(self, tool_name, method_name):
        """Выбирает инструмент и способ построения."""

        accepted = self.controller.set_tool(
            tool_name,
            creation_method=method_name
        )

        if not accepted:
            self.set_current_tool(self.controller.current_tool)
            return

        self.set_current_tool(tool_name)

        # Сначала активируем инструмент.
        self.tool_changed.emit(tool_name)

        # Затем передаём выбранный способ.
        self.creation_method_changed.emit(
            tool_name,
            method_name
        )

    def select_tool(self, tool_name):
        """Выбирает инструмент через контроллер."""

        accepted = self.controller.set_tool(tool_name)

        if accepted:
            self.set_current_tool(tool_name)

            # Сообщаем рабочей области о смене инструмента.
            self.tool_changed.emit(tool_name)
        else:
            # Возвращаем выделение к текущему инструменту.
            self.set_current_tool(
                self.controller.current_tool
            )

    def set_current_tool(self, tool_name):
        """Устанавливает подсветку выбранного инструмента."""

        button = self.buttons.get(tool_name)

        if button is not None:
            button.setChecked(True)
        else:
            # Если инструмент сброшен, снимаем выделение.
            self.button_group.setExclusive(False)

            for tool_button in self.buttons.values():
                tool_button.setChecked(False)

            self.button_group.setExclusive(True)
            
    def get_current_tool(self):
        """Возвращает название выбранного инструмента."""

        for tool_name, button in self.buttons.items():
            if button.isChecked():
                return tool_name

        return None
