#диалоговое окно для управления стилями линий
from dataclasses import replace
import math

from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPen, QPainterPath
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QDoubleSpinBox,
    QVBoxLayout,
    QFormLayout,
    QWidget,
    QDialogButtonBox,
    QInputDialog,
    QComboBox
)
from uuid import uuid4

from styles.line_styles import LineStyle

class LineStylePreview(QWidget):
    """Виджет для отображения образца стиля линии."""

    def __init__(self, style=None, parent=None):
        super().__init__(parent)

        self.style = style
        self.setMinimumSize(120, 28)

    def set_style(self, style):
        """Устанавливает стиль для предпросмотра."""
        self.style = style
        self.update()

    def paintEvent(self, event):
        if self.style is None:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        style = self.style

        # Переводим толщину из миллиметров в экранные пиксели.
        thickness = max(1.0, style.thickness * 96 / 25.4)

        pen = QPen(Qt.GlobalColor.black)
        pen.setWidthF(thickness)
        pen.setCapStyle(Qt.PenCapStyle.FlatCap)

        if style.render_mode in {"dashed", "dash_dot", "dash_dot_dot"}:
            if style.dash_pattern:
                # Qt принимает длины элементов шаблона
                # относительно толщины пера.
                pattern = [
                    max(0.1, value * 96 / 25.4 / thickness)
                    for value in style.dash_pattern
                ]
                pen.setDashPattern(pattern)

        painter.setPen(pen)

        left = 8
        right = self.width() - 8
        center_y = self.height() / 2

        if style.render_mode == "wavy":
            path = QPainterPath()
            path.moveTo(left, center_y)

            amplitude = 3.0
            wavelength = 18.0

            x = left
            while x <= right:
                y = center_y + amplitude * math.sin(
                    (x - left) * 2 * math.pi / wavelength
                )
                path.lineTo(x, y)
                x += 1

            painter.drawPath(path)

        elif style.render_mode == "break":
            path = QPainterPath()
            path.moveTo(left, center_y)

            x = left
            direction = 1

            while x < right:
                x += 12
                direction *= -1
                path.lineTo(x, center_y + direction * 3)

            path.lineTo(right, center_y)
            painter.drawPath(path)

        else:
            painter.drawLine(
                int(left),
                int(center_y),
                int(right),
                int(center_y)
            )

        painter.end()


