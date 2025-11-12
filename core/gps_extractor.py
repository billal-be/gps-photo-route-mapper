# core/gps_extractor.py
"""
GPS extraction logic separated from UI
"""
import os
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS


def get_exif_data(image):
    """Extract EXIF data from an image"""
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
    """Safe division to avoid division by zero"""
    return 0.0 if den == 0 else num / den


def rational_to_float(value):
    """Convert rational number to float"""
    try:
        if isinstance(value, tuple):
            return safe_div(float(value[0]), float(value[1]))
        return float(value)
    except Exception:
        return float(value)


def get_decimal_from_dms(dms, ref):
    """Convert DMS (Degrees, Minutes, Seconds) to decimal coordinates"""
    try:
        degrees = rational_to_float(dms[0])
        minutes = rational_to_float(dms[1])
        seconds = rational_to_float(dms[2])
        decimal = degrees + minutes / 60.0 + seconds / 3600.0
        if ref in ["S", "W"]:
            decimal = -decimal
        return decimal
    except Exception:
        return None


def get_lat_lon(exif_data):
    """Extract latitude and longitude from EXIF data"""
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
    """
    Process an image file and extract GPS coordinates.

    Returns:
        tuple: (latitude, longitude, error_message)
               If successful: (float, float, None)
               If failed: (None, None, error_message)
    """
    try:
        # Verify image
        with Image.open(file_path) as img:
            img.verify()

        # Open and process
        image = Image.open(file_path)
        exif_data = get_exif_data(image)
        lat, lon = get_lat_lon(exif_data)

        if lat is None or lon is None:
            return None, None, f"No GPS data in: {os.path.basename(file_path)}"

        # Validate coordinates
        try:
            lat_float = float(lat)
            lon_float = float(lon)
            if not (-90 <= lat_float <= 90) or not (-180 <= lon_float <= 180):
                return (
                    None,
                    None,
                    f"Invalid GPS coordinates in: {os.path.basename(file_path)}",
                )
        except Exception:
            return (
                None,
                None,
                f"Invalid GPS data format in: {os.path.basename(file_path)}",
            )

        return lat_float, lon_float, None
    except Exception:
        return None, None, f"Invalid image file: {os.path.basename(file_path)}"


def validate_coordinates(coords_list):
    """
    Validate a list of coordinates

    Returns:
        tuple: (valid_coords, invalid_files)
    """
    valid = []
    invalid = []

    for coord_data in coords_list:
        filename, lat, lon = coord_data
        if lat is not None and lon is not None:
            valid.append((filename, lat, lon))
        else:
            invalid.append(filename)

    return valid, invalid
