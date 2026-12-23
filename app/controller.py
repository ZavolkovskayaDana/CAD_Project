class Controller:
    """Управляет режимом работы и выбранным инструментом САПР."""
    # Способы создания по умолчанию для каждого инструмента.
    DEFAULT_CREATION_METHODS = {
        "segment": "two_points",
        "circle": "center_radius",
        "arc": "three_points",
        "rectangle": "two_points",
        "ellipse": "center_axes",
        "polygon": "center_radius",
        "spline": "control_points",
    }
    def __init__(self):
        self.is_editing = False
        self.current_tool = None
        # Текущий инструмент навигации.
        self.current_view_tool = None
        # Текущий способ создания примитива.
        self.current_creation_method = None

    def set_edit_mode(self, enabled):
        """Включает или выключает режим редактирования."""

        self.is_editing = enabled

        if not enabled:
            self.current_tool = None

    def set_tool(self, tool_name, creation_method=None):
        """Выбирает инструмент и способ создания."""

        if not self.is_editing:
            return False

        available_tools = (
            "segment",
            "circle",
            "arc",
            "rectangle",
            "ellipse",
            "polygon",
            "spline",
            "delete",
        )

        if tool_name not in available_tools:
            return False

        self.current_view_tool = None
        self.current_tool = tool_name

        if tool_name == "delete":
            self.current_creation_method = None
        elif creation_method is not None:
            self.current_creation_method = creation_method
        else:
            self.current_creation_method = (
                self.DEFAULT_CREATION_METHODS.get(tool_name)
            )

        return True

    def set_creation_method(self, tool_name, method_name):
        """Изменяет способ создания выбранного примитива."""

        available_methods = {
            "circle": (
                "center_radius",
                "center_diameter",
                "two_points",
                "three_points",
            ),
            "arc": (
                "three_points",
                "center_angles",
            ),
            "rectangle": (
                "two_points",
                "point_size",
                "center_size",
                "chamfer_rounding",
            ),
        }

        if tool_name != self.current_tool:
            return False

        if method_name not in available_methods.get(tool_name, ()):
            return False

        self.current_creation_method = method_name
        return True

    def set_view_tool(self, tool_name):
        """Включает или выключает инструмент навигации."""

        available_tools = ("hand", "rotate")

        if tool_name is not None and tool_name not in available_tools:
            return False

        # Сохраняем инструмент навигации.
        self.current_view_tool = tool_name

        return True
        