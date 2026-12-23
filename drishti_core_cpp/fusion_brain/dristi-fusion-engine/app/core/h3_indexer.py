import h3


def lat_lng_to_cell(latitude: float, longitude: float, resolution: int = 9) -> str:
    return h3.latlng_to_cell(latitude, longitude, resolution)
