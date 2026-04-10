#!/usr/bin/env python3
"""
stellarium.py — ASCII Planetarium
Real-time night sky rendered in your terminal.
"""

import curses
import math
import time
from datetime import datetime, timezone, timedelta

# ─────────────────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────────────────

CHAR_ASPECT = 2.0       # Terminal chars are ~2x taller than wide
DEFAULT_FOV = 90         # Horizontal field of view in degrees
MIN_FOV = 30
MAX_FOV = 160
STATUS_ROWS = 2          # Bottom rows reserved for UI

# ─────────────────────────────────────────────────────────
#  STAR CATALOG
#  (name, RA_hours, Dec_degrees, visual_magnitude, spectral)
# ─────────────────────────────────────────────────────────

STARS = [
    # ── Ursa Major (Big Dipper) ──
    ("Dubhe",       11.06,  61.75, 1.79, "K"),
    ("Merak",       11.03,  56.38, 2.37, "A"),
    ("Phecda",      11.90,  53.69, 2.44, "A"),
    ("Megrez",      12.26,  57.03, 3.31, "A"),
    ("Alioth",      12.90,  55.96, 1.77, "A"),
    ("Mizar",       13.40,  54.93, 2.27, "A"),
    ("Alkaid",      13.79,  49.31, 1.86, "B"),
    # ── Ursa Minor ──
    ("Polaris",      2.53,  89.26, 2.02, "F"),
    ("Kochab",      14.85,  74.16, 2.08, "K"),
    ("Pherkad",     15.35,  71.83, 3.00, "A"),
    # ── Orion ──
    ("Betelgeuse",   5.92,   7.41, 0.42, "M"),
    ("Rigel",        5.24,  -8.20, 0.13, "B"),
    ("Bellatrix",    5.42,   6.35, 1.64, "B"),
    ("Saiph",        5.80,  -9.67, 2.09, "B"),
    ("Alnitak",      5.68,  -1.94, 1.77, "O"),
    ("Alnilam",      5.60,  -1.20, 1.69, "B"),
    ("Mintaka",      5.53,  -0.30, 2.23, "O"),
    # ── Canis Major ──
    ("Sirius",       6.75, -16.72,-1.46, "A"),
    ("Adhara",       6.98, -28.97, 1.50, "B"),
    ("Wezen",        7.14, -26.39, 1.84, "F"),
    ("Mirzam",       6.38, -17.96, 1.98, "B"),
    ("Aludra",       7.40, -29.30, 2.45, "B"),
    # ── Canis Minor ──
    ("Procyon",      7.66,   5.22, 0.34, "F"),
    # ── Taurus ──
    ("Aldebaran",    4.60,  16.51, 0.85, "K"),
    ("Elnath",       5.44,  28.61, 1.65, "B"),
    ("Alcyone",      3.79,  24.11, 2.87, "B"),
    # ── Gemini ──
    ("Castor",       7.58,  31.89, 1.58, "A"),
    ("Pollux",       7.76,  28.03, 1.14, "K"),
    ("Alhena",       6.63,  16.40, 1.93, "A"),
    ("Tejat",        6.38,  22.51, 2.88, "M"),
    # ── Leo ──
    ("Regulus",     10.14,  11.97, 1.35, "B"),
    ("Denebola",    11.82,  14.57, 2.14, "A"),
    ("Algieba",     10.33,  19.84, 2.28, "K"),
    ("Zosma",       11.24,  20.52, 2.56, "A"),
    # ── Virgo ──
    ("Spica",       13.42, -11.16, 0.97, "B"),
    # ── Bootes ──
    ("Arcturus",    14.26,  19.18,-0.05, "K"),
    # ── Lyra ──
    ("Vega",        18.62,  38.78, 0.03, "A"),
    ("Sheliak",     18.83,  33.36, 3.45, "B"),
    ("Sulafat",     18.98,  32.69, 3.24, "B"),
    # ── Cygnus ──
    ("Deneb",       20.69,  45.28, 1.25, "A"),
    ("Sadr",        20.37,  40.26, 2.20, "F"),
    ("Gienah Cyg",  20.77,  33.97, 2.48, "K"),
    ("Albireo",     19.51,  27.96, 3.08, "K"),
    ("Delta Cyg",   19.75,  45.13, 2.87, "B"),
    # ── Aquila ──
    ("Altair",      19.85,   8.87, 0.76, "A"),
    ("Tarazed",     19.77,  10.61, 2.72, "K"),
    ("Alshain",     19.92,   6.41, 3.71, "G"),
    # ── Scorpius ──
    ("Antares",     16.49, -26.43, 0.96, "M"),
    ("Shaula",      17.56, -37.10, 1.63, "B"),
    ("Sargas",      17.62, -42.99, 1.87, "F"),
    ("Dschubba",    16.01, -22.62, 2.32, "B"),
    ("Graffias",    16.09, -19.81, 2.62, "B"),
    ("Wei",         16.84, -34.29, 2.29, "K"),
    # ── Sagittarius (Teapot) ──
    ("Kaus Aus",    18.40, -34.38, 1.85, "B"),
    ("Nunki",       18.92, -26.30, 2.02, "B"),
    ("Ascella",     19.04, -29.88, 2.59, "A"),
    ("Kaus Med",    18.35, -29.83, 2.70, "K"),
    ("Kaus Bor",    18.23, -25.42, 2.81, "K"),
    # ── Cassiopeia ──
    ("Schedar",      0.68,  56.54, 2.23, "K"),
    ("Caph",         0.15,  59.15, 2.27, "F"),
    ("Gamma Cas",    0.95,  60.72, 2.47, "B"),
    ("Ruchbah",      1.36,  60.24, 2.68, "A"),
    ("Segin",        1.91,  63.67, 3.37, "B"),
    # ── Pegasus (Great Square) ──
    ("Markab",      23.08,  15.21, 2.49, "B"),
    ("Scheat",      23.06,  28.08, 2.42, "M"),
    ("Algenib",      0.22,  15.18, 2.83, "B"),
    ("Enif",        21.74,   9.87, 2.39, "K"),
    # ── Andromeda ──
    ("Alpheratz",    0.14,  29.09, 2.06, "B"),
    ("Mirach",       1.16,  35.62, 2.05, "M"),
    ("Almach",       2.07,  42.33, 2.17, "K"),
    # ── Perseus ──
    ("Mirfak",       3.41,  49.86, 1.80, "F"),
    ("Algol",        3.14,  40.96, 2.12, "B"),
    # ── Auriga ──
    ("Capella",      5.28,  46.00, 0.08, "G"),
    ("Menkalinan",   6.00,  44.95, 1.90, "A"),
    # ── Centaurus ──
    ("Rigil Kent",  14.66, -60.83,-0.01, "G"),
    ("Hadar",       14.06, -60.37, 0.61, "B"),
    # ── Crux (Southern Cross) ──
    ("Acrux",       12.44, -63.10, 0.76, "B"),
    ("Mimosa",      12.80, -59.69, 1.25, "B"),
    ("Gacrux",      12.52, -57.11, 1.63, "M"),
    ("Delta Cru",   12.25, -58.75, 2.80, "B"),
    # ── Eridanus ──
    ("Achernar",     1.63, -57.24, 0.46, "B"),
    # ── Piscis Austrinus ──
    ("Fomalhaut",   22.96, -29.62, 1.16, "A"),
    # ── Carina ──
    ("Canopus",      6.40, -52.70,-0.74, "F"),
    # ── Aries ──
    ("Hamal",        2.12,  23.46, 2.00, "K"),
    ("Sheratan",     1.91,  20.81, 2.64, "A"),
    # ── Corvus ──
    ("Gienah Crv",  12.26, -17.54, 2.59, "B"),
    ("Kraz",        12.57, -23.40, 2.65, "G"),
    ("Algorab",     12.50, -16.52, 2.95, "A"),
    ("Minkar",      12.17, -22.62, 3.02, "K"),
    # ── Notable singles ──
    ("Alphard",      9.46,  -8.66, 1.98, "K"),
    ("Rasalhague",  17.58,  12.56, 2.07, "A"),
    ("Alphecca",    15.58,  26.71, 2.23, "A"),
    ("Eltanin",     17.94,  51.49, 2.23, "K"),
    ("Alnair",      22.14, -46.96, 1.74, "B"),
    ("Atria",       16.81, -69.03, 1.92, "K"),
]

