# import os
# import tkinter as tk
# from tkinter import filedialog, messagebox, ttk
# from PIL import Image, ImageTk
# from PIL.ExifTags import TAGS, GPSTAGS
# import mapping_utils


# # ---------------- GPS Utilities ---------------- #

# def get_exif_data(image):
#     exif_data = {}
#     try:
#         info = image._getexif()
#         if info:
#             for tag, value in info.items():
#                 decoded = TAGS.get(tag, tag)
#                 if decoded == "GPSInfo":
#                     gps_data = {}
#                     for t in value:
#                         sub_decoded = GPSTAGS.get(t, t)
#                         gps_data[sub_decoded] = value[t]
#                     exif_data[decoded] = gps_data
#                 else:
#                     exif_data[decoded] = value
#     except Exception:
#         pass
#     return exif_data

# def safe_div(num, den):
#     return 0.0 if den == 0 else num / den

# def rational_to_float(value):
#     try:
#         if isinstance(value, tuple):
#             return safe_div(float(value[0]), float(value[1]))
#         return float(value)
#     except Exception:
#         return float(value)

# def get_decimal_from_dms(dms, ref):
#     try:
#         degrees = rational_to_float(dms[0])
#         minutes = rational_to_float(dms[1])
#         seconds = rational_to_float(dms[2])
#         decimal = degrees + minutes / 60.0 + seconds / 3600.0
#         if ref in ['S', 'W']:
#             decimal = -decimal
#         return decimal
#     except Exception:
#         return None

# def get_lat_lon(exif_data):
#     if "GPSInfo" not in exif_data:
#         return None, None
#     gps_info = exif_data["GPSInfo"]
#     lat = gps_info.get("GPSLatitude")
#     lat_ref = gps_info.get("GPSLatitudeRef")
#     lon = gps_info.get("GPSLongitude")
#     lon_ref = gps_info.get("GPSLongitudeRef")
#     if lat and lat_ref and lon and lon_ref:
#         return get_decimal_from_dms(lat, lat_ref), get_decimal_from_dms(lon, lon_ref)
#     return None, None

# def process_image(file_path):
#     """Returns (lat, lon, error_msg)"""
#     try:
#         with Image.open(file_path) as img:
#             img.verify()
#         image = Image.open(file_path)
#         exif_data = get_exif_data(image)
#         lat, lon = get_lat_lon(exif_data)
#         if lat is None or lon is None:
#             return None, None, f"No GPS data in: {os.path.basename(file_path)}"
#         try:
#             lat_float = float(lat)
#             lon_float = float(lon)
#             if not (-90 <= lat_float <= 90) or not (-180 <= lon_float <= 180):
#                 return None, None, f"Invalid GPS coordinates in: {os.path.basename(file_path)}"
#         except Exception:
#             return None, None, f"Invalid GPS data format in: {os.path.basename(file_path)}"
#         return lat_float, lon_float, None
#     except Exception:
#         return None, None, f"Invalid image file: {os.path.basename(file_path)}"


# # ---------------- Main App ---------------- #

# class GpsMapApp:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("GPS Photo Route Mapper")
#         self.root.geometry("1000x700")
#         self.root.configure(bg="#f8fafc")

#         self.selected_files = []
#         self.thumbnail_refs = []

#         # Modern color palette
#         self.colors = {
#             'primary': '#3b82f6',
#             'primary_hover': '#2563eb',
#             'success': '#10b981',
#             'success_hover': '#059669',
#             'info': '#06b6d4',
#             'info_hover': '#0891b2',
#             'danger': '#ef4444',
#             'danger_hover': '#dc2626',
#             'warning': '#f59e0b',
#             'bg_main': '#f8fafc',
#             'bg_card': '#ffffff',
#             'text_primary': '#0f172a',
#             'text_secondary': '#64748b',
#             'text_muted': '#94a3b8',
#             'border': '#e2e8f0',
#         }

#         self.configure_styles()
#         self.create_gui()

#     def configure_styles(self):
#         style = ttk.Style()
#         style.theme_use('clam')
        
#         style.configure('Custom.TNotebook', 
#                        background=self.colors['bg_main'],
#                        borderwidth=0)
#         style.configure('Custom.TNotebook.Tab',
#                        background=self.colors['bg_card'],
#                        foreground=self.colors['text_secondary'],
#                        padding=[20, 10],
#                        font=('Segoe UI', 10))
#         style.map('Custom.TNotebook.Tab',
#                  background=[('selected', self.colors['primary'])],
#                  foreground=[('selected', 'white')])

#     def create_gui(self):
#         # Header
#         header_frame = tk.Frame(self.root, bg=self.colors['primary'], height=100)
#         header_frame.pack(fill="x", pady=(0, 0))
#         header_frame.pack_propagate(False)
        
