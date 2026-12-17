
from dataclasses import dataclass, replace
from typing import Callable


@dataclass
class LineStyle:
    """
    Описание одного стиля линии.

    thickness — толщина линии в миллиметрах.
    dash_pattern — последовательность длин штрихов и промежутков в мм.
    render_mode — способ построения линии.
    line_weight — категория толщины: main, thin или custom.
    """

    id: str
    name: str
    thickness: float
    render_mode: str = "solid"
    dash_pattern: tuple[float, ...] = ()
    line_weight: str = "custom"
    description: str = ""
    is_default: bool = False

    def __post_init__(self):
        if not self.id:
            raise ValueError("У стиля должен быть идентификатор.")

        if not self.name:
            raise ValueError("У стиля должно быть название.")

        if self.thickness <= 0:
            raise ValueError("Толщина линии должна быть больше нуля.")

        if self.render_mode not in {
            "solid",
            "dashed",
            "dash_dot",
            "dash_dot_dot",
            "wavy",
            "break"
        }:
            raise ValueError("Неизвестный тип отрисовки линии.")

        if self.line_weight not in {"main", "thin", "custom"}:
            raise ValueError("Неизвестная категория толщины.")

        if any(value <= 0 for value in self.dash_pattern):
            raise ValueError("Длины штрихов и промежутков должны быть положительными.")


