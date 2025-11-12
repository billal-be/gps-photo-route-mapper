import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QPushButton,QVBoxLayout, QWidget, QHBoxLayout, QLabel)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl, QTimer
import tempfile
import os
import requests


class MapWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Road Route Finder")
        self.setGeometry(100, 100, 1000, 700)

        self.start = None
        self.end = None
        self.map_center = [36.7, 3.0]
        self.zoom = 6

        self.web_view = QWebEngineView()

        self.status_label = QLabel("Click on the map to set START point (green)")
        self.status_label.setStyleSheet("padding: 10px; background-color: #e8f5e9; font-size: 14px; font-weight: bold;")

        self.reset_button = QPushButton("Reset Points")
        self.reset_button.clicked.connect(self.reset_points)

        self.route_button = QPushButton("Show Route")
        self.route_button.clicked.connect(self.calculate_route)
        self.route_button.setEnabled(False)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.reset_button)
        button_layout.addWidget(self.route_button)

        layout = QVBoxLayout()
        layout.addWidget(self.status_label)
        layout.addWidget(self.web_view)
        layout.addLayout(button_layout)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.create_map()

    def create_map(self):
        print(f"\n{'='*60}")
        print(f"CREATING MAP")
        print(f"START: {self.start}")
        print(f"END: {self.end}")
        print(f"{'='*60}\n")
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Map</title>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        body {{ margin: 0; padding: 0; }}
        #map {{ position: absolute; top: 0; bottom: 0; left: 0; right: 0; }}
    </style>
</head>
<body>
    <div id="map"></div>
    <script>
        console.log('Starting map initialization...');
        
        // Create map
        var map = L.map('map').setView([{self.map_center[0]}, {self.map_center[1]}], {self.zoom});
        console.log('Map created:', map);
        
        // Add OpenStreetMap tiles
        L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
            attribution: '&copy; OpenStreetMap contributors',
            maxZoom: 19
        }}).addTo(map);
        console.log('Tiles added');
        
        // Store markers globally
        var startMarker = null;
        var endMarker = null;
        var routeLine = null;
"""

        if self.start:
            print(f">>> Adding START marker at {self.start}")
            html_content += f"""
        // Add START marker (green)
        startMarker = L.marker([{self.start[0]}, {self.start[1]}], {{
            icon: L.icon({{
                iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-green.png',
                shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
                iconSize: [25, 41],
                iconAnchor: [12, 41],
                popupAnchor: [1, -34],
                shadowSize: [41, 41]
            }})
        }}).addTo(map);
        startMarker.bindPopup('<b>START</b><br>Lat: {self.start[0]:.4f}<br>Lon: {self.start[1]:.4f}');
        
        // Add green circle
        L.circle([{self.start[0]}, {self.start[1]}], {{
            color: 'green',
            fillColor: '#90EE90',
            fillOpacity: 0.5,
            radius: 2000
        }}).addTo(map);
        console.log('START marker added');
"""

        if self.end:
            print(f">>> Adding END marker at {self.end}")
            html_content += f"""
        // Add END marker (red)
        endMarker = L.marker([{self.end[0]}, {self.end[1]}], {{
            icon: L.icon({{
                iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
                shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
                iconSize: [25, 41],
                iconAnchor: [12, 41],
                popupAnchor: [1, -34],
                shadowSize: [41, 41]
            }})
        }}).addTo(map);
        endMarker.bindPopup('<b>END</b><br>Lat: {self.end[0]:.4f}<br>Lon: {self.end[1]:.4f}');
        
        // Add red circle
        L.circle([{self.end[0]}, {self.end[1]}], {{
            color: 'red',
            fillColor: '#FFB6C1',
            fillOpacity: 0.5,
            radius: 2000
        }}).addTo(map);
        console.log('END marker added');
"""

        if self.start and self.end and hasattr(self, 'route_coordinates'):
            print(f">>> Adding route with {len(self.route_coordinates)} points")
            route_points = ', '.join([f'[{lat}, {lng}]' for lat, lng in self.route_coordinates])
            html_content += f"""
        // Add route line
        var routePoints = [{route_points}];
        routeLine = L.polyline(routePoints, {{
            color: '#2196F3',
            weight: 6,
            opacity: 0.8
        }}).addTo(map);
        routeLine.bindPopup('Distance: {self.route_distance:.1f} km');
        
        // Fit bounds to show all
        map.fitBounds([[{self.start[0]}, {self.start[1]}], [{self.end[0]}, {self.end[1]}]]);
        console.log('Route added');
"""

        html_content += """
        // Add click handler
        map.on('click', function(e) {
            var lat = e.latlng.lat;
            var lng = e.latlng.lng;
            console.log('Map clicked at:', lat, lng);
            
            // Create a temporary marker to show the click worked
            var tempMarker = L.marker([lat, lng]).addTo(map);
            tempMarker.bindPopup('Clicked: ' + lat.toFixed(4) + ', ' + lng.toFixed(4)).openPopup();
            
            // Store coordinates in page title (hacky but works)
            document.title = 'CLICK:' + lat + ',' + lng;
        });
        
        // Check for clicks every second
        setInterval(function() {
            var title = document.title;
            if (title.startsWith('CLICK:')) {
                var coords = title.replace('CLICK:', '').split(',');
                var lat = parseFloat(coords[0]);
                var lng = parseFloat(coords[1]);
                console.log('Detected click:', lat, lng);
                
                // Reset title
                document.title = 'Map';
                
                // Send to Python via page reload with parameters
                window.location.href = 'http://localhost:8080/?lat=' + lat + '&lng=' + lng;
            }
        }, 500);
        
        console.log('[OK] MAP READY - Click anywhere!');
    </script>
