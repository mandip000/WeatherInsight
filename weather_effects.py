"""
weather_effects.py
---------------------
Builds a realistic-looking animated sky for the GUI using Pillow
(PIL): a smooth vertical color gradient (not flat colors), a soft
glowing sun or moon positioned along a real sunrise-to-sunset arc,
a star field at night, and a horizon silhouette. Rain, snow, and
clouds are then animated on top of that image inside a Tkinter
Canvas.

The pixel-drawing logic (gradient, glow, stars, horizon) is written
as plain functions that don't depend on Tkinter at all — they just
take numbers in and return a Pillow Image out. That makes them easy
to reason about/test on their own. The WeatherEffectsCanvas class is
only responsible for displaying that image and animating rain/snow/
clouds on top of it.
"""

import math
import random
import tkinter as tk
from PIL import Image, ImageDraw, ImageTk, ImageFilter

CANVAS_WIDTH = 900
CANVAS_HEIGHT = 190

# Color keyframes: (top-of-sky color, horizon color)
DAWN = ((35, 25, 70), (255, 150, 110))
DAY = ((40, 130, 225), (185, 225, 255))
DUSK = ((40, 15, 60), (255, 95, 90))
NIGHT = ((5, 8, 25), (20, 25, 55))


def _lerp(c1, c2, t):
    """Blends two RGB colors. t=0 -> c1, t=1 -> c2. This is how we get
    a smooth gradient instead of a single flat color."""
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def gradient_colors(day_fraction, is_day):
    """
    Picks the sky's top/bottom colors for this moment. day_fraction
    goes 0 (sunrise) -> 1 (sunset); colors blend through
    dawn -> day -> dusk as it increases. At night we use a fixed
    night gradient instead.
    """
    if not is_day:
        return NIGHT

    if day_fraction < 0.5:
        t = day_fraction / 0.5
        return _lerp(DAWN[0], DAY[0], t), _lerp(DAWN[1], DAY[1], t)
    else:
        t = (day_fraction - 0.5) / 0.5
        return _lerp(DAY[0], DUSK[0], t), _lerp(DAY[1], DUSK[1], t)


def sun_moon_position(day_fraction, is_day):
    """
    Returns (x, y) for the sun/moon. During the day it follows a
    sine-shaped arc from sunrise to sunset — low near the horizon,
    highest at midday, low again at sunset. At night the moon just
    sits high in the sky.
    """
    ground_y = CANVAS_HEIGHT - 40
    arc_height = CANVAS_HEIGHT - 65

    if is_day:
        x = 50 + day_fraction * (CANVAS_WIDTH - 100)
        y = ground_y - math.sin(day_fraction * math.pi) * arc_height
    else:
        x, y = CANVAS_WIDTH - 100, 45
    return x, y


def build_sky_image(condition, day_fraction, is_day):
    """Builds the full static sky: gradient + horizon + glowing sun/moon + stars."""
    img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT))
    draw = ImageDraw.Draw(img)

    top, bottom = gradient_colors(day_fraction, is_day)
    for y in range(CANVAS_HEIGHT):
        color = _lerp(top, bottom, y / CANVAS_HEIGHT)
        draw.line([(0, y), (CANVAS_WIDTH, y)], fill=color)

    _draw_horizon(draw, is_day)
    img = _add_glow(img, day_fraction, is_day)

    if not is_day:
        _draw_stars(ImageDraw.Draw(img))

    return img


def _draw_horizon(draw, is_day):
    """A simple rolling-hill silhouette so the sky has depth, not just color."""
    base_y = CANVAS_HEIGHT - 26
    points = [(0, CANVAS_HEIGHT)]
    for x in range(0, CANVAS_WIDTH + 20, 20):
        y = base_y - 10 * math.sin(x / 90) - 6 * math.sin(x / 37 + 1)
        points.append((x, y))
    points.append((CANVAS_WIDTH, CANVAS_HEIGHT))

    color = (18, 30, 40) if is_day else (8, 11, 20)
    draw.polygon(points, fill=color)


def _add_glow(img, day_fraction, is_day):
    """Adds a soft blurred glow behind the sun/moon, then a crisp core on top —
    this soft-edge blending is what makes it look like real light instead of
    a flat circle."""
    cx, cy = sun_moon_position(day_fraction, is_day)

    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)

    if is_day:
        halo, core = (255, 210, 120), (255, 235, 160, 255)
    else:
        halo, core = (170, 190, 230), (225, 230, 245, 255)

    odraw.ellipse([cx - 55, cy - 55, cx + 55, cy + 55], fill=halo + (90,))
    overlay = overlay.filter(ImageFilter.GaussianBlur(14))

    combined = Image.alpha_composite(img.convert("RGBA"), overlay)
    cdraw = ImageDraw.Draw(combined)
    cdraw.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=core)
    return combined.convert("RGB")


