"""
Image selection frame - Add and manage images (Modern Horizontal Layout)
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk

from ui.components import (
    ModernButton,
    StatusBar,
    ImageCard,
    EmptyState,
    Header,
    COLORS,
    get_card_style,
)
from core.gps_extractor import process_image

# Constants
THUMBNAIL_SIZE = (160, 160)  # Thumbnails for horizontal layout
SUPPORTED_IMAGE_FORMATS = [("Image Files", "*.jpg *.jpeg *.JPG *.JPEG")]


class SelectFrame(tk.Frame):
    """Frame for selecting and managing images - Modern Design"""

    def __init__(self, parent, on_generate_map):
        super().__init__(parent, bg=COLORS["bg_main"])

        self.selected_files = []
        self.thumbnail_refs = []
        self.on_generate_map = on_generate_map

        self._create_ui()

    def _create_ui(self):
        """Create the modern selection UI"""
        # Header
        Header(
            self,
            "🗺️ GPS Photo Route Mapper",
            "Extract GPS data and visualize your journey on an interactive map",
        ).pack(fill="x")

        # Main container with better spacing
        main_container = tk.Frame(self, bg=COLORS["bg_main"])
        main_container.pack(fill="both", expand=True, padx=30, pady=30)

        # Control panel
        self._create_control_panel(main_container)

        # Content tabs
        self._create_content_area(main_container)

    def _create_control_panel(self, parent):
        """Create modern control panel"""
        control_card = tk.Frame(parent, **get_card_style())
        control_card.pack(fill="x", pady=(0, 20))

        # Buttons with better spacing
        button_container = tk.Frame(control_card, bg=COLORS["bg_card"])
        button_container.pack(pady=24, padx=24)

        self.add_btn = ModernButton(
            button_container, "➕ Add Images", self._add_images, button_type="primary"
        )
        self.add_btn.pack(side="left", padx=6)

        self.clear_btn = ModernButton(
            button_container, "🗑️ Clear All", self._clear_all, button_type="secondary"
        )
        self.clear_btn.pack(side="left", padx=6)

        self.generate_straight_btn = ModernButton(
            button_container,
            "📍 Straight Line Map",
            lambda: self._generate_map(use_roads=False),
            button_type="info",
            state=tk.DISABLED,
        )
        self.generate_straight_btn.pack(side="left", padx=6)

        self.generate_road_btn = ModernButton(
            button_container,
            "🚗 Road Route Map",
            lambda: self._generate_map(use_roads=True),
            button_type="success",
            state=tk.DISABLED,
        )
        self.generate_road_btn.pack(side="left", padx=6)

        # Modern status bar
        status_container = tk.Frame(control_card, bg=COLORS["bg_card"])
        status_container.pack(fill="x", padx=24, pady=(0, 24))

        self.status_bar = StatusBar(
            status_container, "No images selected yet. Click 'Add Images' to begin"
        )
        self.status_bar.pack(fill="x")

    def _create_content_area(self, parent):
        """Create modern tabbed content area"""
        content_card = tk.Frame(parent, **get_card_style())
        content_card.pack(fill="both", expand=True)

        self.notebook = ttk.Notebook(content_card, style="Custom.TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=3, pady=3)

        # Gallery tab
        self._create_gallery_tab()

        # Data tab
        self._create_data_tab()

    def _create_gallery_tab(self):
        """Create horizontal image gallery tab with horizontal scroll"""
        self.gallery_frame = tk.Frame(self.notebook, bg=COLORS["bg_card"])
        self.notebook.add(self.gallery_frame, text="  📸 Image Gallery  ")

        canvas_container = tk.Frame(self.gallery_frame, bg=COLORS["bg_card"])
        canvas_container.pack(fill="both", expand=True, padx=15, pady=15)

        # Canvas with horizontal scrollbar
        self.canvas = tk.Canvas(
            canvas_container, bg=COLORS["bg_card"], highlightthickness=0, bd=0
        )
        scrollbar = ttk.Scrollbar(
            canvas_container, orient="horizontal", command=self.canvas.xview
        )

        self.scrollable_frame = tk.Frame(self.canvas, bg=COLORS["bg_card"])
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(xscrollcommand=scrollbar.set)

        # Horizontal container for image cards
        self.horizontal_container = tk.Frame(
            self.scrollable_frame, bg=COLORS["bg_card"]
        )
        self.horizontal_container.pack(fill="both", expand=True, padx=10, pady=10)

        self.canvas.pack(side="top", fill="both", expand=True)
        scrollbar.pack(side="bottom", fill="x")

        # Show empty state initially
        self._show_empty_state()

    def _create_data_tab(self):
        """Create modern GPS data tab with horizontal scroll"""
        self.data_frame = tk.Frame(self.notebook, bg=COLORS["bg_card"])
        self.notebook.add(self.data_frame, text="  📊 GPS Data  ")

        text_container = tk.Frame(self.data_frame, bg=COLORS["bg_card"])
        text_container.pack(fill="both", expand=True, padx=15, pady=15)

        # Text widget with horizontal scrollbar
        self.text_box = tk.Text(
            text_container,
            wrap="none",
            font=("Consolas", 10),
            bg=COLORS["border_light"],
            fg=COLORS["text_primary"],
            state="disabled",
            relief="flat",
            padx=24,
            pady=24,
            bd=0,
        )

        h_scroll = ttk.Scrollbar(
            text_container, orient="horizontal", command=self.text_box.xview
        )
        self.text_box.configure(xscrollcommand=h_scroll.set)

        self.text_box.pack(side="top", fill="both", expand=True)
        h_scroll.pack(side="bottom", fill="x")

    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling (horizontal)"""
        self.canvas.xview_scroll(int(-1 * (event.delta / 120)), "units")

    def _show_empty_state(self):
        """Show modern empty state in gallery"""
        for widget in self.horizontal_container.winfo_children():
            widget.destroy()

        EmptyState(
            self.horizontal_container,
            "📂",
            "No Images Yet",
            "Click 'Add Images' to select photos with GPS data",
        ).pack(expand=True, fill="both", pady=0)

    def _add_images(self):
        """Handle add images action"""
        files = filedialog.askopenfilenames(
            title="Select Image(s) with GPS Data - Multiple selection allowed",
            filetypes=SUPPORTED_IMAGE_FORMATS,
        )

        if not files:
            return

        new_files = [f for f in files if f not in self.selected_files]

        if not new_files:
            messagebox.showinfo(
                "Information", "All selected images are already added.", icon="info"
            )
            return

        added_count = len(new_files)
        already_added = len(files) - added_count

        self.selected_files.extend(new_files)
        self._refresh_thumbnails()

        if already_added > 0:
            messagebox.showinfo(
                "Images Added",
                f"✅ Added {added_count} new image(s)\n"
                f"ℹ️ Skipped {already_added} duplicate(s)",
                icon="info",
            )

    def _clear_all(self):
        """Clear all selected images"""
        if not self.selected_files:
            return

        result = messagebox.askyesno(
            "Confirm Clear",
            f"Remove all {len(self.selected_files)} images?",
            icon="warning",
        )

        if result:
            self.selected_files = []
            self._refresh_thumbnails()

    def _delete_image(self, index):
        """Delete image at index"""
        if 0 <= index < len(self.selected_files):
            del self.selected_files[index]
            self._refresh_thumbnails()

    def _refresh_thumbnails(self):
        """Refresh thumbnail gallery with horizontal layout"""
        for widget in self.horizontal_container.winfo_children():
            widget.destroy()

        self.thumbnail_refs = []

        if not self.selected_files:
            self._show_empty_state()
            self._update_status(0)
            return

        # Create horizontal row of image cards
        for idx, file_path in enumerate(self.selected_files):
            card = self._create_image_card(idx, file_path)
            card.pack(side="left", padx=8, pady=8)

        self._update_status(len(self.selected_files))

    def _create_image_card(self, idx, file_path):
        """Create a modern image card"""
        filename = os.path.basename(file_path)

        try:
            img = Image.open(file_path)
            img.thumbnail(THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.thumbnail_refs.append(photo)
        except Exception:
            # Create error placeholder
            error_img = Image.new("RGB", THUMBNAIL_SIZE, COLORS["danger_light"])
            photo = ImageTk.PhotoImage(error_img)
            self.thumbnail_refs.append(photo)

        card = ImageCard(
            self.horizontal_container, idx, filename, photo, self._delete_image
        )
        return card

    def _update_status(self, count):
        """Update modern status bar"""
        if count == 0:
            self.status_bar.update_status(
                "No images selected yet. Click 'Add Images' to begin", "info"
            )
            self.generate_straight_btn.config(state=tk.DISABLED)
            self.generate_road_btn.config(state=tk.DISABLED)
        else:
            self.status_bar.update_status(
                f"{count} image(s) ready to process ✨", "success"
            )
            self.generate_straight_btn.config(state=tk.NORMAL)
            self.generate_road_btn.config(state=tk.NORMAL)

    def _generate_map(self, use_roads=False):
        """Generate and display map"""
        if not self.selected_files:
            messagebox.showerror("Error", "Please add at least one image.")
            return

        self.status_bar.update_status("Processing images...", "warning")
        self.update()

        # Process images
        self.text_box.config(state="normal")
        self.text_box.delete(1.0, tk.END)

        invalid_files = []
        results = []
        valid_data = []

        for f_path in self.selected_files:
            filename = os.path.basename(f_path)
            lat, lon, error_msg = process_image(f_path)

            if error_msg:
                results.append(f"❌ {filename}\n   {error_msg}\n\n")
                invalid_files.append(filename)
            else:
                results.append(f"✅ {filename}\n   GPS: {lat:.6f}, {lon:.6f}\n\n")
                valid_data.append((filename, lat, lon))

        self.text_box.insert(tk.END, "".join(results))
        self.text_box.config(state="disabled")
        self.notebook.select(1)

        if invalid_files:
            self.status_bar.update_status(
                f"{len(invalid_files)} image(s) with invalid or missing GPS data",
                "error",
            )
            messagebox.showerror(
                "GPS Data Error",
                f"The following images have invalid or missing GPS data:\n\n"
                + "\n".join(f"• {f}" for f in invalid_files)
                + "\n\nPlease remove these images and try again.",
            )
            return

        self.status_bar.update_status("Map generated successfully! 🎉", "success")

        # Call the callback to switch to map frame
        self.on_generate_map(self.selected_files, valid_data, use_roads)
