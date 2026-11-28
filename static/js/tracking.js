// ==================== 1. DELIVERY PARTNER LIVE GPS SENDER ====================
let gpsWatchId = null;

function startPartnerGpsBroadcast(statusBadgeId) {
  const statusEl = document.getElementById(statusBadgeId);
  if (!("geolocation" in navigator)) {
    if (statusEl) statusEl.textContent = "GPS not supported on this browser.";
    return;
  }

  if (statusEl) statusEl.textContent = "Requesting GPS permission...";

  gpsWatchId = navigator.geolocation.watchPosition(
    async (position) => {
      const lat = position.coords.latitude;
      const lng = position.coords.longitude;
      if (statusEl) {
        statusEl.textContent = `Live GPS Active: ${lat.toFixed(5)}, ${lng.toFixed(5)}`;
      }
      try {
        await fetch("/delivery/api/update-gps", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ lat, lng }),
        });
      } catch (err) {
        console.error("GPS sync failed:", err);
      }
    },
    (error) => {
      if (statusEl) statusEl.textContent = `GPS Warning: ${error.message}`;
    },
    { enableHighAccuracy: true, maximumAge: 5000, timeout: 10000 }
  );
}

// ==================== 2. CUSTOMER LIVE MAP TRACKER ====================
function initCustomerLiveMap(orderId, mapElementId, infoElementId) {
  const mapEl = document.getElementById(mapElementId);
  const infoEl = document.getElementById(infoElementId);
  if (!mapEl || typeof L === "undefined") return;

  // Default center (Murshidabad / Berhampore) until rider GPS arrives
  const map = L.map(mapElementId).setView([24.1047, 88.2515], 14);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: "&copy; OpenStreetMap contributors",
  }).addTo(map);

  let riderMarker = null;

  async function pollRiderLocation() {
    try {
      const res = await fetch(`/delivery/api/order-gps/${orderId}`);
      const data = await res.json();

      if (!data.assigned) {
        if (infoEl) infoEl.textContent = "Waiting for a delivery partner to accept your parcel...";
        return;
      }

      if (data.lat && data.lng) {
        const coords = [data.lat, data.lng];
        if (!riderMarker) {
          riderMarker = L.marker(coords).addTo(map);
          map.setView(coords, 15);
        } else {
          riderMarker.setLatLng(coords);
          map.panTo(coords);
        }
        riderMarker.bindPopup(`<b>${data.partner_name}</b><br>${data.vehicle}<br>Status: ${data.status}`).openPopup();
        if (infoEl) {
          infoEl.textContent = `Live GPS: ${data.partner_name} (${data.vehicle}) • Updated just now`;
        }
      } else if (infoEl) {
        infoEl.textContent = `${data.partner_name} is assigned. Waiting for rider's device GPS signal...`;
      }
    } catch (e) {
      console.error("Polling rider GPS error:", e);
    }
  }

  pollRiderLocation();
  setInterval(pollRiderLocation, 5000); // Refresh live every 5 seconds
}
