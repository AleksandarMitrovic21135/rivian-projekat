"""GET /route?from=..&to=.. : the road between two towns and the chargers along it."""
import json
import statistics
import urllib.request

from functions.db import table
from functions.responses import json_response
from functions.route_math import cumulative_km, locate
from functions.towns import normalize_town

OSRM_URL = "https://router.project-osrm.org/route/v1/driving"
# How far from the road a charger may be.
MAX_OFF_ROUTE_KM = 5


def all_chargers():
    """The whole table. A Scan is fine here: a route can pass any town and there are few items."""
    chargers, query = [], {}
    while True:
        page = table.scan(**query)
        chargers.extend(page["Items"])
        if "LastEvaluatedKey" not in page:
            return chargers
        query["ExclusiveStartKey"] = page["LastEvaluatedKey"]


def town_center(chargers, town):
    """Coordinates of a town: the median of its chargers (one far away charger doesn't move it)."""
    points = [(float(c["latitude"]), float(c["longitude"])) for c in chargers if c.get("town") == town]
    if not points:
        return None
    return statistics.median(p[0] for p in points), statistics.median(p[1] for p in points)


def fetch_route(start, end):
    """The road from start to end, as a list of (lat, lon). OSRM uses the order lon,lat."""
    url = f"{OSRM_URL}/{start[1]},{start[0]};{end[1]},{end[0]}?overview=full&geometries=geojson"
    request = urllib.request.Request(url, headers={"User-Agent": "ev-chargers-matf/1.0"})
    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.load(response)
    return [(lat, lon) for lon, lat in data["routes"][0]["geometry"]["coordinates"]]


def handler(event, context):
    params = event.get("queryStringParameters") or {}
    chargers = all_chargers()

    ends = []
    for name in ("from", "to"):
        center = town_center(chargers, normalize_town(params.get(name)))
        if center is None:
            return json_response(404, {"error": f"Ne znam gde je grad '{params.get(name, '')}' (nema punjača)."})
        ends.append(center)

    try:
        route = fetch_route(*ends)
    except Exception as error:
        print(f"OSRM failed: {error}")
        return json_response(502, {"error": "Servis za rute trenutno ne odgovara."})

    km = cumulative_km(route)

    on_route = []
    for charger in chargers:
        position, away = locate((float(charger["latitude"]), float(charger["longitude"])), route, km)
        if away <= MAX_OFF_ROUTE_KM:
            on_route.append({**charger, "km": round(position)})
    on_route.sort(key=lambda c: c["km"])

    return json_response(200, {"lengthKm": round(km[-1]), "route": route, "chargers": on_route})