# ─────────────────────────────────────────────────────────
#  CONSTELLATION STICK FIGURES
# ─────────────────────────────────────────────────────────

CONSTELLATIONS = {
    "Ursa Major": [
        ("Alkaid", "Mizar"), ("Mizar", "Alioth"), ("Alioth", "Megrez"),
        ("Megrez", "Phecda"), ("Phecda", "Merak"), ("Merak", "Dubhe"),
        ("Dubhe", "Megrez"),
    ],
    "Ursa Minor": [
        ("Polaris", "Kochab"), ("Kochab", "Pherkad"),
    ],
    "Orion": [
        ("Betelgeuse", "Bellatrix"),
        ("Betelgeuse", "Alnitak"), ("Bellatrix", "Mintaka"),
        ("Mintaka", "Alnilam"), ("Alnilam", "Alnitak"),
        ("Alnitak", "Saiph"), ("Mintaka", "Rigel"),
    ],
    "Canis Major": [
        ("Sirius", "Mirzam"), ("Sirius", "Wezen"),
        ("Wezen", "Adhara"), ("Wezen", "Aludra"),
    ],
    "Taurus": [
        ("Aldebaran", "Elnath"),
    ],
    "Gemini": [
        ("Castor", "Pollux"),
        ("Castor", "Tejat"), ("Pollux", "Alhena"),
        ("Tejat", "Alhena"),
    ],
    "Leo": [
        ("Regulus", "Algieba"), ("Algieba", "Zosma"),
        ("Zosma", "Denebola"),
    ],
    "Lyra": [
        ("Vega", "Sheliak"), ("Sheliak", "Sulafat"), ("Sulafat", "Vega"),
    ],
    "Cygnus": [
        ("Deneb", "Sadr"), ("Sadr", "Albireo"),
        ("Delta Cyg", "Sadr"), ("Sadr", "Gienah Cyg"),
    ],
    "Aquila": [
        ("Altair", "Tarazed"), ("Altair", "Alshain"),
    ],
    "Scorpius": [
        ("Graffias", "Dschubba"), ("Dschubba", "Antares"),
        ("Antares", "Wei"), ("Wei", "Shaula"), ("Shaula", "Sargas"),
    ],
    "Sagittarius": [
        ("Kaus Bor", "Kaus Med"), ("Kaus Med", "Kaus Aus"),
        ("Kaus Aus", "Ascella"), ("Ascella", "Nunki"),
        ("Nunki", "Kaus Bor"),
    ],
    "Cassiopeia": [
        ("Caph", "Schedar"), ("Schedar", "Gamma Cas"),
        ("Gamma Cas", "Ruchbah"), ("Ruchbah", "Segin"),
    ],
    "Pegasus": [
        ("Markab", "Scheat"), ("Scheat", "Alpheratz"),
        ("Alpheratz", "Algenib"), ("Algenib", "Markab"),
    ],
    "Andromeda": [
        ("Alpheratz", "Mirach"), ("Mirach", "Almach"),
    ],
    "Crux": [
        ("Acrux", "Gacrux"), ("Mimosa", "Delta Cru"),
    ],
    "Corvus": [
        ("Gienah Crv", "Algorab"), ("Algorab", "Kraz"),
        ("Kraz", "Minkar"), ("Minkar", "Gienah Crv"),
    ],
    "Aries": [
        ("Hamal", "Sheratan"),
    ],
}