#         title_container = tk.Frame(header_frame, bg=self.colors['primary'])
#         title_container.place(relx=0.5, rely=0.5, anchor="center")
        
#         tk.Label(title_container, 
#                 text="📍 GPS Photo Route Mapper",
#                 font=("Segoe UI", 28, "bold"),
#                 bg=self.colors['primary'],
#                 fg="white").pack()
        
#         tk.Label(title_container,
#                 text="Extract GPS data and visualize your journey on an interactive map",
#                 font=("Segoe UI", 11),
#                 bg=self.colors['primary'],
#                 fg="#bfdbfe").pack(pady=(5, 0))

#         # Main container
#         main_container = tk.Frame(self.root, bg=self.colors['bg_main'])
#         main_container.pack(fill="both", expand=True, padx=25, pady=25)

#         # Control panel
#         control_card = tk.Frame(main_container, bg=self.colors['bg_card'], 
#                                relief="flat", bd=1,
#                                highlightbackground=self.colors['border'],
#                                highlightthickness=1)
#         control_card.pack(fill="x", pady=(0, 20))

#         # Buttons
#         button_container = tk.Frame(control_card, bg=self.colors['bg_card'])
#         button_container.pack(pady=20, padx=20)

#         self.add_btn = self.create_modern_button(
#             button_container, "➕  Add Images", 
#             self.colors['primary'], self.colors['primary_hover'],
#             self.add_image
#         )
#         self.add_btn.pack(side="left", padx=8)

#         self.clear_btn = self.create_modern_button(
#             button_container, "🗑️  Clear All",
#             self.colors['text_secondary'], self.colors['text_primary'],
#             self.clear_all
#         )
#         self.clear_btn.pack(side="left", padx=8)

#         self.generate_straight_btn = self.create_modern_button(
#             button_container, "📏  Straight Line Map",
#             self.colors['info'], self.colors['info_hover'],
#             lambda: self.generate_map(use_roads=False),
#             state=tk.DISABLED
#         )
#         self.generate_straight_btn.pack(side="left", padx=8)

#         self.generate_road_btn = self.create_modern_button(
#             button_container, "🚗  Road Route Map",
#             self.colors['success'], self.colors['success_hover'],
#             lambda: self.generate_map(use_roads=True),
#             state=tk.DISABLED
#         )
#         self.generate_road_btn.pack(side="left", padx=8)

#         # Status bar
#         status_container = tk.Frame(control_card, bg=self.colors['bg_card'])
#         status_container.pack(fill="x", padx=20, pady=(0, 15))
        
#         self.status_icon = tk.Label(status_container, text="ℹ️",
#                                     font=("Segoe UI", 14),
#                                     bg=self.colors['bg_card'])
#         self.status_icon.pack(side="left", padx=(0, 10))
        
#         self.status_label = tk.Label(status_container,
#                                      text="No images selected yet. Click 'Add Images' to begin",
#                                      font=("Segoe UI", 11),
#                                      bg=self.colors['bg_card'],
#                                      fg=self.colors['text_secondary'],
#                                      anchor="w")
#         self.status_label.pack(side="left", fill="x", expand=True)

#         # Content card with tabs
#         content_card = tk.Frame(main_container, bg=self.colors['bg_card'],
#                                relief="flat", bd=1,
#                                highlightbackground=self.colors['border'],
#                                highlightthickness=1)
#         content_card.pack(fill="both", expand=True)

#         self.notebook = ttk.Notebook(content_card, style='Custom.TNotebook')
#         self.notebook.pack(fill="both", expand=True, padx=2, pady=2)

#         # Tab 1: Image Gallery
#         self.gallery_frame = tk.Frame(self.notebook, bg=self.colors['bg_card'])
#         self.notebook.add(self.gallery_frame, text="  📸  Image Gallery  ")

#         canvas_container = tk.Frame(self.gallery_frame, bg=self.colors['bg_card'])
#         canvas_container.pack(fill="both", expand=True, padx=10, pady=10)

#         self.canvas = tk.Canvas(canvas_container, bg=self.colors['bg_card'],
#                                highlightthickness=0, bd=0)
#         scrollbar = ttk.Scrollbar(canvas_container, orient="vertical",
#                                  command=self.canvas.yview)
        
#         self.scrollable_frame = tk.Frame(self.canvas, bg=self.colors['bg_card'])
#         self.scrollable_frame.bind("<Configure>",
#             lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

#         self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
#         self.canvas.configure(yscrollcommand=scrollbar.set)

#         self.canvas.pack(side="left", fill="both", expand=True)
#         scrollbar.pack(side="right", fill="y")

#         # Mouse wheel scrolling
#         self.canvas.bind("<MouseWheel>", self._on_mousewheel)
#         self.scrollable_frame.bind("<MouseWheel>", self._on_mousewheel)