def _draw_stars(draw):
    for _ in range(60):
        x = random.randint(0, CANVAS_WIDTH)
        y = random.randint(0, CANVAS_HEIGHT - 40)
        size = random.choice([1, 1, 1, 2])
        b = random.randint(160, 255)
        draw.ellipse([x, y, x + size, y + size], fill=(b, b, b))


def make_cloud_sprite(is_day):
    """Pre-renders one soft, blurred cloud shape, reused for every cloud on screen."""
    img = Image.new("RGBA", (140, 70), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    color = (235, 240, 248, 230) if is_day else (150, 160, 185, 200)
    for x, y, r in [(20, 35, 45), (55, 15, 55), (90, 30, 50), (65, 45, 40)]:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)
    return img.filter(ImageFilter.GaussianBlur(6))


# ---------------- Tkinter widget ----------------
class WeatherEffectsCanvas(tk.Canvas):
    """Displays the generated sky image and animates rain/snow/clouds on top of it."""

    def __init__(self, parent, **kwargs):
        super().__init__(
            parent, width=CANVAS_WIDTH, height=CANVAS_HEIGHT,
            highlightthickness=0, bg="#0a0e14", **kwargs
        )
        self.condition = None
        self.day_fraction = 0.5
        self.is_day = True

        self.bg_photo = None       # keeps a reference so it isn't garbage collected
        self.cloud_photo = None
        self.cloud_items = []
        self.raindrops = []
        self.snowflakes = []
        self._animation_job = None

        self._draw_placeholder()

    def update_weather(self, condition, sunrise, sunset, current_time):
        """Call this right after every successful weather fetch."""
        self.condition = condition
        if sunset > sunrise:
            self.day_fraction = max(0.0, min(1.0, (current_time - sunrise) / (sunset - sunrise)))
        else:
            self.day_fraction = 0.5
        self.is_day = sunrise <= current_time <= sunset
        self._rebuild_scene()

    def _draw_placeholder(self):
        self.delete("all")
        self.create_text(
            CANVAS_WIDTH / 2, CANVAS_HEIGHT / 2,
            text="Search a city to bring the sky to life",
            fill="#00ff9c", font=("Consolas", 11),
        )

    def _rebuild_scene(self):
        if self._animation_job:
            self.after_cancel(self._animation_job)
            self._animation_job = None

        self.delete("all")

        sky_img = build_sky_image(self.condition, self.day_fraction, self.is_day)
        self.bg_photo = ImageTk.PhotoImage(sky_img)
        self.create_image(0, 0, anchor="nw", image=self.bg_photo)

        self.raindrops = []
        self.snowflakes = []
        self.cloud_items = []

        condition = (self.condition or "").lower()
        if any(w in condition for w in ["cloud", "mist", "haze", "fog"]):
            self._setup_clouds()
        if any(w in condition for w in ["rain", "drizzle", "thunderstorm"]):
            self._setup_rain()
        elif "snow" in condition:
            self._setup_snow()

        self._animate()

    def _setup_clouds(self):
        self.cloud_photo = ImageTk.PhotoImage(make_cloud_sprite(self.is_day))
        for _ in range(3):
            x = random.randint(-50, CANVAS_WIDTH)
            y = random.randint(10, 55)
            item = self.create_image(x, y, anchor="nw", image=self.cloud_photo)
            speed = random.uniform(0.2, 0.6)
            self.cloud_items.append((item, speed))

    def _setup_rain(self):
        for _ in range(50):
            x = random.randint(0, CANVAS_WIDTH)
            y = random.randint(0, CANVAS_HEIGHT)
            length = random.randint(10, 20)
            line = self.create_line(x, y, x - 3, y + length, fill="#9fdcff", width=2, stipple="gray50")
            self.raindrops.append(line)

    def _setup_snow(self):
        for _ in range(35):
            x = random.randint(0, CANVAS_WIDTH)
            y = random.randint(0, CANVAS_HEIGHT)
            size = random.randint(2, 4)
            flake = self.create_oval(x, y, x + size, y + size, fill="white", outline="")
            self.snowflakes.append(flake)

    def _animate(self):
        for drop in self.raindrops:
            self.move(drop, -2, 14)
            _, y1, _, _ = self.coords(drop)
            if y1 > CANVAS_HEIGHT:
                self.move(drop, 0, -CANVAS_HEIGHT - 20)

        for flake in self.snowflakes:
            self.move(flake, random.choice([-1, 0, 1]), 3)
            _, y1, _, _ = self.coords(flake)
            if y1 > CANVAS_HEIGHT:
                self.move(flake, 0, -CANVAS_HEIGHT - 10)

        for item, speed in self.cloud_items:
            self.move(item, speed, 0)
            x1, _ = self.coords(item)
            if x1 > CANVAS_WIDTH:
                self.move(item, -CANVAS_WIDTH - 150, 0)

        self._animation_job = self.after(60, self._animate)