# ─────────────────────────────────────────────────────────
#  CITIES
# ─────────────────────────────────────────────────────────

CITIES = [
    ("London",        51.51,   -0.13),
    ("New York",      40.71,  -74.01),
    ("Tokyo",         35.68,  139.69),
    ("Sydney",       -33.87,  151.21),
    ("Istanbul",      41.01,   28.98),
    ("Sao Paulo",    -23.55,  -46.63),
    ("Cairo",         30.04,   31.24),
    ("Los Angeles",   34.05, -118.24),
    ("Berlin",        52.52,   13.40),
    ("Moscow",        55.76,   37.62),
    ("Cape Town",    -33.92,   18.42),
    ("Beijing",       39.90,  116.40),
    ("Buenos Aires", -34.60,  -58.38),
    ("Reykjavik",     64.15,  -21.94),
    ("Singapore",      1.35,  103.82),
]

# ─────────────────────────────────────────────────────────
#  ASTRONOMY CALCULATIONS
# ─────────────────────────────────────────────────────────

def julian_date(dt):
    """Julian Date from a UTC datetime."""
    y, m = dt.year, dt.month
    d = dt.day + (dt.hour + dt.minute / 60.0 + dt.second / 3600.0) / 24.0
    if m <= 2:
        y -= 1
        m += 12
    A = y // 100
    B = 2 - A + A // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + B - 1524.5


def gmst_degrees(jd):
    """Greenwich Mean Sidereal Time in degrees."""
    T = (jd - 2451545.0) / 36525.0
    g = (280.46061837
         + 360.98564736629 * (jd - 2451545.0)
         + 0.000387933 * T * T
         - T * T * T / 38710000.0)
    return g % 360


def sun_position(jd):
    """Approximate Sun RA (hours) and Dec (degrees)."""
    n = jd - 2451545.0
    L = (280.460 + 0.9856474 * n) % 360
    g = math.radians((357.528 + 0.9856003 * n) % 360)
    lam = math.radians(L + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g))
    eps = math.radians(23.439 - 0.0000004 * n)
    ra = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))
    dec = math.asin(max(-1, min(1, math.sin(eps) * math.sin(lam))))
    return (math.degrees(ra) / 15.0) % 24, math.degrees(dec)


def moon_position(jd):
    """Approximate Moon RA (hours) and Dec (degrees)."""
    T = (jd - 2451545.0) / 36525.0
    L0 = math.radians((218.316 + 481267.881 * T) % 360)
    M = math.radians((134.963 + 477198.868 * T) % 360)
    F = math.radians((93.272 + 483202.018 * T) % 360)
    lon = math.degrees(L0) + 6.289 * math.sin(M)
    lat = 5.128 * math.sin(F)
    lon_r = math.radians(lon)
    lat_r = math.radians(lat)
    eps = math.radians(23.439)
    ra = math.atan2(
        math.sin(lon_r) * math.cos(eps) - math.tan(lat_r) * math.sin(eps),
        math.cos(lon_r)
    )
    dec = math.asin(max(-1, min(1,
        math.sin(lat_r) * math.cos(eps)
        + math.cos(lat_r) * math.sin(eps) * math.sin(lon_r)
    )))
    return (math.degrees(ra) / 15.0) % 24, math.degrees(dec)