#         # Tab 2: GPS Data
#         self.data_frame = tk.Frame(self.notebook, bg=self.colors['bg_card'])
#         self.notebook.add(self.data_frame, text="  📊  GPS Data  ")

#         text_container = tk.Frame(self.data_frame, bg=self.colors['bg_card'])
#         text_container.pack(fill="both", expand=True, padx=10, pady=10)

#         self.text_box = tk.Text(text_container,
#                                wrap="none",
#                                font=("Consolas", 10),
#                                bg="#fafafa",
#                                fg=self.colors['text_primary'],
#                                state="disabled",
#                                relief="flat",
#                                padx=20,
#                                pady=20,
#                                bd=0)
        
#         text_scroll = ttk.Scrollbar(text_container, orient="vertical",
#                                    command=self.text_box.yview)
#         self.text_box.configure(yscrollcommand=text_scroll.set)
        
#         self.text_box.pack(side="left", fill="both", expand=True)
#         text_scroll.pack(side="right", fill="y")

#         self.show_empty_state()

#     def create_modern_button(self, parent, text, bg, hover_bg, command, state=tk.NORMAL):
#         btn = tk.Button(parent,
#                        text=text,
#                        font=("Segoe UI", 11, "bold"),
#                        bg=bg,
#                        fg="white",
#                        activebackground=hover_bg,
#                        activeforeground="white",
#                        padx=20,
#                        pady=12,
#                        border=0,
#                        cursor="hand2" if state == tk.NORMAL else "arrow",
#                        command=command,
#                        state=state,
#                        relief="flat")
        
#         def on_enter(e):
#             if btn['state'] == tk.NORMAL:
#                 btn['bg'] = hover_bg
        
#         def on_leave(e):
#             if btn['state'] == tk.NORMAL:
#                 btn['bg'] = bg
        
#         btn.bind("<Enter>", on_enter)
#         btn.bind("<Leave>", on_leave)
        
#         return btn

#     def show_empty_state(self):
#         for widget in self.scrollable_frame.winfo_children():
#             widget.destroy()
        
#         empty_container = tk.Frame(self.scrollable_frame, bg=self.colors['bg_card'])
#         empty_container.pack(expand=True, fill="both", pady=80)
        
#         tk.Label(empty_container,
#                 text="📂",
#                 font=("Segoe UI", 60),
#                 bg=self.colors['bg_card']).pack()
        
#         tk.Label(empty_container,
#                 text="No Images Yet",
#                 font=("Segoe UI", 18, "bold"),
#                 bg=self.colors['bg_card'],
#                 fg=self.colors['text_primary']).pack(pady=(20, 5))
        
#         tk.Label(empty_container,
#                 text="Click 'Add Images' to select photos with GPS data\n(You can select multiple images at once)",
#                 font=("Segoe UI", 11),
#                 bg=self.colors['bg_card'],
#                 fg=self.colors['text_muted'],
#                 justify="center").pack()

#     def _on_mousewheel(self, event):
#         self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

#     def add_image(self):
#         files = filedialog.askopenfilenames(
#             title="Select Image(s) with GPS Data - Multiple selection allowed",
#             filetypes=[("Image Files", "*.jpg *.jpeg *.JPG *.JPEG")]
#         )
#         if not files:
#             return

#         new_files = [f for f in files if f not in self.selected_files]
        
#         if not new_files:
#             messagebox.showinfo("Information", 
#                               "All selected images are already added.",
#                               icon='info')
#             return
        
#         added_count = len(new_files)
#         already_added = len(files) - added_count
        
#         self.selected_files.extend(new_files)
#         self.refresh_thumbnails()
        
#         if already_added > 0:
#             messagebox.showinfo("Images Added", 
#                               f"✅ Added {added_count} new image(s)\n"
#                               f"ℹ️ Skipped {already_added} duplicate(s)",
#                               icon='info')

#     def clear_all(self):
#         if not self.selected_files:
#             return
        
#         result = messagebox.askyesno("Confirm Clear",
#                                      f"Remove all {len(self.selected_files)} images?",
#                                      icon='warning')
#         if result:
#             self.selected_files = []
#             self.refresh_thumbnails()

#     def delete_image(self, index):
#         if 0 <= index < len(self.selected_files):
#             del self.selected_files[index]
#             self.refresh_thumbnails()

#     def refresh_thumbnails(self):
#         for widget in self.scrollable_frame.winfo_children():
#             widget.destroy()
#         self.thumbnail_refs = []

#         if not self.selected_files:
#             self.show_empty_state()
#             self.update_status(0)
#             return

#         for idx, file_path in enumerate(self.selected_files):
#             self.create_image_card(idx, file_path)

#         self.update_status(len(self.selected_files))

