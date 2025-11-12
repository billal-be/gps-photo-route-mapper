"""
Main application window - Manages frame switching
"""

import tkinter as tk
from tkinter import ttk

from ui.components import COLORS
from ui.frame_select import SelectFrame
from ui.frame_map import MapFrame


def configure_ttk_styles():
    """Configure ttk styles for the application"""
    style = ttk.Style()
    style.theme_use("clam")

    # Modern Notebook styles with better appearance
    style.configure(
        "Custom.TNotebook",
        background=COLORS["bg_card"],
        borderwidth=0,
        tabmargins=[0, 0, 0, 0],
    )

    style.configure(
        "Custom.TNotebook.Tab",
        background=COLORS["border_light"],
        foreground=COLORS["text_secondary"],
        padding=[24, 14],
        font=("Segoe UI", 11, "bold"),
        borderwidth=0,
    )

    style.map(
        "Custom.TNotebook.Tab",
        background=[
            ("selected", COLORS["primary"]),
            ("active", COLORS["border"]),
        ],
        foreground=[
            ("selected", "white"),
            ("active", COLORS["text_primary"]),
        ],
        padding=[("selected", [24, 14])],
    )

    # Remove tab border
    style.layout(
        "Custom.TNotebook.Tab",
        [
            (
                "Notebook.tab",
                {
                    "sticky": "nswe",
                    "children": [
                        (
                            "Notebook.padding",
                            {
                                "side": "top",
                                "sticky": "nswe",
                                "children": [
                                    (
                                        "Notebook.label",
                                        {"side": "top", "sticky": ""},
                                    )
                                ],
                            },
                        )
                    ],
                },
            )
        ],
    )

    # Scrollbar styles (Horizontal)
    style.configure(
        "Horizontal.TScrollbar",
        background=COLORS["border"],
        troughcolor=COLORS["border_light"],
        borderwidth=0,
        arrowcolor=COLORS["text_secondary"],
    )

    style.map(
        "Horizontal.TScrollbar",
        background=[("active", COLORS["text_secondary"])],
    )


class MainWindow:
    """Main application window with frame switching"""

    def __init__(self, root):
        self.root = root
        self.root.title("GPS Photo Route Mapper")
        self.root.geometry("1400x800")
        self.root.configure(bg=COLORS["bg_main"])

        configure_ttk_styles()

        # Create both frames
        self.select_frame = SelectFrame(self.root, self._on_generate_map)
        self.map_frame = MapFrame(self.root, self._on_back_to_select)

        # Show select frame initially
        self._show_select_frame()

    def _show_select_frame(self):
        """Show the image selection frame"""
        self.map_frame.pack_forget()
        self.select_frame.pack(fill="both", expand=True)

    def _show_map_frame(self):
        """Show the map frame"""
        self.select_frame.pack_forget()
        self.map_frame.pack(fill="both", expand=True)

    def _on_generate_map(self, image_files, gps_data, use_roads):
        """Callback when map generation is requested"""
        self.map_frame.display_map(image_files, gps_data, use_roads)
        self._show_map_frame()

    def _on_back_to_select(self):
        """Callback when back button is clicked"""
        self._show_select_frame()