def to_altaz(ra_h, dec_d, lat_d, lst_d):
    """Equatorial (RA/Dec) → Horizontal (Alt/Az). All angles in degrees except RA in hours."""
    ha = math.radians(lst_d - ra_h * 15.0)
    dec = math.radians(dec_d)
    lat = math.radians(lat_d)
    sin_alt = math.sin(dec) * math.sin(lat) + math.cos(dec) * math.cos(lat) * math.cos(ha)
    alt = math.asin(max(-1.0, min(1.0, sin_alt)))
    cos_alt = math.cos(alt)
    if abs(cos_alt) < 1e-10:
        return math.degrees(alt), 0.0
    cos_az = (math.sin(dec) - math.sin(alt) * math.sin(lat)) / (cos_alt * math.cos(lat) + 1e-15)
    cos_az = max(-1.0, min(1.0, cos_az))
    az = math.acos(cos_az)
    if math.sin(ha) > 0:
        az = 2 * math.pi - az
    return math.degrees(alt), math.degrees(az)


# ─────────────────────────────────────────────────────────
#  STEREOGRAPHIC PROJECTION
# ─────────────────────────────────────────────────────────

def stereo_project(alt_d, az_d, c_alt, c_az, fov, scr_w, scr_h):
    """Project alt/az to screen coordinates using stereographic projection.
    Returns (sx, sy) or None if behind viewer."""
    a0 = math.radians(c_alt)
    z0 = math.radians(c_az)
    a = math.radians(alt_d)
    z = math.radians(az_d)
    dz = z - z0

    cos_c = math.sin(a0) * math.sin(a) + math.cos(a0) * math.cos(a) * math.cos(dz)
    if cos_c < -0.2:
        return None  # Behind viewer

    denom = 1.0 + cos_c
    if denom < 0.01:
        return None
    k = 1.0 / denom

    x = k * math.cos(a) * math.sin(dz)
    y = k * (math.cos(a0) * math.sin(a) - math.sin(a0) * math.cos(a) * math.cos(dz))

    # Scale: half-FOV angle maps to half screen width
    fov_half = math.radians(fov / 2.0)
    edge = math.tan(fov_half / 2.0)
    if edge < 0.001:
        edge = 0.001
    scale = (scr_w / 2.0) / edge

    sx = int(scr_w / 2.0 + x * scale)
    sy = int(scr_h / 2.0 - y * scale / CHAR_ASPECT)

    if 0 <= sx < scr_w and 0 <= sy < scr_h:
        return (sx, sy)
    return None


# ─────────────────────────────────────────────────────────
#  DRAWING HELPERS
# ─────────────────────────────────────────────────────────

def safe_addstr(scr, y, x, s, attr=0):
    h, w = scr.getmaxyx()
    if y < 0 or y >= h or x >= w:
        return
    if x < 0:
        s = s[-x:]
        x = 0
    try:
        scr.addstr(y, x, s[:w - x], attr)
    except curses.error:
        pass


def bresenham(x0, y0, x1, y1):
    """Yield (x, y) points along a line."""
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        yield (x0, y0)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def az_label(az):
    """Convert azimuth to compass direction string."""
    dirs = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
            "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    return dirs[int((az % 360 + 11.25) / 22.5) % 16]


def coord_str(lat, lon):
    """Format lat/lon as string."""
    ns = "N" if lat >= 0 else "S"
    ew = "E" if lon >= 0 else "W"
    return f"{abs(lat):.1f}\u00b0{ns} {abs(lon):.1f}\u00b0{ew}"


# ─────────────────────────────────────────────────────────
#  COLOR SETUP
# ─────────────────────────────────────────────────────────

# Color pair assignments
C_DIM_BLUE = 1
C_CYAN = 2
C_WHITE = 3
C_YELLOW = 4
C_RED = 5
C_GREEN = 6
C_MAGENTA = 7
C_DIM_WHITE = 8


def init_colors():
    curses.start_color()
    try:
        curses.use_default_colors()
        bg = -1
    except curses.error:
        bg = curses.COLOR_BLACK
    curses.init_pair(C_DIM_BLUE, curses.COLOR_BLUE, bg)
    curses.init_pair(C_CYAN, curses.COLOR_CYAN, bg)
    curses.init_pair(C_WHITE, curses.COLOR_WHITE, bg)
    curses.init_pair(C_YELLOW, curses.COLOR_YELLOW, bg)
    curses.init_pair(C_RED, curses.COLOR_RED, bg)
    curses.init_pair(C_GREEN, curses.COLOR_GREEN, bg)
    curses.init_pair(C_MAGENTA, curses.COLOR_MAGENTA, bg)
    curses.init_pair(C_DIM_WHITE, curses.COLOR_WHITE, bg)