#     def create_image_card(self, idx, file_path):
#         card = tk.Frame(self.scrollable_frame,
#                        bg=self.colors['bg_card'],
#                        relief="flat",
#                        bd=1,
#                        highlightbackground=self.colors['border'],
#                        highlightthickness=1)
#         card.pack(fill="x", padx=15, pady=8)

#         try:
#             img = Image.open(file_path)
#             img.thumbnail((100, 100), Image.Resampling.LANCZOS)
#             photo = ImageTk.PhotoImage(img)
#             self.thumbnail_refs.append(photo)
            
#             thumb_label = tk.Label(card, image=photo, bg=self.colors['bg_card'])
#             thumb_label.pack(side="left", padx=15, pady=15)
#         except Exception:
#             error_frame = tk.Frame(card, bg="#fee", width=100, height=100)
#             error_frame.pack(side="left", padx=15, pady=15)
#             error_frame.pack_propagate(False)
#             tk.Label(error_frame, text="⚠️", font=("Segoe UI", 24),
#                     bg="#fee", fg=self.colors['danger']).place(relx=0.5, rely=0.5, anchor="center")

#         info_frame = tk.Frame(card, bg=self.colors['bg_card'])
#         info_frame.pack(side="left", fill="both", expand=True, padx=10)

#         filename = os.path.basename(file_path)
#         tk.Label(info_frame,
#                 text=filename,
#                 font=("Segoe UI", 11, "bold"),
#                 bg=self.colors['bg_card'],
#                 fg=self.colors['text_primary'],
#                 anchor="w").pack(fill="x", pady=(15, 2))

#         badge = tk.Label(info_frame,
#                         text=f"Image #{idx + 1}",
#                         font=("Segoe UI", 9),
#                         bg="#dbeafe",
#                         fg="#1e40af",
#                         padx=8,
#                         pady=2)
#         badge.pack(anchor="w", pady=(5, 10))

#         delete_btn = tk.Button(info_frame,
#                               text="🗑️  Remove",
#                               font=("Segoe UI", 9),
#                               bg=self.colors['danger'],
#                               fg="white",
#                               activebackground=self.colors['danger_hover'],
#                               activeforeground="white",
#                               padx=15,
#                               pady=6,
#                               border=0,
#                               cursor="hand2",
#                               command=lambda i=idx: self.delete_image(i))
#         delete_btn.pack(anchor="w", pady=(0, 15))

#     def update_status(self, count):
#         if count == 0:
#             self.status_icon.config(text="ℹ️")
#             self.status_label.config(
#                 text="No images selected yet. Click 'Add Images' to begin",
#                 fg=self.colors['text_secondary'])
#             self.generate_straight_btn.config(state=tk.DISABLED, 
#                                              bg=self.colors['text_muted'])
#             self.generate_road_btn.config(state=tk.DISABLED,
#                                          bg=self.colors['text_muted'])
#         else:
#             self.status_icon.config(text="✅")
#             self.status_label.config(
#                 text=f"{count} image(s) ready to process",
#                 fg=self.colors['success'])
#             self.generate_straight_btn.config(state=tk.NORMAL,
#                                              bg=self.colors['info'])
#             self.generate_road_btn.config(state=tk.NORMAL,
#                                          bg=self.colors['success'])

#     def generate_map(self, use_roads=False):
#         if not self.selected_files:
#             messagebox.showerror("Error", "Please add at least one image.")
#             return

#         self.status_icon.config(text="⏳")
#         self.status_label.config(text="Processing images...",
#                                 fg=self.colors['warning'])
#         self.root.update()

#         self.text_box.config(state="normal")
#         self.text_box.delete(1.0, tk.END)

#         invalid_files = []
#         results = []
        
#         for f_path in self.selected_files:
#             filename = os.path.basename(f_path)
#             lat, lon, error_msg = process_image(f_path)
            
#             if error_msg:
#                 results.append(f"❌ {filename}\n   {error_msg}\n\n")
#                 invalid_files.append(filename)
#             else:
#                 results.append(f"✅ {filename}\n   GPS: {lat:.6f}, {lon:.6f}\n\n")

#         self.text_box.insert(tk.END, "".join(results))
#         self.text_box.config(state="disabled")
#         self.notebook.select(1)

#         if invalid_files:
#             self.status_icon.config(text="⚠️")
#             self.status_label.config(
#                 text=f"{len(invalid_files)} image(s) with invalid or missing GPS data",
#                 fg=self.colors['danger'])
#             messagebox.showerror(
#                 "GPS Data Error",
#                 f"The following images have invalid or missing GPS data:\n\n" +
#                 "\n".join(f"• {f}" for f in invalid_files) +
#                 "\n\nPlease remove these images and try again.")
#             return

#         self.status_icon.config(text="🎉")
#         self.status_label.config(text="Generating map...",
#                                 fg=self.colors['success'])
        
