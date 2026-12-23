
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QPainter, QPen, QIcon, QPixmap
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QToolButton,
    QComboBox,
)

from PySide6.QtGui import QIcon
from ui.line_style_dialog import LineStylePreview

class NavigationPanel(QWidget):
    """Панель навигации рабочей области."""

    hand_clicked = Signal()
    zoom_in_clicked = Signal()
    zoom_out_clicked = Signal()
    fit_all_clicked = Signal()
    rotate_left_clicked = Signal()
    rotate_right_clicked = Signal()
    reset_view_clicked = Signal()
    line_style_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 4, 5, 4)
        layout.setSpacing(6)

        # Инструмент перемещения.
        self.hand_button = self.create_button("Рука", "Перемещение рабочей области")
        self.hand_button.setCheckable(True)
        self.hand_button.clicked.connect(self.hand_clicked.emit)
        layout.addWidget(self.hand_button)

        # Увеличение масштаба.
        zoom_in_button = self.create_button("Zoom +", "Увеличить масштаб")
        zoom_in_button.clicked.connect(self.zoom_in_clicked.emit)
        layout.addWidget(zoom_in_button)

        # Уменьшение масштаба.
        zoom_out_button = self.create_button("Zoom −", "Уменьшить масштаб")
        zoom_out_button.clicked.connect(self.zoom_out_clicked.emit)
        layout.addWidget(zoom_out_button)

        # Показать весь чертёж.
        fit_all_button = self.create_button("Показать всё", "Вписать весь чертёж")
        fit_all_button.clicked.connect(self.fit_all_clicked.emit)
        layout.addWidget(fit_all_button)

        layout.addSpacing(12)

        # Поворот рабочей области.
        rotate_left_button = self.create_button("↶", "Поворот налево")
        rotate_left_button.clicked.connect(self.rotate_left_clicked.emit)
        layout.addWidget(rotate_left_button)

        rotate_right_button = self.create_button("↷", "Поворот направо")
        rotate_right_button.clicked.connect(self.rotate_right_clicked.emit)
        layout.addWidget(rotate_right_button)

        layout.addSpacing(12)

        # Сброс вида.
        reset_button = self.create_button("Сбросить вид", "Вернуть исходный вид")
        reset_button.clicked.connect(self.reset_view_clicked.emit)
        layout.addWidget(reset_button)
        
        layout.addSpacing(12)

        # Выбор текущего стиля для новых объектов.
        self.line_style_combo = QComboBox()
        self.line_style_combo.setMinimumWidth(190)
        self.line_style_combo.setToolTip(
            "Текущий стиль для новых объектов"
        )

        self.line_style_combo.currentIndexChanged.connect(
            self.on_line_style_changed
        )

        layout.addWidget(self.line_style_combo)
        
        # Кнопки быстрого доступа к популярным стилям.
        # Кнопки быстрого доступа к популярным стилям.
        self.style_buttons = {}

        layout.addSpacing(5)

        self.style_buttons["continuous_main"] = (
            self.create_style_button(
                "continuous_main",
                "Сплошная основная"
            )
        )
        layout.addWidget(
            self.style_buttons["continuous_main"]
        )

        self.style_buttons["continuous_thin"] = (
            self.create_style_button(
                "continuous_thin",
                "Сплошная тонкая"
            )
        )
        layout.addWidget(
            self.style_buttons["continuous_thin"]
        )

        self.style_buttons["dashed"] = (
            self.create_style_button(
                "dashed",
                "Штриховая"
            )
        )
        layout.addWidget(
            self.style_buttons["dashed"]
        )

        self.style_buttons["dash_dot_thin"] = (
            self.create_style_button(
                "dash_dot_thin",
                "Штрихпунктирная тонкая"
            )
        )
        layout.addWidget(
            self.style_buttons["dash_dot_thin"]
        )

        layout.addStretch()

    def create_button(self, text, tooltip):
        """Создаёт кнопку панели навигации."""

        button = QToolButton()
        button.setText(text)
        button.setToolTip(tooltip)
        button.setAutoRaise(False)

        return button

    def set_hand_active(self, active):
        """Обновляет состояние кнопки Рука."""

        self.hand_button.setChecked(active)
        
    def create_style_button(self, style_id, name):
        """Создаёт кнопку быстрого выбора стиля линии."""

        button = QToolButton()
        button.setToolTip(name)
        button.setFixedSize(42, 30)
        button.setAutoRaise(False)

        button.clicked.connect(
            lambda checked=False, sid=style_id:
            self.select_style_from_button(sid)
        )

        return button

    def select_style_from_button(self, style_id):
        """Выбирает стиль через кнопку быстрого доступа."""

        index = self.line_style_combo.findData(style_id)

        if index < 0:
            return

        self.line_style_combo.setCurrentIndex(index)

        # Если стиль уже был выбран, сигнал списка не сработает.
        # Поэтому отправляем сигнал явно.
        self.line_style_changed.emit(style_id)
        
    def set_line_styles(self, styles, current_style_id):
        """Заполняет список стилей и обновляет превью кнопок."""

        self.line_style_combo.blockSignals(True)
        self.line_style_combo.clear()

        # Заполняем выпадающий список.
        for style in styles:
            self.line_style_combo.addItem(
                style.name,
                style.id
            )

        index = self.line_style_combo.findData(
            current_style_id
        )

        if index >= 0:
            self.line_style_combo.setCurrentIndex(index)

        self.line_style_combo.blockSignals(False)

        # Обновляем графические образцы на кнопках.
        for style in styles:

            button = self.style_buttons.get(style.id)

            if button is None:
                continue

            preview = LineStylePreview(style)
            preview.resize(90, 24)
            preview.ensurePolished()

            button.setIcon(QIcon(preview.grab()))
            button.setIconSize(preview.size())

    def on_line_style_changed(self, index):
        """Передаёт выбранный идентификатор стиля."""

        style_id = self.line_style_combo.itemData(index)

        if style_id is not None:
            self.line_style_changed.emit(style_id)