</body>
</html>
"""

        html_path = os.path.join(tempfile.gettempdir(), 'route_map.html')
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"Map saved to: {html_path}")
        print(f"Loading...\n")
        self.web_view.setUrl(QUrl.fromLocalFile(html_path))
        
        self.web_view.urlChanged.connect(self.handle_url_change)

    def handle_url_change(self, url):
        """Handle URL changes which indicate map clicks"""
        url_str = url.toString()
        if 'localhost:8080' in url_str and 'lat=' in url_str and 'lng=' in url_str:
            
            from urllib.parse import parse_qs, urlparse
            parsed = urlparse(url_str)
            params = parse_qs(parsed.query)
            
            if 'lat' in params and 'lng' in params:
                lat = float(params['lat'][0])
                lng = float(params['lng'][0])
                self.handle_map_click(lat, lng)
            QTimer.singleShot(100, self.load_map_again)

    def load_map_again(self):
        """Reload the map after handling click"""
        html_path = os.path.join(tempfile.gettempdir(), 'route_map.html')
        self.web_view.setUrl(QUrl.fromLocalFile(html_path))

    def handle_map_click(self, lat, lng):
        print(f"\n{'='*60}")
        print(f"[CLICK] PYTHON RECEIVED CLICK!")
        print(f"   Latitude:  {lat:.6f}")
        print(f"   Longitude: {lng:.6f}")
        print(f"{'='*60}\n")

        if not self.start:
            self.start = (lat, lng)
            self.status_label.setText(f"[OK] START set ({lat:.4f}, {lng:.4f}) - Click again for END")
            self.status_label.setStyleSheet("padding: 10px; background-color: #fff3e0; font-size: 14px; font-weight: bold;")
            print(f">>> START POINT SET\n")
            self.create_map()
            
        elif not self.end:
            self.end = (lat, lng)
            self.status_label.setText(f"[OK] END set ({lat:.4f}, {lng:.4f}) - Click 'Show Route'")
            self.status_label.setStyleSheet("padding: 10px; background-color: #e3f2fd; font-size: 14px; font-weight: bold;")
            self.route_button.setEnabled(True)
            print(f">>> END POINT SET\n")
            self.create_map()
            
        else:
            self.status_label.setText("[!] Both points set. Reset to start over")
            self.status_label.setStyleSheet("padding: 10px; background-color: #fff3cd; font-size: 14px; font-weight: bold;")
            print(">>> Ignoring - both points already set\n")

    def get_osrm_route(self, start, end):
        try:
            url = f"http://router.project-osrm.org/route/v1/driving/{start[1]},{start[0]};{end[1]},{end[0]}?overview=full&geometries=geojson"
            print(f"Fetching route...")
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if data.get('code') == 'Ok' and data.get('routes'):
                route = data['routes'][0]
                distance = route['distance'] / 1000
                duration = route['duration'] / 60
                coordinates = route['geometry']['coordinates']
                route_coords = [[coord[1], coord[0]] for coord in coordinates]
                print(f"[OK] Route: {distance:.1f} km, {duration:.0f} min\n")
                return route_coords, distance, duration
            else:
                print(f"[X] OSRM error\n")
                return None, None, None
        except Exception as e:
            print(f"[X] Error: {e}\n")
            return None, None, None

    def calculate_route(self):
        if not self.start or not self.end:
            return

        print(f">>> CALCULATING ROUTE...\n")
        self.status_label.setText("Calculating route...")
        self.status_label.setStyleSheet("padding: 10px; background-color: #fff3cd; font-size: 14px; font-weight: bold;")
        QApplication.processEvents()

        route_coords, distance, duration = self.get_osrm_route(self.start, self.end)

        if route_coords:
            self.route_coordinates = route_coords
            self.route_distance = distance
            self.route_duration = duration
            self.status_label.setText(f"[OK] Route: {distance:.1f} km | {duration:.0f} min")
            self.status_label.setStyleSheet("padding: 10px; background-color: #d4edda; font-size: 14px; font-weight: bold;")
            self.create_map()
        else:
            self.status_label.setText("[X] Route calculation failed")
            self.status_label.setStyleSheet("padding: 10px; background-color: #f8d7da; font-size: 14px; font-weight: bold;")

    def reset_points(self):
        print(f"\n>>> RESETTING\n")
        self.start = None
        self.end = None
        self.route_button.setEnabled(False)
        
        for attr in ['route_coordinates', 'route_distance', 'route_duration']:
            if hasattr(self, attr):
                delattr(self, attr)
        
        self.status_label.setText("Click on map to set START (green)")
        self.status_label.setStyleSheet("padding: 10px; background-color: #e8f5e9; font-size: 14px; font-weight: bold;")
        self.create_map()

    def closeEvent(self, event):
        event.accept()


if __name__ == "__main__":
    print("\n" + "="*60)
    print("   ROAD ROUTE FINDER")
    print("="*60 + "\n")
    
    app = QApplication(sys.argv)
    window = MapWindow()
    window.show()
    
    print("[OK] Window ready - CLICK THE MAP NOW!\n")
    sys.exit(app.exec_())