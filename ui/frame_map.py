"""
Map display frame - Show route on interactive map
"""

import os
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from tkintermapview import TkinterMapView

from core.route_calculator import (
    calculate_multi_segment_route,
    calculate_center_and_zoom,
)

# Constants
MAP_MARKER_SIZE = (50, 50)
MAP_MARKER_INNER_SIZE = (40, 40)


class MapFrame(tk.Frame):
    """Frame for displaying interactive map with route"""

    def __init__(self, parent, on_back):
        super().__init__(parent, bg="#1f2937")

        self.on_back = on_back  # Callback to return to select frame
        self.photo_refs = []
        self.map_widget = None

        self._create_ui()

    def _create_ui(self):
        """Create the map UI"""
        # Header
        header_frame = tk.Frame(self, bg="#2563eb", height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        self.map_title_label = tk.Label(
            header_frame,
            text="🗺️ Your Photo Journey",
            font=("Segoe UI", 16, "bold"),
            bg="#2563eb",
            fg="white",
        )
        self.map_title_label.pack(side="left", padx=20, pady=15)

        # Back button
        back_btn = tk.Button(
            header_frame,
            text="⬅️  Back to Images",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#2563eb",
            activebackground="#f0f0f0",
            activeforeground="#2563eb",
            padx=20,
            pady=8,
            border=0,
            cursor="hand2",
            command=self.on_back,
        )
        back_btn.pack(side="right", padx=20)

        # Control/Info frame
        control_frame = tk.Frame(self, bg="#374151", height=50)
        control_frame.pack(fill="x")
        control_frame.pack_propagate(False)

        self.map_info_label = tk.Label(
            control_frame,
            text="💡 Click on photo markers to see details",
            font=("Segoe UI", 10),
            bg="#374151",
            fg="#d1d5db",
        )
        self.map_info_label.pack(side=tk.LEFT, padx=20, pady=10)

        # Map container
        self.map_container = tk.Frame(self, bg="#1f2937")
        self.map_container.pack(fill="both", expand=True)

    def display_map(self, image_files, gps_data, use_road_routes=True):
        """
        Display map with markers and routes

        Args:
            image_files: List of image file paths
            gps_data: List of tuples (filename, lat, lon)
            use_road_routes: If True, use OSRM routing; if False, use straight lines
        """
        if len(gps_data) < 2:
            messagebox.showwarning(
                "Warning",
                "Not enough valid GPS points (need at least 2) to draw a path.",
            )
            return

        # Extract coordinates
        coords = [(lat, lon) for _, lat, lon in gps_data]

        # Create filename to path mapping
        filename_to_path = {os.path.basename(path): path for path in image_files}

        # Update header
        self.map_title_label.config(
            text=f"🗺️ Your Photo Journey • {len(coords)} Locations"
        )

        # Destroy old map widget if exists
        if self.map_widget:
            self.map_widget.destroy()

        # Create new map widget
        self.map_widget = TkinterMapView(self.map_container, corner_radius=0)
        self.map_widget.pack(fill="both", expand=True)

        # Clear photo refs
        self.photo_refs = []

        # Add photo markers
        self._add_photo_markers(gps_data, filename_to_path)

        # Add routes
        if len(coords) >= 2:
            self._add_routes(coords, use_road_routes)

        # Set map position and zoom
        center_lat, center_lon, zoom = calculate_center_and_zoom(coords)
        self.map_widget.set_position(center_lat, center_lon)
        self.map_widget.set_zoom(zoom)

    def _add_photo_markers(self, gps_data, filename_to_path):
        """Add photo markers to map"""
        for i, (filename, lat, lon) in enumerate(gps_data):
            full_path = filename_to_path.get(filename)

            if full_path and os.path.exists(full_path):
                try:
                    # Create thumbnail
                    img = Image.open(full_path)
                    img.thumbnail(MAP_MARKER_SIZE, Image.Resampling.LANCZOS)

                    # Make square
                    width, height = img.size
                    size = min(width, height)
                    left = (width - size) // 2
                    top = (height - size) // 2
                    img = img.crop((left, top, left + size, top + size))

                    # Add border
                    img = img.resize(MAP_MARKER_INNER_SIZE, Image.Resampling.LANCZOS)
                    bordered = Image.new("RGB", MAP_MARKER_SIZE, "white")
                    bordered.paste(img, (5, 5))

                    photo = ImageTk.PhotoImage(bordered)
                    self.photo_refs.append(photo)

                    # Determine marker text
                    if i == 0:
                        marker_text = f"🚩 START\n{filename}"
                    elif i == len(gps_data) - 1:
                        marker_text = f"🏁 END\n{filename}"
                    else:
                        marker_text = f"📍 #{i+1}\n{filename}"

                    # Add marker
                    self.map_widget.set_marker(
                        lat,
                        lon,
                        text=marker_text,
                        icon=photo,
                        text_color="#1f2937",
                        font=("Segoe UI", 9, "bold"),
                    )

                except Exception as e:
                    print(f"Error creating photo marker for {filename}: {e}")
                    self._add_text_marker(i, lat, lon, filename, len(gps_data))
            else:
                self._add_text_marker(i, lat, lon, filename, len(gps_data))

    def _add_text_marker(self, index, lat, lon, filename, total):
        """Add text-only marker (fallback)"""
        if index == 0:
            self.map_widget.set_marker(lat, lon, text=f"🚩 START: {filename}")
        elif index == total - 1:
            self.map_widget.set_marker(lat, lon, text=f"🏁 END: {filename}")
        else:
            self.map_widget.set_marker(lat, lon, text=f"📍 {filename}")

    def _add_routes(self, coords, use_road_routes):
        """Add routes to map (road or straight line)"""
        if use_road_routes:
            self._add_road_routes(coords)
        else:
            self._add_straight_line(coords)

    def _add_road_routes(self, coords):
        """Add road routes using OSRM"""
        print("\nFetching REAL ROAD routes from OSRM...")

        segments, total_distance, total_duration, failed = (
            calculate_multi_segment_route(coords)
        )

        # Draw each segment
        for segment in segments:
            if segment.get("is_fallback"):
                # Draw dashed line for failed segments
                self.map_widget.set_path(segment["coords"], color="#AAAAAA", width=3)
            else:
                # Draw solid blue line for successful routes
                self.map_widget.set_path(segment["coords"], color="#3b82f6", width=5)

        # Update info label
        if total_distance > 0:
            self.map_info_label.config(
                text=f"🚗 Total Road Distance: {total_distance:.1f} km ({total_duration:.0f} min drive)"
            )

        if failed:
            print(
                f"Warning: {len(failed)} segment(s) failed, showing straight lines as fallback"
            )

    def _add_straight_line(self, coords):
        """Add straight line path"""
        print("\nDrawing STRAIGHT LINE path...")
        self.map_widget.set_path(coords, color="#3b82f6", width=4)
        self.map_info_label.config(text="💡 Showing straight-line connections")
