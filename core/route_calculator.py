# core/route_calculator.py
"""
Route calculation logic using OSRM API
"""
import requests
import time

# API Settings
OSRM_API_URL = "http://router.project-osrm.org/route/v1/driving"
OSRM_TIMEOUT = 10
OSRM_REQUEST_DELAY = 0.5


def get_osrm_route(start, end):
    """
    Fetches a real road route from the OSRM project server.

    Args:
        start: tuple (latitude, longitude)
        end: tuple (latitude, longitude)

    Returns:
        tuple: (route_coords, distance_km, duration_min)
               or (None, None, None) if failed
    """
    # OSRM uses (longitude, latitude)
    url = f"{OSRM_API_URL}/{start[1]},{start[0]};{end[1]},{end[0]}?overview=full&geometries=geojson"

    try:
        print(f"  > Fetching route from {start} to {end}...")
        response = requests.get(url, timeout=OSRM_TIMEOUT)
        data = response.json()

        if data.get("code") == "Ok" and data.get("routes"):
            route = data["routes"][0]
            distance = route["distance"] / 1000  # in km
            duration = route["duration"] / 60  # in minutes

            # OSRM returns [lon, lat], we need [lat, lon]
            coordinates = route["geometry"]["coordinates"]
            route_coords = [[coord[1], coord[0]] for coord in coordinates]

            print(f"    [OK] Route found: {distance:.1f} km")
            return route_coords, distance, duration
        else:
            print(f"    [X] OSRM error: {data.get('message')}")
            return None, None, None
    except Exception as e:
        print(f"    [X] Network/Request Error: {e}")
        return None, None, None


def calculate_multi_segment_route(coords):
    """
    Calculate routes for multiple segments (consecutive coordinate pairs).

    Args:
        coords: list of (lat, lon) tuples

    Returns:
        tuple: (all_route_segments, total_distance, total_duration, failed_segments)
    """
    all_segments = []
    total_distance = 0
    total_duration = 0
    failed_segments = []

    print("\nFetching REAL ROAD routes from OSRM...")

    for i in range(len(coords) - 1):
        start_point = coords[i]
        end_point = coords[i + 1]

        print(f"Segment {i+1}/{len(coords)-1}")

        route_coords, distance, duration = get_osrm_route(start_point, end_point)

        if route_coords:
            all_segments.append(
                {
                    "coords": route_coords,
                    "distance": distance,
                    "duration": duration,
                    "start": start_point,
                    "end": end_point,
                }
            )
            total_distance += distance
            total_duration += duration
        else:
            failed_segments.append(i + 1)
            # Add fallback straight line
            all_segments.append(
                {
                    "coords": [start_point, end_point],
                    "distance": 0,
                    "duration": 0,
                    "start": start_point,
                    "end": end_point,
                    "is_fallback": True,
                }
            )

        # Delay to avoid hammering the API
        time.sleep(OSRM_REQUEST_DELAY)

    print("-" * 20)
    print(f"Total estimated road distance: {total_distance:.1f} km")
    print(f"Total estimated drive time: {total_duration:.0f} minutes")

    return all_segments, total_distance, total_duration, failed_segments


def calculate_center_and_zoom(coords):
    """
    Calculate map center and appropriate zoom level.

    Args:
        coords: list of (lat, lon) tuples

    Returns:
        tuple: (center_lat, center_lon, zoom_level)
    """
    if not coords:
        return 0, 0, 6

    # Calculate center
    center_lat = sum(coord[0] for coord in coords) / len(coords)
    center_lon = sum(coord[1] for coord in coords) / len(coords)

    # Calculate zoom based on coordinate spread
    lat_range = max(coord[0] for coord in coords) - min(coord[0] for coord in coords)
    lon_range = max(coord[1] for coord in coords) - min(coord[1] for coord in coords)
    max_range = max(lat_range, lon_range)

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

    return center_lat, center_lon, zoom