def star_style(mag, spec):
    """Return (char, curses_attr) for a star based on magnitude and spectral class."""
    if mag <= 0:
        ch = '#'
    elif mag <= 1.5:
        ch = '*'
    elif mag <= 2.5:
        ch = '+'
    elif mag <= 3.5:
        ch = '.'
    else:
        ch = '.'

    if spec in ('O', 'B'):
        col = C_CYAN
    elif spec in ('A', 'F'):
        col = C_WHITE
    elif spec in ('G', 'K'):
        col = C_YELLOW
    else:  # M
        col = C_RED

    attr = curses.color_pair(col)
    if mag <= 1.5:
        attr |= curses.A_BOLD
    return ch, attr


# ─────────────────────────────────────────────────────────
#  LOCATION SELECTION SCREEN
# ─────────────────────────────────────────────────────────

def select_location(stdscr):
    """Interactive city picker. Returns (lat, lon, name)."""
    selected = 0
    manual = False

    while True:
        h, w = stdscr.getmaxyx()
        stdscr.erase()

        # Title
        title = "  \u2734 ASCII PLANETARIUM \u2734  "
        box_w = max(len(title) + 4, 40)
        bx = w // 2 - box_w // 2

        safe_addstr(stdscr, 1, bx, "\u2554" + "\u2550" * (box_w - 2) + "\u2557",
                    curses.color_pair(C_CYAN) | curses.A_BOLD)
        safe_addstr(stdscr, 2, bx, "\u2551" + title.center(box_w - 2) + "\u2551",
                    curses.color_pair(C_YELLOW) | curses.A_BOLD)
        safe_addstr(stdscr, 3, bx, "\u255a" + "\u2550" * (box_w - 2) + "\u255d",
                    curses.color_pair(C_CYAN) | curses.A_BOLD)

        safe_addstr(stdscr, 5, bx + 2, "Where are you?",
                    curses.color_pair(C_WHITE) | curses.A_BOLD)

        # City list
        for i, (name, lat, lon) in enumerate(CITIES):
            y = 7 + i
            if y >= h - 4:
                break
            marker = "\u25b6 " if i == selected else "  "
            attr = curses.color_pair(C_YELLOW) | curses.A_BOLD if i == selected else curses.color_pair(C_WHITE)
            line = f"{marker}{name:<16s} {coord_str(lat, lon)}"
            safe_addstr(stdscr, y, bx + 2, line, attr)

        manual_y = 7 + min(len(CITIES), h - 11)
        safe_addstr(stdscr, manual_y + 1, bx + 2, "M  Enter coordinates manually",
                    curses.color_pair(C_DIM_WHITE))

        safe_addstr(stdscr, h - 2, bx + 2, "\u2191\u2193 navigate   Enter select   M manual   Q quit",
                    curses.color_pair(C_DIM_BLUE))

        stdscr.refresh()

        key = stdscr.getch()
        if key == curses.KEY_UP and selected > 0:
            selected -= 1
        elif key == curses.KEY_DOWN and selected < len(CITIES) - 1:
            selected += 1
        elif key in (10, 13, curses.KEY_ENTER):
            name, lat, lon = CITIES[selected]
            return lat, lon, name
        elif key in (ord('m'), ord('M')):
            return manual_location(stdscr)
        elif key in (ord('q'), ord('Q')):
            return None, None, None


def manual_location(stdscr):
    """Prompt for manual lat/lon entry."""
    h, w = stdscr.getmaxyx()
    stdscr.erase()

    safe_addstr(stdscr, 2, 4, "Enter coordinates:", curses.color_pair(C_YELLOW) | curses.A_BOLD)
    safe_addstr(stdscr, 4, 4, "Latitude  (-90 to 90): ", curses.color_pair(C_WHITE))
    safe_addstr(stdscr, 5, 4, "Longitude (-180 to 180): ", curses.color_pair(C_WHITE))
    safe_addstr(stdscr, 7, 4, "Examples: 41.01 for Istanbul lat, 28.98 for Istanbul lon",
                curses.color_pair(C_DIM_BLUE))

    curses.echo()
    curses.curs_set(1)
    stdscr.refresh()

    try:
        stdscr.move(4, 27)
        lat_s = stdscr.getstr(4, 27, 12).decode().strip()
        stdscr.move(5, 29)
        lon_s = stdscr.getstr(5, 29, 12).decode().strip()
        lat = float(lat_s)
        lon = float(lon_s)
        lat = max(-90, min(90, lat))
        lon = max(-180, min(180, lon))
    except (ValueError, curses.error):
        lat, lon = 51.51, -0.13  # Default London
    finally:
        curses.noecho()
        try:
            curses.curs_set(0)
        except curses.error:
            pass

    return lat, lon, f"Custom ({lat:.1f}, {lon:.1f})"


