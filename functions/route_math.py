"""Distances along a route. No AWS here, only calculations."""
import math

EARTH_RADIUS_KM = 6371


def distance_km(a, b):
    """Haversine distance between two points given as (lat, lon)."""
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))


def cumulative_km(route):
    """For every point of the route: how many km from the start."""
    total = [0.0]
    for a, b in zip(route, route[1:]):
        total.append(total[-1] + distance_km(a, b))
    return total


def locate(point, route, km):
    """Where the route passes closest to the point: (km from start, km away from the road)."""
    # Over short distances the Earth is nearly flat: degrees -> km around the point.
    scale_y = 111.32
    scale_x = scale_y * math.cos(math.radians(point[0]))
    best_distance, best_km = float("inf"), 0.0
    for i, (a, b) in enumerate(zip(route, route[1:])):
        ax, ay = (a[1] - point[1]) * scale_x, (a[0] - point[0]) * scale_y
        bx, by = (b[1] - point[1]) * scale_x, (b[0] - point[0]) * scale_y
        dx, dy = bx - ax, by - ay
        length = dx * dx + dy * dy
        # t is where on the segment the closest point is: 0 = at a, 1 = at b.
        t = 0.0 if length == 0 else max(0.0, min(1.0, -(ax * dx + ay * dy) / length))
        distance = math.hypot(ax + t * dx, ay + t * dy)
        if distance < best_distance:
            best_distance, best_km = distance, km[i] + t * (km[i + 1] - km[i])
    return best_km, best_distance
