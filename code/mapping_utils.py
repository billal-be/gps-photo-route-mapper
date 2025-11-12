import pandas as pd
from tkintermapview import TkinterMapView
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os
import requests  
import time      

# --- Function pasted from route_app.py ---
import pandas as pd
from tkintermapview import TkinterMapView
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os
import requests  
import time      

# --- Function pasted from route_app.py ---
def get_osrm_route(start, end):
    """
    Fetches a real road route from the OSRM project server.
    """
    # Note: OSRM uses (longitude, latitude)
    url = f"http://router.project-osrm.org/route/v1/driving/{start[1]},{start[0]};{end[1]},{end[0]}?overview=full&geometries=geojson"
    
    try:
        print(f"  > Fetching route from {start} to {end}...")
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if data.get('code') == 'Ok' and data.get('routes'):
            route = data['routes'][0]
            distance = route['distance'] / 1000  # in km
            duration = route['duration'] / 60   # in minutes
            
            # OSRM returns [lon, lat], we need [lat, lon] for tkintermapview
            coordinates = route['geometry']['coordinates']
            route_coords = [[coord[1], coord[0]] for coord in coordinates]
            
            print(f"    [OK] Route found: {distance:.1f} km")
            return route_coords, distance, duration
        else:
            print(f"    [X] OSRM error: {data.get('message')}")
            return None, None, None
    except Exception as e:
        print(f"    [X] Network/Request Error: {e}")
        return None, None, None