class LineStyleDialog(QDialog):
    """Окно просмотра и редактирования стилей линий."""

    def __init__(self, style_manager, parent=None, get_segments=None):
        super().__init__(parent)

        self.style_manager = style_manager
        self.current_style = None

        # Функция для получения актуального списка отрезков.
        self.get_segments = get_segments

        self.setWindowTitle("Управление стилями линий")
        self.setMinimumSize(700, 450)

        self.create_interface()
        self.load_styles()

    def create_interface(self):
        """Создаёт интерфейс окна."""

        main_layout = QVBoxLayout(self)

        content_layout = QHBoxLayout()

        # Левая часть — список стилей.
        left_layout = QVBoxLayout()

        left_layout.addWidget(QLabel("Доступные стили:"))

        self.style_list = QListWidget()
        self.style_list.currentItemChanged.connect(
            self.select_style
        )

        left_layout.addWidget(self.style_list)

        content_layout.addLayout(left_layout, 1)

        # Правая часть — параметры выбранного стиля.
        right_layout = QVBoxLayout()

        right_layout.addWidget(QLabel("Параметры стиля:"))

        self.style_name_label = QLabel("Выберите стиль")
        self.style_name_label.setStyleSheet(
            "font-size: 15px; font-weight: bold;"
        )

        right_layout.addWidget(self.style_name_label)

        # Предпросмотр выбранного стиля.
        right_layout.addWidget(QLabel("Предпросмотр:"))

        self.large_preview = LineStylePreview()
        self.large_preview.setMinimumHeight(55)

        right_layout.addWidget(self.large_preview)

        # Поля параметров.
        form = QFormLayout()

        self.thickness_input = QDoubleSpinBox()
        self.thickness_input.setDecimals(2)
        self.thickness_input.setSingleStep(0.05)
        self.thickness_input.setSuffix(" мм")

        form.addRow("Толщина линии:", self.thickness_input)

        self.dash_pattern_input = QLineEdit()
        self.dash_pattern_input.setPlaceholderText(
            "Например: 6, 2"
        )

        form.addRow(
            "Шаблон штриховки (мм):",
            self.dash_pattern_input
        )

        right_layout.addLayout(form)

        hint = QLabel(
            "Для несплошных линий укажите длины штрихов "
            "и промежутков через запятую."
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: gray;")

        right_layout.addWidget(hint)

        self.save_button = QPushButton("Сохранить изменения")
        self.save_button.clicked.connect(self.save_changes)

        right_layout.addWidget(self.save_button)
        
        # Создание пользовательского стиля.
        self.create_style_button = QPushButton(
            "Создать пользовательский стиль"
        )
        self.create_style_button.clicked.connect(
            self.create_custom_style
        )

        right_layout.addWidget(self.create_style_button)
        
        # Переименование пользовательского стиля.
        self.rename_style_button = QPushButton(
            "Переименовать пользовательский стиль"
        )
        self.rename_style_button.clicked.connect(
            self.rename_custom_style
        )
        self.rename_style_button.setEnabled(False)

        right_layout.addWidget(self.rename_style_button)
        
        # Удаление пользовательского стиля.
        self.delete_style_button = QPushButton(
            "Удалить пользовательский стиль"
        )
        self.delete_style_button.clicked.connect(
            self.delete_custom_style
        )
        self.delete_style_button.setEnabled(False)

        right_layout.addWidget(self.delete_style_button)

        right_layout.addStretch()

        content_layout.addLayout(right_layout, 2)

        main_layout.addLayout(content_layout)

        # Нижняя кнопка закрытия.
        close_button = QPushButton("Закрыть")
        close_button.clicked.connect(self.accept)

        main_layout.addWidget(close_button)

        # При изменении полей обновляем предпросмотр.
        self.thickness_input.valueChanged.connect(
            self.update_preview
        )
        self.dash_pattern_input.textChanged.connect(
            self.update_preview
        )
        
    
    def rename_custom_style(self):
        """Переименовывает пользовательский стиль."""

        if self.current_style is None:
            return

        # Защита стандартных стилей.
        if self.current_style.is_default:
            QMessageBox.warning(
                self,
                "Переименование недоступно",
                "Стандартные стили нельзя переименовывать."
            )
            return

        old_style = self.current_style

        # Открываем окно ввода нового названия.
        new_name, accepted = QInputDialog.getText(
            self,
            "Переименование стиля",
            "Введите новое название:",
            text=old_style.name
        )

        if not accepted:
            return

        new_name = new_name.strip()

        # Проверяем пустое название.
        if not new_name:
            QMessageBox.warning(
                self,
                "Ошибка",
                "Название стиля не может быть пустым."
            )
            return

        # Проверяем уникальность названия.
        for style in self.style_manager.get_all_styles():
            if (
                style.id != old_style.id
                and style.name.casefold() == new_name.casefold()
            ):
                QMessageBox.warning(
                    self,
                    "Ошибка",
                    "Стиль с таким названием уже существует."
                )
                return

        try:
            # Переименовываем стиль через менеджер.
            self.style_manager.rename_style(
                old_style.id,
                new_name
            )

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Ошибка переименования",
                str(error)
            )
            return

        # Обновляем список стилей.
        style_id = old_style.id
        self.load_styles()

        # Повторно выбираем переименованный стиль.
        for index in range(self.style_list.count()):
            item = self.style_list.item(index)

            if item.data(Qt.ItemDataRole.UserRole) == style_id:
                self.style_list.setCurrentItem(item)
                break

        QMessageBox.information(
            self,
            "Стили линий",
            f"Стиль успешно переименован в «{new_name}»."
        )


    def delete_custom_style(self):
        """Удаляет пользовательский стиль, если он не используется."""

        if self.current_style is None:
            return

        style = self.current_style

        # Защита стандартных стилей.
        if style.is_default:
            QMessageBox.warning(
                self,
                "Удаление недоступно",
                "Стандартные стили нельзя удалять."
            )
            return

        # Получаем актуальный список отрезков.
        segments = (
            self.get_segments()
            if self.get_segments is not None
            else []
        )

        # Проверяем, используется ли стиль существующими отрезками.
        used_segments = [
            segment
            for segment in segments
            if segment.style_id == style.id
        ]

        if used_segments:
            QMessageBox.warning(
                self,
                "Удаление невозможно",
                f"Стиль «{style.name}» используется "
                f"{len(used_segments)} отрезком(ами).\n\n"
                "Сначала назначьте этим отрезкам другой стиль."
            )
            return

        # Запрашиваем подтверждение удаления.
        answer = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Вы действительно хотите удалить стиль "
            f"«{style.name}»?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.style_manager.remove_style(style.id)

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Ошибка удаления",
                str(error)
            )
            return

        # Сбрасываем выбранный стиль и обновляем список.
        self.current_style = None
        self.load_styles()

        QMessageBox.information(
            self,
            "Стили линий",
            f"Стиль «{style.name}» успешно удалён."
        )


    def load_styles(self):
        """Загружает все стили в список."""

        self.style_list.clear()

        for style in self.style_manager.get_all_styles():
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, style.id)
            item.setSizeHint(
                QWidget().sizeHint()
            )

            self.style_list.addItem(item)

            # Строка списка: образец линии + название.
            row_widget = QWidget()
            row_layout = QHBoxLayout(row_widget)
            row_layout.setContentsMargins(5, 3, 5, 3)

            preview = LineStylePreview(style)
            preview.setFixedWidth(120)

            name_label = QLabel(style.name)

            row_layout.addWidget(preview)
            row_layout.addWidget(name_label, 1)

            item.setSizeHint(row_widget.sizeHint())
            self.style_list.setItemWidget(item, row_widget)

        if self.style_list.count() > 0:
            self.style_list.setCurrentRow(0)

    def select_style(self, current, previous=None):
        """Отображает параметры выбранного стиля."""

        if current is None:
            self.current_style = None
            self.rename_style_button.setEnabled(False)
            return

        style_id = current.data(Qt.ItemDataRole.UserRole)
        style = self.style_manager.get_style(style_id)

        if style is None:
            return

        self.current_style = style
        # Переименовывать можно только пользовательские стили.
        self.rename_style_button.setEnabled(
            not style.is_default
        )
        
        self.delete_style_button.setEnabled(
            not style.is_default
        )

        self.style_name_label.setText(style.name)

        # Ограничения толщины зависят от категории линии.
        if style.line_weight == "main":
            minimum = self.style_manager.MAIN_THICKNESS_MIN
            maximum = self.style_manager.MAIN_THICKNESS_MAX

        elif style.line_weight == "thin":
            minimum = self.style_manager.THIN_THICKNESS_MIN
            maximum = self.style_manager.THIN_THICKNESS_MAX

        else:
            minimum = 0.01
            maximum = 5.0

        self.thickness_input.blockSignals(True)
        self.thickness_input.setRange(minimum, maximum)
        self.thickness_input.setValue(style.thickness)
        self.thickness_input.blockSignals(False)

        self.dash_pattern_input.blockSignals(True)
        self.dash_pattern_input.setText(
            ", ".join(str(value) for value in style.dash_pattern)
        )
        self.dash_pattern_input.blockSignals(False)

        # Для сплошных, волнистых линий и линий с изломами
        # шаблон штриховки не используется.
        supports_pattern = style.render_mode in {
            "dashed",
            "dash_dot",
            "dash_dot_dot"
        }

        self.dash_pattern_input.setEnabled(supports_pattern)

        self.update_preview()

    def update_preview(self):
        """Обновляет предпросмотр при изменении параметров."""

        if self.current_style is None:
            return

        pattern = self.current_style.dash_pattern

        if self.dash_pattern_input.isEnabled():
            try:
                text = self.dash_pattern_input.text().strip()

                if text:
                    pattern = tuple(
                        float(value.strip())
                        for value in text.split(",")
                    )
            except ValueError:
                return

        preview_style = replace(
            self.current_style,
            thickness=self.thickness_input.value(),
            dash_pattern=pattern
        )

        self.large_preview.set_style(preview_style)

    def save_changes(self):
        """Сохраняет изменения выбранного стиля."""

        if self.current_style is None:
            return

        pattern = self.current_style.dash_pattern

        if self.dash_pattern_input.isEnabled():
            try:
                pattern = tuple(
                    float(value.strip())
                    for value in self.dash_pattern_input.text().split(",")
                    if value.strip()
                )

                if not pattern:
                    raise ValueError(
                        "Шаблон штриховки не может быть пустым."
                    )

                if len(pattern) % 2 != 0:
                    raise ValueError(
                        "Укажите чётное количество значений: "
                        "штрих, промежуток, штрих, промежуток."
                    )

                if any(value <= 0 for value in pattern):
                    raise ValueError(
                        "Все значения должны быть больше нуля."
                    )

            except ValueError as error:
                QMessageBox.warning(
                    self,
                    "Некорректный шаблон",
                    str(error)
                )
                return

        try:
            self.style_manager.update_style(
                self.current_style.id,
                thickness=self.thickness_input.value(),
                dash_pattern=pattern
            )

        except (ValueError, TypeError) as error:
            QMessageBox.warning(
                self,
                "Ошибка сохранения",
                str(error)
            )
            return

        QMessageBox.information(
            self,
            "Стили линий",
            "Изменения успешно сохранены."
        )

        # Получаем обновлённый объект стиля.
        style_id = self.current_style.id
        self.current_style = self.style_manager.get_style(style_id)

        self.load_styles()

        # Повторно выбираем изменённый стиль.
        for index in range(self.style_list.count()):
            item = self.style_list.item(index)

            if item.data(Qt.ItemDataRole.UserRole) == style_id:
                self.style_list.setCurrentItem(item)
                break
            
    
    def create_custom_style(self):
        """Создаёт новый пользовательский стиль."""

        dialog = QDialog(self)
        dialog.setWindowTitle("Создание пользовательского стиля")
        dialog.setMinimumWidth(350)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        # Название стиля.
        name_input = QLineEdit()
        name_input.setPlaceholderText("Например: Моя штриховая")
        form.addRow("Название:", name_input)

        # Тип линии.
        render_mode_input = QComboBox()

        render_modes = [
            ("Сплошная", "solid"),
            ("Штриховая", "dashed"),
            ("Штрихпунктирная", "dash_dot"),
            ("Штрихпунктирная с двумя точками", "dash_dot_dot"),
            ("Волнистая", "wavy"),
            ("С изломами", "break")
        ]

        for name, mode in render_modes:
            render_mode_input.addItem(name, mode)

        form.addRow("Тип линии:", render_mode_input)

        # Толщина.
        thickness_input = QDoubleSpinBox()
        thickness_input.setRange(0.01, 5.0)
        thickness_input.setDecimals(2)
        thickness_input.setSingleStep(0.05)
        thickness_input.setValue(0.5)
        thickness_input.setSuffix(" мм")

        form.addRow("Толщина:", thickness_input)

        # Шаблон штриховки.
        pattern_input = QLineEdit("6, 2")
        pattern_input.setPlaceholderText("Например: 6, 2")

        form.addRow("Штрихи и промежутки:", pattern_input)

        def update_pattern_enabled():
            mode = render_mode_input.currentData()

            pattern_input.setEnabled(
                mode in {"dashed", "dash_dot", "dash_dot_dot"}
            )

        render_mode_input.currentIndexChanged.connect(
            update_pattern_enabled
        )

        update_pattern_enabled()

        layout.addLayout(form)

        # Кнопки создания и отмены.
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        layout.addWidget(buttons)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        # Проверяем название.
        name = name_input.text().strip()

        if not name:
            QMessageBox.warning(
                self,
                "Ошибка",
                "Введите название стиля."
            )
            return

        if any(
            style.name.casefold() == name.casefold()
            for style in self.style_manager.get_all_styles()
        ):
            QMessageBox.warning(
                self,
                "Ошибка",
                "Стиль с таким названием уже существует."
            )
            return

        # Получаем тип линии.
        render_mode = render_mode_input.currentData()

        # Получаем шаблон штриховки.
        pattern = ()

        if render_mode in {"dashed", "dash_dot", "dash_dot_dot"}:
            try:
                pattern = tuple(
                    float(value.strip())
                    for value in pattern_input.text().split(",")
                )

                if not pattern or len(pattern) % 2 != 0:
                    raise ValueError(
                        "Нужно указать чётное количество значений."
                    )

                if any(value <= 0 for value in pattern):
                    raise ValueError(
                        "Все значения должны быть больше нуля."
                    )

            except ValueError as error:
                QMessageBox.warning(
                    self,
                    "Ошибка шаблона",
                    str(error)
                )
                return

        # Создаём объект стиля.
        style = LineStyle(
            id=f"custom_{uuid4().hex[:8]}",
            name=name,
            thickness=thickness_input.value(),
            render_mode=render_mode,
            dash_pattern=pattern,
            line_weight="custom",
            is_default=False
        )

        try:
            self.style_manager.add_style(style)

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Ошибка создания",
                str(error)
            )
            return

        # Обновляем список и выбираем новый стиль.
        self.load_styles()

        for index in range(self.style_list.count()):
            item = self.style_list.item(index)

            if item.data(Qt.ItemDataRole.UserRole) == style.id:
                self.style_list.setCurrentItem(item)
                break

        QMessageBox.information(
            self,
            "Стили линий",
            f"Стиль «{name}» успешно создан."
        )