# ─────────────────────────────────────────────────────────
#  HELP SCREEN
# ─────────────────────────────────────────────────────────

def show_help(stdscr):
    """Display help overlay."""
    h, w = stdscr.getmaxyx()
    lines = [
        "\u2554\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2557",
        "\u2551          CONTROLS                     \u2551",
        "\u2560\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2563",
        "\u2551  \u2190 \u2192 \u2191 \u2193    Pan the sky              \u2551",
        "\u2551  + / -       Zoom in / out             \u2551",
        "\u2551  c           Toggle constellation lines \u2551",
        "\u2551  n           Toggle star names          \u2551",
        "\u2551  g           Toggle grid                \u2551",
        "\u2551  t           Cycle time speed           \u2551",
        "\u2551  r           Reset to real time         \u2551",
        "\u2551  l           Change location            \u2551",
        "\u2551  h           This help                  \u2551",
        "\u2551  q           Quit                       \u2551",
        "\u2551                                        \u2551",
        "\u2551  Star brightness:  # bright  * medium  \u2551",
        "\u2551                    + dim     . faint   \u2551",
        "\u2551  Star colors: cyan=hot  white  yellow  \u2551",
        "\u2551               red=cool                 \u2551",
        "\u2551                                        \u2551",
        "\u255a\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u255d",
    ]
    bx = w // 2 - 21
    by = h // 2 - len(lines) // 2
    for i, line in enumerate(lines):
        safe_addstr(stdscr, by + i, bx, line, curses.color_pair(C_CYAN))
    safe_addstr(stdscr, by + len(lines), bx + 8, "Press any key to close",
                curses.color_pair(C_DIM_WHITE))
    stdscr.refresh()
    stdscr.nodelay(False)
    stdscr.getch()
    stdscr.nodelay(True)


# ─────────────────────────────────────────────────────────
#  MAIN PLANETARIUM
# ─────────────────────────────────────────────────────────

