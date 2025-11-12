# ui/components.py
"""
Reusable UI components - Modern Design
"""
import tkinter as tk

# Modern Color Scheme - Fixed primary color to match map frame
COLORS = {
    "primary": "#2563eb",  # Changed from #6366f1 to match map frame
    "primary_hover": "#1d4ed8",  # Adjusted hover color
    "primary_light": "#dbeafe",  # Adjusted light variant
    "success": "#10b981",
    "success_hover": "#059669",
    "success_light": "#d1fae5",
    "info": "#06b6d4",
    "info_hover": "#0891b2",
    "info_light": "#cffafe",
    "danger": "#ef4444",
    "danger_hover": "#dc2626",
    "danger_light": "#fee2e2",
    "warning": "#f59e0b",
    "warning_light": "#fef3c7",
    "bg_main": "#f9fafb",
    "bg_card": "#ffffff",
    "text_primary": "#111827",
    "text_secondary": "#6b7280",
    "text_muted": "#9ca3af",
    "border": "#e5e7eb",
    "border_light": "#f3f4f6",
}


def get_button_style(button_type="primary"):
    """Get button style configuration"""
    styles = {
        "primary": {
            "bg": COLORS["primary"],
            "hover": COLORS["primary_hover"],
            "fg": "white",
        },
        "success": {
            "bg": COLORS["success"],
            "hover": COLORS["success_hover"],
            "fg": "white",
        },
        "info": {"bg": COLORS["info"], "hover": COLORS["info_hover"], "fg": "white"},
        "danger": {
            "bg": COLORS["danger"],
            "hover": COLORS["danger_hover"],
            "fg": "white",
        },
        "secondary": {
            "bg": COLORS["text_secondary"],
            "hover": COLORS["text_primary"],
            "fg": "white",
        },
    }
    return styles.get(button_type, styles["primary"])


def get_status_style(status_type="info"):
    """Get status label style configuration"""
    styles = {
        "info": {"icon": "ℹ️", "bg": COLORS["info_light"], "fg": COLORS["info"]},
        "success": {
            "icon": "✅",
            "bg": COLORS["success_light"],
            "fg": COLORS["success"],
        },
        "warning": {
            "icon": "⏳",
            "bg": COLORS["warning_light"],
            "fg": COLORS["warning"],
        },
        "error": {"icon": "⚠️", "bg": COLORS["danger_light"], "fg": COLORS["danger"]},
        "ready": {"icon": "🎉", "bg": COLORS["success_light"], "fg": COLORS["success"]},
    }
    return styles.get(status_type, styles["info"])


class ModernButton(tk.Button):
    """Modern styled button with hover effects and shadows"""

    def __init__(
        self, parent, text, command, button_type="primary", state=tk.NORMAL, **kwargs
    ):
        style = get_button_style(button_type)

        super().__init__(
            parent,
            text=text,
            font=("Segoe UI", 10, "bold"),
            bg=style["bg"],
            fg=style["fg"],
            activebackground=style["hover"],
            activeforeground=style["fg"],
            padx=24,
            pady=14,
            border=0,
            cursor="hand2" if state == tk.NORMAL else "arrow",
            command=command,
            state=state,
            relief="flat",
            **kwargs,
        )

        self.normal_bg = style["bg"]
        self.hover_bg = style["hover"]

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _on_enter(self, event):
        if self["state"] == tk.NORMAL:
            self["bg"] = self.hover_bg

    def _on_leave(self, event):
        if self["state"] == tk.NORMAL:
            self["bg"] = self.normal_bg

    def update_style(self, button_type):
        """Update button style dynamically"""
        style = get_button_style(button_type)
        self.normal_bg = style["bg"]
        self.hover_bg = style["hover"]
        self["bg"] = style["bg"]
        self["activebackground"] = style["hover"]


class StatusBar(tk.Frame):
    """Modern status bar with icon and message"""

    def __init__(self, parent, initial_message="Ready"):
        super().__init__(parent, bg=COLORS["bg_card"])

        # Container with rounded appearance
        self.inner_frame = tk.Frame(
            self,
            bg=COLORS["info_light"],
            highlightbackground=COLORS["border"],
            highlightthickness=0,
        )
        self.inner_frame.pack(fill="both", expand=True, padx=0, pady=0)

        self.icon_label = tk.Label(
            self.inner_frame,
            text="ℹ️",
            font=("Segoe UI", 14),
            bg=COLORS["info_light"],
            fg=COLORS["info"],
        )
        self.icon_label.pack(side="left", padx=(16, 10), pady=12)

        self.message_label = tk.Label(
            self.inner_frame,
            text=initial_message,
            font=("Segoe UI", 10),
            bg=COLORS["info_light"],
            fg=COLORS["info"],
            anchor="w",
        )
        self.message_label.pack(side="left", fill="x", expand=True, pady=12)

    def update_status(self, message, status_type="info"):
        """Update status with icon and color"""
        style = get_status_style(status_type)

        self.inner_frame.config(bg=style["bg"])
        self.icon_label.config(text=style["icon"], bg=style["bg"], fg=style["fg"])
        self.message_label.config(text=message, bg=style["bg"], fg=style["fg"])