#         try:
#             with open("metadata.csv", "w", newline='') as f:
#                 f.write("filename,latitude,longitude\n")
#                 for f_path in self.selected_files:
#                     lat, lon, _ = process_image(f_path)
#                     f.write(f"{os.path.basename(f_path)},{lat},{lon}\n")
            
#             mapping_utils.show_map(self.root, self.selected_files, use_road_routes=use_roads)
            
#             self.status_icon.config(text="✅")
#             self.status_label.config(text="Map generated successfully!",
#                                     fg=self.colors['success'])
            
#         except Exception as e:
#             self.status_icon.config(text="❌")
#             self.status_label.config(text="Error generating map",
#                                     fg=self.colors['danger'])
#             messagebox.showerror("Error", f"Could not generate map: {e}")


# if __name__ == "__main__":
#     root = tk.Tk()
#     app = GpsMapApp(root)
#     root.mainloop()


import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
from PIL.ExifTags import TAGS, GPSTAGS
import mapping_utils


# ---------------- GPS Utilities ---------------- #

def get_exif_data(image):
    exif_data = {}
    try:
        info = image._getexif()
        if info:
            for tag, value in info.items():
                decoded = TAGS.get(tag, tag)
                if decoded == "GPSInfo":
                    gps_data = {}
                    for t in value:
                        sub_decoded = GPSTAGS.get(t, t)
                        gps_data[sub_decoded] = value[t]
                    exif_data[decoded] = gps_data
                else:
                    exif_data[decoded] = value
    except Exception:
        pass
    return exif_data

def safe_div(num, den):
    return 0.0 if den == 0 else num / den

def rational_to_float(value):
    try:
        if isinstance(value, tuple):
            return safe_div(float(value[0]), float(value[1]))
        return float(value)
    except Exception:
        return float(value)

def get_decimal_from_dms(dms, ref):
    try:
        degrees = rational_to_float(dms[0])
        minutes = rational_to_float(dms[1])
        seconds = rational_to_float(dms[2])
        decimal = degrees + minutes / 60.0 + seconds / 3600.0
        if ref in ['S', 'W']:
            decimal = -decimal
        return decimal
    except Exception:
        return None

def get_lat_lon(exif_data):
    if "GPSInfo" not in exif_data:
        return None, None
    gps_info = exif_data["GPSInfo"]
    lat = gps_info.get("GPSLatitude")
    lat_ref = gps_info.get("GPSLatitudeRef")
    lon = gps_info.get("GPSLongitude")
    lon_ref = gps_info.get("GPSLongitudeRef")
    if lat and lat_ref and lon and lon_ref:
        return get_decimal_from_dms(lat, lat_ref), get_decimal_from_dms(lon, lon_ref)
    return None, None

def process_image(file_path):
    """Returns (lat, lon, error_msg)"""
    try:
        with Image.open(file_path) as img:
            img.verify()
        image = Image.open(file_path)
        exif_data = get_exif_data(image)
        lat, lon = get_lat_lon(exif_data)
        if lat is None or lon is None:
            return None, None, f"No GPS data in: {os.path.basename(file_path)}"
        try:
            lat_float = float(lat)
            lon_float = float(lon)
            if not (-90 <= lat_float <= 90) or not (-180 <= lon_float <= 180):
                return None, None, f"Invalid GPS coordinates in: {os.path.basename(file_path)}"
        except Exception:
            return None, None, f"Invalid GPS data format in: {os.path.basename(file_path)}"
        return lat_float, lon_float, None
    except Exception:
        return None, None, f"Invalid image file: {os.path.basename(file_path)}"


# ---------------- Main App ---------------- #