# --- MODIFIED: Function signature now accepts 'use_road_routes' ---
def show_map(parent, image_files=None, use_road_routes=True):
    """
    Reads metadata.csv and displays a map with photo markers and a path.
    The path type is determined by 'use_road_routes'.
    """
    
    if image_files is None:
        image_files = []
    
    # Load coordinates
    try:
        df = pd.read_csv("metadata.csv")
    except FileNotFoundError:
        print("Error: metadata.csv not found")
        messagebox.showerror("Error", "metadata.csv not found.")
        return
    except Exception as e:
        print(f"Error reading CSV: {e}")
        messagebox.showerror("Error", f"Error reading CSV: {e}")
        return

    if "latitude" not in df.columns or "longitude" not in df.columns:
        print("Error: CSV must have 'latitude' and 'longitude' columns")
        messagebox.showerror("Error", "CSV must have 'latitude' and 'longitude' columns.")
        return

    # Filter out rows with no GPS data
    df_valid = df.dropna(subset=["latitude", "longitude"]).reset_index()
    coords = df_valid[["latitude", "longitude"]].values.tolist()
    
    if len(coords) < 2:
        print("No valid coordinates found in CSV or not enough points for a path.")
        messagebox.showwarning("Warning", "Not enough valid GPS points (need at least 2) to draw a path.")
        return

    # Create a mapping from filename to full path
    filename_to_path = {}
    if image_files:
        filename_to_path = {os.path.basename(path): path for path in image_files}

    # Create map window
    map_window = tk.Toplevel(parent)
    map_window.title("🗺️ Photo Route Map")
    map_window.geometry("1400x800")
    map_window.configure(bg="#1f2937")

    # Create header frame
    header_frame = tk.Frame(map_window, bg="#2563eb", height=60)
    header_frame.pack(fill="x")
    header_frame.pack_propagate(False)
    
    title_label = tk.Label(
        header_frame,
        text=f"🗺️ Your Photo Journey • {len(coords)} Locations",
        font=("Segoe UI", 16, "bold"),
        bg="#2563eb",
        fg="white"
    )
    title_label.pack(pady=15)

    # Create control frame
    control_frame = tk.Frame(map_window, bg="#374151", height=50)
    control_frame.pack(fill="x")
    control_frame.pack_propagate(False)
    
    # Info label
    info_label = tk.Label(
        control_frame,
        text="💡 Click on photo markers to see details",
        font=("Segoe UI", 10),
        bg="#374151",
        fg="#d1d5db"
    )
    info_label.pack(side=tk.LEFT, padx=20, pady=10)

    # Create map widget
    map_widget = TkinterMapView(map_window, corner_radius=0)
    map_widget.pack(fill="both", expand=True)

    # Store photo references to prevent garbage collection
    photo_refs = []

    # Add photo markers for each point
    for i, row in df_valid.iterrows():
        lat = row["latitude"]
        lon = row["longitude"]
        filename = row["filename"]
        
        # Get the full path
        full_path = filename_to_path.get(filename)
        
        if full_path and os.path.exists(full_path):
            try:
                # Create thumbnail for marker
                img = Image.open(full_path)
                
                # Create circular thumbnail (smaller size)
                img.thumbnail((50, 50), Image.Resampling.LANCZOS)
                
                # Make it square
                width, height = img.size
                size = min(width, height)
                left = (width - size) // 2
                top = (height - size) // 2
                img = img.crop((left, top, left + size, top + size))
                
                # Add border effect
                img = img.resize((40, 40), Image.Resampling.LANCZOS)
                bordered = Image.new('RGB', (50, 50), 'white')
                bordered.paste(img, (5, 5))
                
                photo = ImageTk.PhotoImage(bordered)
                photo_refs.append(photo)
                
                # Determine marker text
                if i == 0:
                    marker_text = f"🚩 START\n{filename}"
                elif i == len(df_valid) - 1:
                    marker_text = f"🏁 END\n{filename}"
                else:
                    marker_text = f"📍 #{i+1}\n{filename}"
                
                # Add marker with photo
                marker = map_widget.set_marker(
                    lat, lon,
                    text=marker_text,
                    icon=photo,
                    text_color="#1f2937",
                    font=("Segoe UI", 9, "bold")
                )
                
            except Exception as e:
                print(f"Error creating photo marker for {filename}: {e}")
                # Fallback to text marker
                if i == 0:
                    map_widget.set_marker(lat, lon, text=f"🚩 START: {filename}")
                elif i == len(df_valid) - 1:
                    map_widget.set_marker(lat, lon, text=f"🏁 END: {filename}")
                else:
                    map_widget.set_marker(lat, lon, text=f"📍 {filename}")
        else:
            # Fallback to text marker if image not found
            if i == 0:
                map_widget.set_marker(lat, lon, text=f"🚩 START: {filename}")
            elif i == len(df_valid) - 1:
                map_widget.set_marker(lat, lon, text=f"🏁 END: {filename}")
            else:
                map_widget.set_marker(lat, lon, text=f"📍 {filename}")

    # --- NEW: Logic to choose path type ---
    if len(coords) >= 2:
        
        # This is the new "Road Route" logic
        if use_road_routes:
            print("\nFetching REAL ROAD routes from OSRM...")
            total_distance = 0
            total_duration = 0
            
            # Loop through coordinates in pairs: (0, 1), (1, 2), (2, 3), ...
            for i in range(len(coords) - 1):
                start_point = coords[i]
                end_point = coords[i+1]
                
                # Get filename for logging
                start_name = df_valid.iloc[i]['filename']
                end_name = df_valid.iloc[i+1]['filename']
                print(f"Segment {i+1}/{len(coords)-1}: ({start_name} -> {end_name})")
                
                # Call the routing function
                route_coords, distance, duration = get_osrm_route(start_point, end_point)
                
                if route_coords:
                    # Draw this segment's road path
                    # Using the blue color you requested
                    map_widget.set_path(route_coords, color="#3b82f6", width=5) 
                    total_distance += distance
                    total_duration += duration
                else:
                    print(f"    [!] Failed to get route for segment {i+1}. Drawing straight line as fallback.")
                    # Fallback: draw a straight, dashed line for this segment
                    map_widget.set_path([start_point, end_point], color="#AAAAAA", width=3, dashed=True)
                
                # Add a small delay to avoid hammering the free API server
                time.sleep(0.5)
            
            print("-" * 20)
            print(f"Total estimated road distance: {total_distance:.1f} km")
            print(f"Total estimated drive time: {total_duration:.0f} minutes")
            
            # Update info label with total distance
            info_label.config(text=f"Total Road Distance: {total_distance:.1f} km ({total_duration:.0f} min drive)")
        
        # This is the original "Straight Line" logic
        else:
            print("\nDrawing STRAIGHT LINE path...")
            # 'coords' is the list of all points. This draws one continuous straight line.
            map_widget.set_path(coords, color="#3b82f6", width=4)
            info_label.config(text="💡 Showing straight-line connections")
    # --- END OF NEW LOGIC ---


    # Calculate center point (average of all coordinates)
    center_lat = sum(coord[0] for coord in coords) / len(coords)
    center_lon = sum(coord[1] for coord in coords) / len(coords)
    
    # Set position to center
    map_widget.set_position(center_lat, center_lon)
    
    # Calculate appropriate zoom level based on coordinate spread
    lat_range = max(coord[0] for coord in coords) - min(coord[0] for coord in coords)
    lon_range = max(coord[1] for coord in coords) - min(coord[1] for coord in coords)
    max_range = max(lat_range, lon_range)
    
    # Determine zoom level (approximate)
    if max_range > 10:
        zoom = 6
    elif max_range > 5:
        zoom = 8
    elif max_range > 1:
        zoom = 10
    elif max_range > 0.5:
        zoom = 12
    elif max_range > 0.1:
        zoom = 14
    else:
        zoom = 15
    
    map_widget.set_zoom(zoom)