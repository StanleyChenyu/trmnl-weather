import io
import json
import urllib.request
from datetime import datetime, timedelta, timezone
now = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")

from PIL import Image, ImageDraw, ImageFont

W, H = 1404, 1872
OUTPUT = Path(__file__).with_name("weather.png")

CITIES = [
    {"city": "牡丹江", "lat": 44.5536, "lon": 129.6382},
    {"city": "昆明", "lat": 25.0389, "lon": 102.7183},
]

WMO = {
    0: "晴", 1: "晴间多云", 2: "多云", 3: "阴",
    45: "雾", 48: "雾凇", 51: "毛毛雨", 53: "毛毛雨", 55: "毛毛雨",
    61: "小雨", 63: "中雨", 65: "大雨", 71: "小雪", 73: "中雪", 75: "大雪",
    77: "米雪", 80: "阵雨", 81: "阵雨", 82: "强阵雨", 85: "阵雪", 86: "强阵雪",
    95: "雷阵雨", 96: "雷雨", 99: "强雷雨",
}


def font(size, bold=False):
    if bold:
        candidates = [
            "C:/Windows/Fonts/msyhbd.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.otf",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        ]
    else:
        candidates = [
            "C:/Windows/Fonts/msyh.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.otf",
            "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def fetch_weather(cfg):
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={cfg['lat']}&longitude={cfg['lon']}"
        "&current=temperature_2m,weather_code,relative_humidity_2m,wind_speed_10m"
        "&daily=temperature_2m_max,temperature_2m_min,weather_code"
        "&timezone=Asia%2FShanghai&forecast_days=4"
    )
    with urllib.request.urlopen(url, timeout=25) as response:
        data = json.loads(response.read().decode("utf-8"))
    return data["current"], data["daily"]


def draw_panel(draw, cfg, y0):
    current, daily = fetch_weather(cfg)
    temp = current["temperature_2m"]
    desc = WMO.get(current["weather_code"], f"代码{current['weather_code']}")
    humidity = current["relative_humidity_2m"]
    wind = current["wind_speed_10m"]

    draw.line([(60, y0), (W - 60, y0)], fill=0, width=4)
    draw.text((60, y0 + 25), cfg["city"], font=font(78, True), fill=0)
    draw.text((60, y0 + 130), f"{temp:g}°C", font=font(150, True), fill=0)
    draw.text((650, y0 + 165), desc, font=font(72), fill=0)
    draw.text((650, y0 + 285), f"湿度 {humidity}%   风速 {wind:g} km/h", font=font(38), fill=0)

    labels = ["明天", "后天", "大后天"]
    xs = [60, 500, 940]
    for i in range(3):
        idx = i + 1
        hi = daily["temperature_2m_max"][idx]
        lo = daily["temperature_2m_min"][idx]
        dd = WMO.get(daily["weather_code"][idx], "")
        x = xs[i]
        draw.text((x, y0 + 420), labels[i], font=font(38, True), fill=0)
        draw.text((x, y0 + 480), dd, font=font(38), fill=0)
        draw.text((x, y0 + 545), f"{hi:g}° / {lo:g}°", font=font(46, True), fill=0)


def main():
    img = Image.new("1", (W, H), 1)
    draw = ImageDraw.Draw(img)

    now = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
    draw.text((60, 30), "双城市天气", font=font(62, True), fill=0)
    draw.text((930, 50), now, font=font(34), fill=0)

    draw_panel(draw, CITIES[0], 130)
    draw_panel(draw, CITIES[1], 1010)

    draw.line([(60, H - 90), (W - 60, H - 90)], fill=0, width=3)
    draw.text((60, H - 70), "Open-Meteo · GitHub Pages", font=font(30), fill=0)

    img.save(OUTPUT, format="PNG")
    print(f"saved {OUTPUT}")


if __name__ == "__main__":
    main()