class GpsMapApp:
    def __init__(self, root):
        self.root = root
        self.root.title("GPS Photo Route Mapper")
        self.root.geometry("1200x800")
        
        # Modern dark theme colors
        self.colors = {
            'bg_dark': '#0f172a',
            'bg_card': '#1e293b',
            'bg_hover': '#334155',
            'primary': '#6366f1',
            'primary_hover': '#4f46e5',
            'success': '#10b981',
            'success_hover': '#059669',
            'danger': '#ef4444',
            'danger_hover': '#dc2626',
            'warning': '#f59e0b',
            'info': '#06b6d4',
            'text_primary': '#f1f5f9',
            'text_secondary': '#94a3b8',
            'text_muted': '#64748b',
            'border': '#334155',
            'accent': '#8b5cf6',
        }
        
        self.root.configure(bg=self.colors['bg_dark'])

        self.selected_files = []
        self.thumbnail_refs = []

        self.configure_styles()
        self.create_gui()

    def configure_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Notebook styles
        style.configure('Modern.TNotebook', 
                       background=self.colors['bg_dark'],
                       borderwidth=0,
                       tabmargins=[10, 5, 10, 0])
        
        style.configure('Modern.TNotebook.Tab',
                       background=self.colors['bg_card'],
                       foreground=self.colors['text_secondary'],
                       padding=[24, 12],
                       borderwidth=0,
                       font=('Segoe UI', 10, 'bold'))
        
        style.map('Modern.TNotebook.Tab',
                 background=[('selected', self.colors['bg_dark'])],
                 foreground=[('selected', self.colors['primary'])],
                 expand=[('selected', [1, 1, 1, 0])])

    def create_gui(self):
        # Header with gradient effect (simulated)
        header_frame = tk.Frame(self.root, bg=self.colors['bg_dark'], height=140)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        # Gradient overlay
        gradient = tk.Canvas(header_frame, bg=self.colors['bg_dark'], 
                           height=140, highlightthickness=0)
        gradient.pack(fill="both", expand=True)
        gradient.create_rectangle(0, 0, 2000, 140, 
                                 fill=self.colors['primary'], outline="")
        
        # Title container
        title_container = tk.Frame(gradient, bg=self.colors['primary'])
        title_container.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(title_container, 
                text="🗺️",
                font=("Segoe UI", 48),
                bg=self.colors['primary'],
                fg="white").pack()
        
        tk.Label(title_container,
                text="GPS Photo Route Mapper",
                font=("Segoe UI", 24, "bold"),
                bg=self.colors['primary'],
                fg="white").pack(pady=(10, 5))
        
        tk.Label(title_container,
                text="Transform your photos into an interactive journey map",
                font=("Segoe UI", 11),
                bg=self.colors['primary'],
                fg="#c7d2fe").pack()

        # Main container
        main_container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_container.pack(fill="both", expand=True, padx=30, pady=30)

        # Action buttons with modern cards
        action_card = tk.Frame(main_container, bg=self.colors['bg_card'], 
                              relief="flat", bd=0)
        action_card.pack(fill="x", pady=(0, 20))

        button_container = tk.Frame(action_card, bg=self.colors['bg_card'])
        button_container.pack(pady=25, padx=25)

        self.add_btn = self.create_glass_button(
            button_container, "➕ Add Images", 
            self.colors['primary'], self.add_image
        )
        self.add_btn.pack(side="left", padx=6)

        self.clear_btn = self.create_glass_button(
            button_container, "🗑️ Clear All",
            self.colors['text_muted'], self.clear_all
        )
        self.clear_btn.pack(side="left", padx=6)

        self.generate_straight_btn = self.create_glass_button(
            button_container, "📏 Straight Lines",
            self.colors['info'], lambda: self.generate_map(use_roads=False),
            state=tk.DISABLED
        )
        self.generate_straight_btn.pack(side="left", padx=6)

        self.generate_road_btn = self.create_glass_button(
            button_container, "🚗 Road Routes",
            self.colors['success'], lambda: self.generate_map(use_roads=True),
            state=tk.DISABLED
        )
        self.generate_road_btn.pack(side="left", padx=6)

        # Status card
        status_card = tk.Frame(action_card, bg=self.colors['bg_hover'])
        status_card.pack(fill="x", padx=25, pady=(0, 20))
        
        status_inner = tk.Frame(status_card, bg=self.colors['bg_hover'])
        status_inner.pack(padx=20, pady=15)
        
        self.status_icon = tk.Label(status_inner, text="ℹ️",
                                    font=("Segoe UI", 16),
                                    bg=self.colors['bg_hover'])
        self.status_icon.pack(side="left", padx=(0, 12))
        
        self.status_label = tk.Label(status_inner,
                                     text="No images selected yet",
                                     font=("Segoe UI", 11),
                                     bg=self.colors['bg_hover'],
                                     fg=self.colors['text_secondary'],
                                     anchor="w")
        self.status_label.pack(side="left")

        # Content area with tabs
        content_card = tk.Frame(main_container, bg=self.colors['bg_card'],
                               relief="flat", bd=0)
        content_card.pack(fill="both", expand=True)

        self.notebook = ttk.Notebook(content_card, style='Modern.TNotebook')
        self.notebook.pack(fill="both", expand=True, padx=3, pady=3)

        # Tab 1: Gallery
        self.gallery_frame = tk.Frame(self.notebook, bg=self.colors['bg_card'])
        self.notebook.add(self.gallery_frame, text="  📸  Gallery  ")

        canvas_container = tk.Frame(self.gallery_frame, bg=self.colors['bg_card'])
        canvas_container.pack(fill="both", expand=True, padx=15, pady=15)

        self.canvas = tk.Canvas(canvas_container, bg=self.colors['bg_card'],
                               highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(canvas_container, orient="vertical",
                                 command=self.canvas.yview)
        
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.colors['bg_card'])
        self.scrollable_frame.bind("<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)

        # Tab 2: Data
        self.data_frame = tk.Frame(self.notebook, bg=self.colors['bg_card'])
        self.notebook.add(self.data_frame, text="  📊  Data  ")

        text_container = tk.Frame(self.data_frame, bg=self.colors['bg_card'])
        text_container.pack(fill="both", expand=True, padx=15, pady=15)

        self.text_box = tk.Text(text_container,
                               wrap="none",
                               font=("Consolas", 10),
                               bg=self.colors['bg_hover'],
                               fg=self.colors['text_primary'],
                               state="disabled",
                               relief="flat",
                               padx=20,
                               pady=20,
                               bd=0,
                               insertbackground=self.colors['primary'])
        
        text_scroll = ttk.Scrollbar(text_container, orient="vertical",
                                   command=self.text_box.yview)
        self.text_box.configure(yscrollcommand=text_scroll.set)
        
        self.text_box.pack(side="left", fill="both", expand=True)
        text_scroll.pack(side="right", fill="y")

        self.show_empty_state()

    def create_glass_button(self, parent, text, color, command, state=tk.NORMAL):
        # Glass morphism effect
        btn_container = tk.Frame(parent, bg=color)
        btn_container.pack(side="left", padx=6)
        
        btn = tk.Button(btn_container,
                       text=text,
                       font=("Segoe UI", 11, "bold"),
                       bg=color,
                       fg="white",
                       activebackground=color,
                       activeforeground="white",
                       padx=24,
                       pady=14,
                       border=0,
                       cursor="hand2" if state == tk.NORMAL else "arrow",
                       command=command,
                       state=state,
                       relief="flat")
        btn.pack()
        
        original_color = color
        hover_color = self.lighten_color(color)
        
        def on_enter(e):
            if btn['state'] == tk.NORMAL:
                btn['bg'] = hover_color
                btn_container['bg'] = hover_color
        
        def on_leave(e):
            if btn['state'] == tk.NORMAL:
                btn['bg'] = original_color
                btn_container['bg'] = original_color
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        return btn

    def lighten_color(self, color):
        """Lighten a hex color"""
        color = color.lstrip('#')
        rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        lighter = tuple(min(255, int(c * 1.2)) for c in rgb)
        return f"#{lighter[0]:02x}{lighter[1]:02x}{lighter[2]:02x}"

    def show_empty_state(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        empty_container = tk.Frame(self.scrollable_frame, bg=self.colors['bg_card'])
        empty_container.pack(expand=True, fill="both", pady=100)
        
        # Animated icon effect
        icon_frame = tk.Frame(empty_container, bg=self.colors['bg_hover'],
                             width=140, height=140)
        icon_frame.pack()
        icon_frame.pack_propagate(False)
        
        tk.Label(icon_frame,
                text="📂",
                font=("Segoe UI", 70),
                bg=self.colors['bg_hover']).place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(empty_container,
                text="No Images Yet",
                font=("Segoe UI", 22, "bold"),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(pady=(30, 8))
        
        tk.Label(empty_container,
                text="Add photos with GPS data to visualize your journey",
                font=("Segoe UI", 12),
                bg=self.colors['bg_card'],
                fg=self.colors['text_muted']).pack()

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def add_image(self):
        files = filedialog.askopenfilenames(
            title="Select Images with GPS Data",
            filetypes=[("Image Files", "*.jpg *.jpeg *.JPG *.JPEG")]
        )
        if not files:
            return

        new_files = [f for f in files if f not in self.selected_files]
        
        if not new_files:
            messagebox.showinfo("Info", "All images already added", icon='info')
            return
        
        self.selected_files.extend(new_files)
        self.refresh_thumbnails()

    def clear_all(self):
        if not self.selected_files:
            return
        
        if messagebox.askyesno("Confirm", f"Remove all {len(self.selected_files)} images?"):
            self.selected_files = []
            self.refresh_thumbnails()

    def delete_image(self, index):
        if 0 <= index < len(self.selected_files):
            del self.selected_files[index]
            self.refresh_thumbnails()

    def refresh_thumbnails(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.thumbnail_refs = []

        if not self.selected_files:
            self.show_empty_state()
            self.update_status(0)
            return

        for idx, file_path in enumerate(self.selected_files):
            self.create_image_card(idx, file_path)

        self.update_status(len(self.selected_files))

    def create_image_card(self, idx, file_path):
        card = tk.Frame(self.scrollable_frame,
                       bg=self.colors['bg_hover'],
                       relief="flat",
                       bd=0)
        card.pack(fill="x", padx=20, pady=10)

        try:
            img = Image.open(file_path)
            img.thumbnail((120, 120), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.thumbnail_refs.append(photo)
            
            # Image with rounded effect
            img_container = tk.Frame(card, bg=self.colors['bg_dark'], 
                                    width=130, height=130)
            img_container.pack(side="left", padx=20, pady=20)
            img_container.pack_propagate(False)
            
            thumb_label = tk.Label(img_container, image=photo, 
                                  bg=self.colors['bg_dark'])
            thumb_label.place(relx=0.5, rely=0.5, anchor="center")
        except Exception:
            error_frame = tk.Frame(card, bg="#3f1f1f", width=130, height=130)
            error_frame.pack(side="left", padx=20, pady=20)
            error_frame.pack_propagate(False)
            tk.Label(error_frame, text="⚠️", font=("Segoe UI", 32),
                    bg="#3f1f1f", fg=self.colors['danger']).place(
                        relx=0.5, rely=0.5, anchor="center")

        info_frame = tk.Frame(card, bg=self.colors['bg_hover'])
        info_frame.pack(side="left", fill="both", expand=True, padx=15)

        filename = os.path.basename(file_path)
        tk.Label(info_frame,
                text=filename,
                font=("Segoe UI", 12, "bold"),
                bg=self.colors['bg_hover'],
                fg=self.colors['text_primary'],
                anchor="w").pack(fill="x", pady=(20, 5))

        badge = tk.Label(info_frame,
                        text=f"#{idx + 1}",
                        font=("Segoe UI", 10, "bold"),
                        bg=self.colors['primary'],
                        fg="white",
                        padx=12,
                        pady=4)
        badge.pack(anchor="w", pady=(8, 15))

        delete_btn = tk.Button(info_frame,
                              text="🗑️ Remove",
                              font=("Segoe UI", 10, "bold"),
                              bg=self.colors['danger'],
                              fg="white",
                              activebackground=self.colors['danger_hover'],
                              activeforeground="white",
                              padx=18,
                              pady=8,
                              border=0,
                              cursor="hand2",
                              command=lambda i=idx: self.delete_image(i))
        delete_btn.pack(anchor="w", pady=(0, 20))

    def update_status(self, count):
        if count == 0:
            self.status_icon.config(text="ℹ️")
            self.status_label.config(
                text="No images selected yet",
                fg=self.colors['text_secondary'])
            self.generate_straight_btn.config(state=tk.DISABLED)
            self.generate_road_btn.config(state=tk.DISABLED)
        else:
            self.status_icon.config(text="✅")
            self.status_label.config(
                text=f"{count} image(s) ready • Click a button to generate map",
                fg=self.colors['success'])
            self.generate_straight_btn.config(state=tk.NORMAL)
            self.generate_road_btn.config(state=tk.NORMAL)

    def generate_map(self, use_roads=False):
        if not self.selected_files:
            messagebox.showerror("Error", "Please add at least one image.")
            return

        self.status_icon.config(text="⏳")
        self.status_label.config(text="Processing images...",
                                fg=self.colors['warning'])
        self.root.update()

        self.text_box.config(state="normal")
        self.text_box.delete(1.0, tk.END)

        invalid_files = []
        results = []
        
        for f_path in self.selected_files:
            filename = os.path.basename(f_path)
            lat, lon, error_msg = process_image(f_path)
            
            if error_msg:
                results.append(f"❌ {filename}\n   {error_msg}\n\n")
                invalid_files.append(filename)
            else:
                results.append(f"✅ {filename}\n   GPS: {lat:.6f}, {lon:.6f}\n\n")

        self.text_box.insert(tk.END, "".join(results))
        self.text_box.config(state="disabled")
        self.notebook.select(1)

        if invalid_files:
            self.status_icon.config(text="⚠️")
            self.status_label.config(
                text=f"{len(invalid_files)} image(s) with invalid GPS data",
                fg=self.colors['danger'])
            messagebox.showerror(
                "GPS Data Error",
                f"These images have invalid/missing GPS data:\n\n" +
                "\n".join(f"• {f}" for f in invalid_files))
            return

        self.status_icon.config(text="🎉")
        self.status_label.config(text="Generating map...",
                                fg=self.colors['success'])
        
        try:
            with open("metadata.csv", "w", newline='') as f:
                f.write("filename,latitude,longitude\n")
                for f_path in self.selected_files:
                    lat, lon, _ = process_image(f_path)
                    f.write(f"{os.path.basename(f_path)},{lat},{lon}\n")
            
            mapping_utils.show_map(self.root, self.selected_files, use_road_routes=use_roads)
            
            self.status_icon.config(text="✅")
            self.status_label.config(text="Map generated successfully!",
                                    fg=self.colors['success'])
            
        except Exception as e:
            self.status_icon.config(text="❌")
            self.status_label.config(text="Error generating map",
                                    fg=self.colors['danger'])
            messagebox.showerror("Error", f"Could not generate map: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = GpsMapApp(root)
    root.mainloop()