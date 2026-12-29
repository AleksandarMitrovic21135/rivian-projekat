// The page doesn't know where the API is: it comes from the address, ?api=http://...
const API_URL = new URLSearchParams(location.search).get("api");
const SERBIA_CENTER = [44.0165, 21.0059];

const status = document.querySelector("#status");

// The map of Serbia, with OpenStreetMap tiles. The markers go into one group, so they are easy to clear.
const map = L.map("map").setView(SERBIA_CENTER, 7);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);
const markers = L.markerClusterGroup().addTo(map);

// TODO: the popup for one charger: naziv, adresa, grad i poštanski broj, broj priključaka, verifikovan, ID.
//       Write "N/A" when a value is missing. Use textContent, not innerHTML: the text comes from OCM.
// const popupFor = (charger) => { ... };

const popupFor = (charger) => {
  const verified = { true: "Da", false: "Ne" }[charger.isRecentlyVerified];
  const lines = [
    `Naziv: ${charger.title ?? "N/A"}`,
    `Adresa: ${charger.addressLine1 ?? "N/A"}`,
    `Grad: ${charger.townRaw ?? "N/A"}, ${charger.postcode ?? "N/A"}`,
    `Broj priključaka: ${charger.numberOfPoints ?? "N/A"}`,
    `Verifikovan: ${verified ?? "N/A"}`,
    `ID: ${charger.chargerId}`,
  ];
  const popup = document.createElement("div");
  for (const text of lines) {
    const line = document.createElement("div");
    line.textContent = text;
    popup.append(line);
  }
  return popup;
};

// TODO: one marker per charger, L.marker([latitude, longitude]).bindPopup(...).addTo(markers),
//       zoom the map to them (map.fitBounds) and write "Prikazano N punjača" into status.
// const showChargers = (data) => { ... };

const showChargers = (data) => {
  markers.clearLayers();
  const points = [];
  for (const charger of data.chargers) {
    const point = [charger.latitude, charger.longitude];
    L.marker(point).bindPopup(popupFor(charger)).addTo(markers);
    points.push(point);
  }
  if (points.length > 0) map.fitBounds(points);
  status.textContent = `Prikazano ${points.length} punjača`;
};

const loadChargers = async (town) => {
  const response = await fetch(`${API_URL}/chargers?town=${encodeURIComponent(town)}`);
  if (!response.ok) throw new Error(`API je vratio ${response.status}`);
  showChargers(await response.json());
};

document.querySelector("#search").addEventListener("submit", (event) => {
  event.preventDefault();
  loadChargers(document.querySelector("#town").value).catch((error) => {
    status.textContent = `Greška: ${error.message}. Detalji su u konzoli browsera.`;
  });
});

if (!API_URL) {
  status.textContent = "Dodaj ?api=<URL iz npm run url> na kraj adrese stranice.";
}
