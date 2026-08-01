function searchNGO() {
  const pin = document.getElementById("pinInput").value.trim();
  const resultDiv = document.getElementById("result");

  if (!/^\d{6}$/.test(pin)) {
    // Basic validation: 6-digit PIN
    resultDiv.textContent = "Please enter a valid 6‑digit PIN code.";
    return;
  }

  const mapsURL = `https://www.google.com/maps/search/education+ngo+near+${pin}/`;

  resultDiv.innerHTML = `
    Searching for education NGOs near <strong>${pin}</strong>...<br>
    <a href="${mapsURL}" target="_blank" class="map-link">View results on Google Maps</a>
  `;
}
