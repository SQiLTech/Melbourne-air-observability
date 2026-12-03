from pathlib import Path

img_dir = Path("assets/images")
img_dir.mkdir(parents=True, exist_ok=True)
imgs = sorted([p for p in img_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}])
print("Found images in assets/images/:", [p.name for p in imgs])

if len(imgs) < 2:
    print("Please save both images into melbourne-air-observability/assets/images/ first!")
else:
    # Larger/wider image goes to the hero banner; second image goes to the station banner
    imgs_by_size = sorted(imgs, key=lambda p: p.stat().st_size, reverse=True)
    hero_img = f"assets/images/{imgs_by_size[0].name}"
    station_img = f"assets/images/{imgs_by_size[1].name}"

    html = Path("index.html").read_text()
    html = html.replace("assets/images/melbourne_airshed.jpg", hero_img)
    html = html.replace("assets/images/aqm_station.jpg", station_img)
    Path("index.html").write_text(html)
    print(f"Linked hero={hero_img} and station={station_img} in index.html!")