def main(stdscr):
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    stdscr.nodelay(False)
    init_colors()

    # ── Location selection ──
    lat, lon, loc_name = select_location(stdscr)
    if lat is None:
        return

    # ── Build star name → index lookup ──
    star_idx = {}
    for i, (name, *_) in enumerate(STARS):
        star_idx[name] = i

    # ── View state ──
    center_az = 180.0   # Start facing south
    center_alt = 45.0   # Looking ~halfway up
    fov = DEFAULT_FOV

    show_lines = True
    show_names = True
    show_grid = False

    time_speeds = [1, 100, 1000, 10000, 100000]
    time_speed_idx = 0
    time_offset = 0.0   # Seconds offset from real time
    last_frame = time.time()

    stdscr.nodelay(True)
    stdscr.timeout(80)  # ~12 fps

    while True:
        now_real = time.time()
        dt = now_real - last_frame
        last_frame = now_real

        # Apply time warp
        speed = time_speeds[time_speed_idx]
        if speed > 1:
            time_offset += dt * (speed - 1)

        # Current simulated UTC time
        now_utc = datetime.now(timezone.utc) + timedelta(seconds=time_offset)

        h, w = stdscr.getmaxyx()
        sky_h = h - STATUS_ROWS

        if h < 12 or w < 50:
            stdscr.erase()
            safe_addstr(stdscr, h // 2, 2, "Terminal too small. Resize to at least 50x12.",
                        curses.color_pair(C_RED))
            stdscr.refresh()
            key = stdscr.getch()
            if key in (ord('q'), ord('Q')):
                break
            continue

        # ── Compute celestial positions ──
        jd = julian_date(now_utc)
        gmst = gmst_degrees(jd)
        lst = (gmst + lon) % 360

        # Stars
        star_altaz = []
        for name, ra, dec, mag, spec in STARS:
            alt, az = to_altaz(ra, dec, lat, lst)
            star_altaz.append((name, alt, az, mag, spec))

        # Sun and Moon
        s_ra, s_dec = sun_position(jd)
        sun_alt, sun_az = to_altaz(s_ra, s_dec, lat, lst)
        m_ra, m_dec = moon_position(jd)
        moon_alt, moon_az = to_altaz(m_ra, m_dec, lat, lst)

        # ── Render ──
        stdscr.erase()

        # 1. Grid
        if show_grid:
            grid_attr = curses.color_pair(C_DIM_BLUE)
            for alt_line in range(0, 91, 30):
                for az_step in range(0, 360, 2):
                    pos = stereo_project(alt_line, az_step, center_alt, center_az, fov, w, sky_h)
                    if pos:
                        safe_addstr(stdscr, pos[1], pos[0], '\u00b7', grid_attr)
            for az_line in range(0, 360, 45):
                for alt_step in range(0, 91, 3):
                    pos = stereo_project(alt_step, az_line, center_alt, center_az, fov, w, sky_h)
                    if pos:
                        safe_addstr(stdscr, pos[1], pos[0], '\u00b7', grid_attr)

        # 2. Horizon line
        horizon_attr = curses.color_pair(C_GREEN)
        for az_step in range(0, 360, 1):
            pos = stereo_project(0, az_step, center_alt, center_az, fov, w, sky_h)
            if pos:
                safe_addstr(stdscr, pos[1], pos[0], '\u2500', horizon_attr)

        # 3. Cardinal direction labels on the horizon
        cardinals = [("N", 0), ("NE", 45), ("E", 90), ("SE", 135),
                     ("S", 180), ("SW", 225), ("W", 270), ("NW", 315)]
        for label, az_val in cardinals:
            pos = stereo_project(0, az_val, center_alt, center_az, fov, w, sky_h)
            if pos:
                lx = pos[0] - len(label) // 2
                safe_addstr(stdscr, pos[1], lx, label,
                            curses.color_pair(C_GREEN) | curses.A_BOLD)

        # 4. Constellation lines
        if show_lines:
            line_attr = curses.color_pair(C_DIM_BLUE)
            const_centroids = {}  # constellation_name → list of (sx, sy)

            for const_name, segments in CONSTELLATIONS.items():
                visible_points = []
                for name_a, name_b in segments:
                    ia = star_idx.get(name_a)
                    ib = star_idx.get(name_b)
                    if ia is None or ib is None:
                        continue
                    _, alt_a, az_a, _, _ = star_altaz[ia]
                    _, alt_b, az_b, _, _ = star_altaz[ib]
                    if alt_a < -2 or alt_b < -2:
                        continue
                    pa = stereo_project(alt_a, az_a, center_alt, center_az, fov, w, sky_h)
                    pb = stereo_project(alt_b, az_b, center_alt, center_az, fov, w, sky_h)
                    if pa and pb:
                        visible_points.append(pa)
                        visible_points.append(pb)
                        for px, py in bresenham(pa[0], pa[1], pb[0], pb[1]):
                            if 0 <= py < sky_h and 0 <= px < w:
                                safe_addstr(stdscr, py, px, '\u00b7', line_attr)

                if visible_points:
                    cx = sum(p[0] for p in visible_points) // len(visible_points)
                    cy = sum(p[1] for p in visible_points) // len(visible_points)
                    const_centroids[const_name] = (cx, cy)

            # Draw constellation names at centroids
            if show_names:
                for cname, (cx, cy) in const_centroids.items():
                    lbl = cname
                    lx = cx - len(lbl) // 2
                    if 0 <= cy - 1 < sky_h:
                        safe_addstr(stdscr, cy - 1, lx, lbl,
                                    curses.color_pair(C_MAGENTA))

        # 5. Stars
        for name, alt, az, mag, spec in star_altaz:
            if alt < -2:
                continue
            pos = stereo_project(alt, az, center_alt, center_az, fov, w, sky_h)
            if pos:
                ch, attr = star_style(mag, spec)
                # Dim stars below horizon
                if alt < 0:
                    attr = curses.color_pair(C_DIM_BLUE)
                    ch = '.'
                safe_addstr(stdscr, pos[1], pos[0], ch, attr)
                # Star name label
                if show_names and mag <= 1.5 and alt > 0:
                    lbl_x = pos[0] + 2
                    if lbl_x + len(name) < w and 0 <= pos[1] < sky_h:
                        safe_addstr(stdscr, pos[1], lbl_x, name,
                                    curses.color_pair(C_DIM_WHITE))

        # 6. Sun
        sun_pos_scr = stereo_project(sun_alt, sun_az, center_alt, center_az, fov, w, sky_h)
        if sun_pos_scr:
            if sun_alt > 0:
                safe_addstr(stdscr, sun_pos_scr[1], sun_pos_scr[0], '@',
                            curses.color_pair(C_YELLOW) | curses.A_BOLD)
                if show_names and sun_pos_scr[0] + 6 < w:
                    safe_addstr(stdscr, sun_pos_scr[1], sun_pos_scr[0] + 2, "Sun",
                                curses.color_pair(C_YELLOW))
            else:
                safe_addstr(stdscr, sun_pos_scr[1], sun_pos_scr[0], 'o',
                            curses.color_pair(C_YELLOW))

        # 7. Moon
        moon_pos_scr = stereo_project(moon_alt, moon_az, center_alt, center_az, fov, w, sky_h)
        if moon_pos_scr:
            if moon_alt > 0:
                safe_addstr(stdscr, moon_pos_scr[1], moon_pos_scr[0], 'O',
                            curses.color_pair(C_WHITE) | curses.A_BOLD)
                if show_names and moon_pos_scr[0] + 7 < w:
                    safe_addstr(stdscr, moon_pos_scr[1], moon_pos_scr[0] + 2, "Moon",
                                curses.color_pair(C_DIM_WHITE))
            else:
                safe_addstr(stdscr, moon_pos_scr[1], moon_pos_scr[0], 'o',
                            curses.color_pair(C_DIM_WHITE))

        # 8. Zenith marker
        zen_pos = stereo_project(90, 0, center_alt, center_az, fov, w, sky_h)
        if zen_pos:
            safe_addstr(stdscr, zen_pos[1], zen_pos[0], '+',
                        curses.color_pair(C_GREEN))
            if show_names:
                safe_addstr(stdscr, zen_pos[1], zen_pos[0] + 1, " Zenith",
                            curses.color_pair(C_GREEN))

        # ── Status bar ──
        bar_y = h - 2

        # Sky condition
        if sun_alt > 0:
            sky_str = "Daytime"
            sky_attr = curses.color_pair(C_YELLOW)
        elif sun_alt > -6:
            sky_str = "Twilight"
            sky_attr = curses.color_pair(C_YELLOW)
        elif sun_alt > -18:
            sky_str = "Dusk"
            sky_attr = curses.color_pair(C_DIM_WHITE)
        else:
            sky_str = "Night"
            sky_attr = curses.color_pair(C_CYAN)

        # Time string
        local_offset = datetime.now().astimezone().utcoffset()
        now_local = now_utc + local_offset
        time_str = now_local.strftime("%Y-%m-%d %H:%M")
        utc_h = int(local_offset.total_seconds() // 3600)
        utc_sign = "+" if utc_h >= 0 else ""
        time_str += f" UTC{utc_sign}{utc_h}"

        speed_str = ""
        if speed > 1:
            speed_str = f" x{speed}"

        line1 = (f" {loc_name} {coord_str(lat, lon)}"
                 f" \u2502 {time_str}{speed_str}"
                 f" \u2502 Az {center_az:.0f}\u00b0 {az_label(center_az)}"
                 f" Alt {center_alt:.0f}\u00b0"
                 f" FOV {fov}\u00b0"
                 f" \u2502 {sky_str}")

        line2 = " \u2190\u2192\u2191\u2193:pan  +/-:zoom  C:lines  N:names  G:grid  T:time  R:reset  L:loc  H:help  Q:quit"

        # Dark background for status bar
        safe_addstr(stdscr, bar_y, 0, " " * w, curses.color_pair(C_DIM_BLUE) | curses.A_REVERSE)
        safe_addstr(stdscr, bar_y + 1, 0, " " * w, curses.color_pair(C_DIM_BLUE) | curses.A_REVERSE)
        safe_addstr(stdscr, bar_y, 0, line1[:w],
                    curses.color_pair(C_DIM_BLUE) | curses.A_REVERSE)
        safe_addstr(stdscr, bar_y + 1, 0, line2[:w],
                    curses.color_pair(C_DIM_BLUE) | curses.A_REVERSE)

        stdscr.refresh()

        # ── Input handling ──
        key = stdscr.getch()
        pan = max(2, fov // 15)  # Pan speed proportional to FOV

        if key == ord('q') or key == ord('Q'):
            break
        elif key == curses.KEY_LEFT:
            center_az = (center_az - pan) % 360
        elif key == curses.KEY_RIGHT:
            center_az = (center_az + pan) % 360
        elif key == curses.KEY_UP:
            center_alt = min(90, center_alt + pan)
        elif key == curses.KEY_DOWN:
            center_alt = max(0, center_alt - pan)
        elif key == ord('+') or key == ord('='):
            fov = max(MIN_FOV, fov - 10)
        elif key == ord('-') or key == ord('_'):
            fov = min(MAX_FOV, fov + 10)
        elif key == ord('c') or key == ord('C'):
            show_lines = not show_lines
        elif key == ord('n') or key == ord('N'):
            show_names = not show_names
        elif key == ord('g') or key == ord('G'):
            show_grid = not show_grid
        elif key == ord('t') or key == ord('T'):
            time_speed_idx = (time_speed_idx + 1) % len(time_speeds)
        elif key == ord('r') or key == ord('R'):
            time_offset = 0.0
            time_speed_idx = 0
        elif key == ord('h') or key == ord('H'):
            show_help(stdscr)
        elif key == ord('l') or key == ord('L'):
            stdscr.nodelay(False)
            new_lat, new_lon, new_name = select_location(stdscr)
            if new_lat is not None:
                lat, lon, loc_name = new_lat, new_lon, new_name
            stdscr.nodelay(True)
            stdscr.timeout(80)
        elif key == curses.KEY_RESIZE:
            pass  # Will pick up new dimensions next iteration


if __name__ == "__main__":
    curses.wrapper(main)
