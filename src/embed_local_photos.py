from pathlib import Path

html = Path("index.html").read_text()

# Replace external URLs with local assets/images paths
html = html.replace(
    "https://unsplash.com",
    "assets/images/melbourne_airshed.jpg",
)
html = html.replace(
    "https://unsplash.com",
    "assets/images/aqm_station.jpg",
)

# Make the station photo display cleanly without cropping the anemometer & inlet
html = html.replace("height: 135px; object-fit: cover;", "height: 175px; object-fit: cover; object-position: center 25%;")
html = html.replace("height: 220px; object-fit: cover;", "height: 260px; object-fit: cover; object-position: center 45%;")

Path("index.html").write_text(html)
print("Embedded local assets/images/melbourne_airshed.jpg and assets/images/aqm_station.jpg into index.html!")