class LineStyleManager:
    """
    Централизованное хранилище стилей линий.

    Управляет стандартными и пользовательскими стилями.
    При изменении палитры уведомляет подписанные компоненты.
    """

    MAIN_THICKNESS_MIN = 0.5
    MAIN_THICKNESS_MAX = 1.4
    MAIN_THICKNESS_DEFAULT = 0.8

    THIN_THICKNESS_MIN = 0.25
    THIN_THICKNESS_MAX = 0.7
    THIN_THICKNESS_DEFAULT = 0.4

    def __init__(self):
        self._styles: dict[str, LineStyle] = {}
        self._listeners: list[Callable] = []

        self._create_default_styles()

    def _create_default_styles(self):
        """Создаёт восемь предустановленных стилей."""

        default_styles = [
            LineStyle(
                id="continuous_main",
                name="Сплошная основная",
                thickness=self.MAIN_THICKNESS_DEFAULT,
                render_mode="solid",
                line_weight="main",
                is_default=True
            ),
            LineStyle(
                id="continuous_thin",
                name="Сплошная тонкая",
                thickness=self.THIN_THICKNESS_DEFAULT,
                render_mode="solid",
                line_weight="thin",
                is_default=True
            ),
            LineStyle(
                id="continuous_wavy",
                name="Сплошная волнистая",
                thickness=self.THIN_THICKNESS_DEFAULT,
                render_mode="wavy",
                line_weight="thin",
                is_default=True
            ),
            LineStyle(
                id="dashed",
                name="Штриховая",
                thickness=self.THIN_THICKNESS_DEFAULT,
                render_mode="dashed",
                dash_pattern=(6.0, 2.0),
                line_weight="thin",
                is_default=True
            ),
            LineStyle(
                id="dash_dot_thick",
                name="Штрихпунктирная утолщённая",
                thickness=self.MAIN_THICKNESS_DEFAULT,
                render_mode="dash_dot",
                dash_pattern=(10.0, 2.0, 1.0, 2.0),
                line_weight="main",
                is_default=True
            ),
            LineStyle(
                id="dash_dot_thin",
                name="Штрихпунктирная тонкая",
                thickness=self.THIN_THICKNESS_DEFAULT,
                render_mode="dash_dot",
                dash_pattern=(10.0, 2.0, 1.0, 2.0),
                line_weight="thin",
                is_default=True
            ),
            LineStyle(
                id="dash_dot_dot",
                name="Штрихпунктирная с двумя точками",
                thickness=self.THIN_THICKNESS_DEFAULT,
                render_mode="dash_dot_dot",
                dash_pattern=(10.0, 2.0, 1.0, 2.0, 1.0, 2.0),
                line_weight="thin",
                is_default=True
            ),
            LineStyle(
                id="continuous_break",
                name="Сплошная тонкая с изломами",
                thickness=self.THIN_THICKNESS_DEFAULT,
                render_mode="break",
                line_weight="thin",
                is_default=True
            )
        ]

        for style in default_styles:
            self._styles[style.id] = style

    def get_style(self, style_id: str) -> LineStyle | None:
        """Возвращает стиль по его идентификатору."""
        return self._styles.get(style_id)

    def get_all_styles(self) -> list[LineStyle]:
        """Возвращает все доступные стили."""
        return list(self._styles.values())

    def get_default_styles(self) -> list[LineStyle]:
        """Возвращает только стандартные стили."""
        return [
            style for style in self._styles.values()
            if style.is_default
        ]

    def get_custom_styles(self) -> list[LineStyle]:
        """Возвращает только пользовательские стили."""
        return [
            style for style in self._styles.values()
            if not style.is_default
        ]

    def add_style(self, style: LineStyle):
        """Добавляет пользовательский стиль."""

        if style.id in self._styles:
            raise ValueError(f"Стиль с ID '{style.id}' уже существует.")

        if style.is_default:
            raise ValueError("Нельзя добавлять пользовательский стиль как стандартный.")

        self._validate_thickness(style)

        self._styles[style.id] = style
        self._notify_changed()

    def update_style(self, style_id: str, **changes):
        """Изменяет параметры существующего стиля."""

        style = self.get_style(style_id)

        if style is None:
            raise ValueError(f"Стиль '{style_id}' не найден.")

        if "id" in changes or "is_default" in changes:
            raise ValueError("Нельзя изменять идентификатор и статус стиля.")

        if style.is_default and "name" in changes:
            raise ValueError("Нельзя переименовывать стандартные стили.")

        updated_style = replace(style, **changes)

        self._validate_thickness(updated_style)

        self._styles[style_id] = updated_style
        self._notify_changed()

        return updated_style

    def rename_style(self, style_id: str, new_name: str):
        """Переименовывает пользовательский стиль."""

        style = self.get_style(style_id)

        if style is None:
            raise ValueError(f"Стиль '{style_id}' не найден.")

        if style.is_default:
            raise ValueError("Нельзя переименовывать стандартные стили.")

        if not new_name.strip():
            raise ValueError("Название стиля не может быть пустым.")

        return self.update_style(style_id, name=new_name.strip())

    def remove_style(self, style_id: str):
        """Удаляет пользовательский стиль."""

        style = self.get_style(style_id)

        if style is None:
            raise ValueError(f"Стиль '{style_id}' не найден.")

        if style.is_default:
            raise ValueError("Нельзя удалять стандартные стили.")

        del self._styles[style_id]
        self._notify_changed()

    def _validate_thickness(self, style: LineStyle):
        """Проверяет допустимую толщину линии."""

        if style.line_weight == "main":
            if not (
                self.MAIN_THICKNESS_MIN
                <= style.thickness
                <= self.MAIN_THICKNESS_MAX
            ):
                raise ValueError(
                    f"Толщина основной линии должна быть от "
                    f"{self.MAIN_THICKNESS_MIN} до "
                    f"{self.MAIN_THICKNESS_MAX} мм."
                )

        elif style.line_weight == "thin":
            if not (
                self.THIN_THICKNESS_MIN
                <= style.thickness
                <= self.THIN_THICKNESS_MAX
            ):
                raise ValueError(
                    f"Толщина тонкой линии должна быть от "
                    f"{self.THIN_THICKNESS_MIN} до "
                    f"{self.THIN_THICKNESS_MAX} мм."
                )

    def subscribe(self, callback: Callable):
        """Подписывает компонент на изменения палитры."""

        if callback not in self._listeners:
            self._listeners.append(callback)

    def unsubscribe(self, callback: Callable):
        """Отписывает компонент от изменений палитры."""

        if callback in self._listeners:
            self._listeners.remove(callback)

    def _notify_changed(self):
        """Уведомляет подписанные компоненты об изменениях."""

        for callback in self._listeners:
            callback()