class ImageCard(tk.Frame):
    """Modern card for displaying image thumbnail - Vertical Layout"""

    def __init__(self, parent, idx, filename, thumbnail_photo, on_delete):
        super().__init__(
            parent,
            bg=COLORS["bg_card"],
            relief="flat",
            bd=0,
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )

        # Main container with padding
        content = tk.Frame(self, bg=COLORS["bg_card"])
        content.pack(fill="both", expand=True, padx=16, pady=16)

        # Top section: Badge and delete button
        top_row = tk.Frame(content, bg=COLORS["bg_card"])
        top_row.pack(fill="x", pady=(0, 12))

        # Badge
        badge = tk.Label(
            top_row,
            text=f"#{idx + 1}",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["primary_light"],
            fg=COLORS["primary"],
            padx=12,
            pady=6,
        )
        badge.pack(side="left")

        # Delete button (right aligned)
        delete_btn = tk.Button(
            top_row,
            text="🗑️ Remove",
            font=("Segoe UI", 9, "bold"),
            bg=COLORS["danger_light"],
            fg=COLORS["danger"],
            activebackground=COLORS["danger"],
            activeforeground="white",
            padx=12,
            pady=6,
            border=0,
            cursor="hand2",
            command=lambda: on_delete(idx),
            relief="flat",
        )
        delete_btn.pack(side="right")

        # Thumbnail centered
        thumb_container = tk.Frame(content, bg=COLORS["border_light"])
        thumb_container.pack(pady=(0, 12))

        thumb_label = tk.Label(
            thumb_container, image=thumbnail_photo, bg=COLORS["border_light"]
        )
        thumb_label.pack(padx=3, pady=3)

        # Filename
        filename_label = tk.Label(
            content,
            text=filename,
            font=("Segoe UI", 11),
            bg=COLORS["bg_card"],
            fg=COLORS["text_primary"],
            wraplength=200,
            justify="center",
        )
        filename_label.pack()


class EmptyState(tk.Frame):
    """Modern empty state placeholder"""

    def __init__(
        self, parent, icon="📂", title="No Data", subtitle="Add items to get started"
    ):
        super().__init__(parent, bg=COLORS["bg_card"])

        # Icon with background circle
        icon_bg = tk.Frame(self, bg=COLORS["border_light"], width=120, height=120)
        icon_bg.pack(pady=(60, 0))
        icon_bg.pack_propagate(False)

        tk.Label(
            icon_bg, text=icon, font=("Segoe UI", 48), bg=COLORS["border_light"]
        ).place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            self,
            text=title,
            font=("Segoe UI", 20, "bold"),
            bg=COLORS["bg_card"],
            fg=COLORS["text_primary"],
        ).pack(pady=(24, 8))

        tk.Label(
            self,
            text=subtitle,
            font=("Segoe UI", 11),
            bg=COLORS["bg_card"],
            fg=COLORS["text_secondary"],
            justify="center",
        ).pack()


class Header(tk.Frame):
    """Modern application header with gradient effect"""

    def __init__(self, parent, title, subtitle):
        super().__init__(parent, bg=COLORS["primary"], height=120)
        self.pack_propagate(False)

        title_container = tk.Frame(self, bg=COLORS["primary"])
        title_container.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            title_container,
            text=title,
            font=("Segoe UI", 32, "bold"),
            bg=COLORS["primary"],
            fg="white",
        ).pack()

        tk.Label(
            title_container,
            text=subtitle,
            font=("Segoe UI", 12),
            bg=COLORS["primary"],
            fg="#dbeafe",  # Updated to match new primary color scheme
        ).pack(pady=(8, 0))


def get_card_style():
    """Get modern card frame style with subtle shadow effect"""
    return {
        "bg": COLORS["bg_card"],
        "relief": "flat",
        "bd": 0,
        "highlightbackground": COLORS["border"],
        "highlightthickness": 1,
    }
