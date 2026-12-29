// Chargers along the road between two towns. Uses map, markers, popupFor, status and API_URL from app.js.
const routeLayer = L.layerGroup().addTo(map);

const showRoute = (data) => {
  markers.clearLayers();
  routeLayer.clearLayers();
  const road = L.polyline(data.route, { color: "#2563eb", weight: 4 }).addTo(routeLayer);

  for (const charger of data.chargers) {
    // The usual popup plus how far along the road the charger is.
    const popup = popupFor(charger);
    const line = document.createElement("div");
    line.textContent = `Na ${charger.km}. km od polaska`;
    popup.append(line);
    L.marker([charger.latitude, charger.longitude]).bindPopup(popup).addTo(routeLayer);
  }

  map.fitBounds(road.getBounds());
  status.textContent = `Put: ${data.lengthKm} km. Prikazano ${data.chargers.length} punjača.`;
};

document.querySelector("#route").addEventListener("submit", async (event) => {
  event.preventDefault();
  const query = new URLSearchParams({
    from: document.querySelector("#from").value,
    to: document.querySelector("#to").value,
  });
  status.textContent = "Računam rutu...";
  try {
    const response = await fetch(`${API_URL}/route?${query}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.error ?? `API je vratio ${response.status}`);
    showRoute(data);
  } catch (error) {
    status.textContent = `Greška: ${error.message}`;
  }
});

// A new town search removes the route from the map.
document.querySelector("#search").addEventListener("submit", () => routeLayer.clearLayers());
