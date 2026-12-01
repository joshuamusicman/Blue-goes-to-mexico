import pygame
import sys
import math
import random
import asyncio
import os
import json
import time


# ---------------------------------------------------------
# 1. PATHS, DPI & SAFE AUDIO INITIALIZATION
# ---------------------------------------------------------
def resource_path(relative_path):
    """Get absolute path to resource, works for dev, any CWD, and PyInstaller."""
    if hasattr(sys, "_MEIPASS"):
        p = os.path.join(sys._MEIPASS, relative_path)
        if os.path.exists(p):
            return p
    script_dir = os.path.dirname(os.path.abspath(__file__))
    p_script = os.path.join(script_dir, relative_path)
    if os.path.exists(p_script):
        return p_script
    return os.path.join(os.path.abspath("."), relative_path)


def get_save_path(filename):
    """Ensure writable persistent save path even when packaged as EXE."""
    base_dir = (
        os.path.dirname(sys.executable)
        if getattr(sys, "frozen", False)
        else os.path.dirname(os.path.abspath(__file__))
    )
    return os.path.join(base_dir, filename)


try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

pygame.init()

HAS_AUDIO = False
for driver in (None, "wasapi", "directsound", "winmm", "pulseaudio", "alsa"):
    try:
        if driver is not None:
            os.environ["SDL_AUDIODRIVER"] = driver
        pygame.mixer.quit()
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
        pygame.mixer.set_num_channels(16)
        HAS_AUDIO = True
        break
    except Exception:
        continue

if not HAS_AUDIO:
    try:
        pygame.mixer.init()
        HAS_AUDIO = True
    except Exception:
        HAS_AUDIO = False


# ---------------------------------------------------------
# 2. DISPLAY & COLOR PALETTE
# ---------------------------------------------------------
info = pygame.display.Info()
desktop_w = info.current_w if info.current_w > 0 else 1280
desktop_h = info.current_h if info.current_h > 0 else 720

RESOLUTIONS = [
    (
        f"Windowed ({min(1280, desktop_w)} x {min(720, max(600, desktop_h - 80))})",
        (min(1280, desktop_w), min(720, max(600, desktop_h - 80))),
        False,
    ),
    (f"Fullscreen ({desktop_w} x {desktop_h})", (desktop_w, desktop_h), True),
]

SCREEN_W, SCREEN_H = RESOLUTIONS[0][1]
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
game_canvas = pygame.Surface((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Red Box Run: Border Crossing")

for ext in ("png", "ico", "bmp"):
    icon_path = resource_path(f"ICON.{ext}")
    if os.path.exists(icon_path):
        try:
            pygame.display.set_icon(pygame.image.load(icon_path))
            break
        except Exception:
            pass

clock = pygame.time.Clock()

# Colors
BG_COLOR = (14, 15, 22)
BLUE_COLOR = (60, 148, 250)
RED_COLOR = (225, 48, 52)
STATIC_RED_COLOR = (148, 26, 34)
STATIC_RED_EDGE = (238, 92, 96)
MOVING_RED_COLOR = (226, 44, 48)
MOVING_RED_EDGE = (255, 148, 148)
FIRE_RED_COLOR = (255, 95, 20)
FIRE_RED_EDGE = (255, 235, 95)
CHILL_RED_COLOR = (165, 58, 98)
CHILL_RED_EDGE = (120, 228, 255)
FREEZE_EDGE = (150, 240, 255)
ORANGE_COLOR = (255, 145, 30)
GOLD_COLOR = (255, 215, 70)
CHEESE_COLOR = (255, 206, 48)
CHEESE_DARK = (218, 148, 18)
EMERALD_COLOR = (45, 225, 125)
GREEN_SAUCE_COLOR = (92, 224, 66)
RED_SAUCE_COLOR = (242, 54, 48)
PATH_COLOR = (75, 195, 255)
PATH_GLOW_COLOR = (195, 238, 255)
UI_BG_COLOR = (20, 24, 32)
UI_BORDER_COLOR = (140, 155, 180)
SLIDER_FILL_COLOR = (70, 150, 245)

# Desert / Cutscene palette
SKY_TOP = (28, 24, 58)
SKY_BOTTOM = (210, 105, 65)
SAND_COLOR = (215, 170, 105)
SAND_DARK = (180, 132, 74)
CACTUS_GREEN = (48, 145, 78)
CACTUS_DARK = (32, 102, 54)
MEXICO_GREEN = (0, 148, 72)
MEXICO_WHITE = (245, 245, 248)
MEXICO_RED = (210, 38, 48)

# 5 Rich Mexican Arena Themes across the 20 levels
MEXICAN_THEMES = [
    {
        "name": "Sonora Desert",
        "floor": (78, 58, 40),
        "tile": (92, 68, 46),
        "road_outer": (118, 86, 54),
        "road_inner": (168, 130, 86),
        "road_dash": (132, 96, 58),
        "border": (175, 128, 72),
        "wildlife": "roadrunner",
    },
    {
        "name": "Red Rock Canyon",
        "floor": (76, 44, 38),
        "tile": (92, 54, 45),
        "road_outer": (112, 72, 52),
        "road_inner": (162, 114, 82),
        "road_dash": (124, 82, 58),
        "border": (188, 108, 76),
        "wildlife": "hawk",
    },
    {
        "name": "Pueblo Cobblestone",
        "floor": (64, 54, 52),
        "tile": (80, 68, 64),
        "road_outer": (114, 92, 68),
        "road_inner": (164, 138, 104),
        "road_dash": (128, 104, 78),
        "border": (198, 152, 92),
        "wildlife": "butterfly",
    },
    {
        "name": "Mayan Ruins",
        "floor": (50, 58, 50),
        "tile": (64, 74, 62),
        "road_outer": (106, 92, 66),
        "road_inner": (152, 136, 98),
        "road_dash": (116, 102, 72),
        "border": (150, 158, 118),
        "wildlife": "iguana",
    },
    {
        "name": "Fiesta Night Plaza",
        "floor": (34, 32, 54),
        "tile": (46, 44, 70),
        "road_outer": (98, 78, 58),
        "road_inner": (146, 118, 86),
        "road_dash": (114, 90, 64),
        "border": GOLD_COLOR,
        "wildlife": "firefly",
    },
]


def get_level_theme(lvl_idx):
    return MEXICAN_THEMES[min(len(MEXICAN_THEMES) - 1, lvl_idx // 4)]


# ---------------------------------------------------------
# 3. FONTS & PERSISTENT SAVE (INITIALS + TOP 3 + SPEEDRUN)
# ---------------------------------------------------------
def init_fonts(scale=1.0):
    global font_tiny, font_small, font_btn, font_dialogue, font_large, font_title
    font_tiny = pygame.font.SysFont("arial", max(10, int(13 * scale)), bold=True)
    font_small = pygame.font.SysFont("arial", max(12, int(16 * scale)), bold=True)
    font_btn = pygame.font.SysFont("arial", max(13, int(18 * scale)), bold=True)
    font_dialogue = pygame.font.SysFont("arial", max(15, int(22 * scale)), bold=True)
    font_large = pygame.font.SysFont("arial", max(24, int(44 * scale)), bold=True)
    font_title = pygame.font.SysFont("arial", max(28, int(54 * scale)), bold=True)


init_fonts()

SAVE_FILE = get_save_path("red_box_mexico_save.json")
save_data = {
    "unlocked_level": 1,
    "best_speedrun_time": None,
    "best_speedrun_attempts": None,
    "completed": False,
    "level_scores": {str(i): [] for i in range(1, 21)},
}


def load_save():
    global save_data
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                data = json.load(f)
                save_data["unlocked_level"] = max(1, min(20, int(data.get("unlocked_level", 1))))
                save_data["best_speedrun_time"] = data.get("best_speedrun_time", data.get("best_campaign_time", None))
                save_data["best_speedrun_attempts"] = data.get("best_speedrun_attempts", None)
                save_data["completed"] = bool(data.get("completed", False))
                raw_scores = data.get("level_scores", {})
                scores = {}
                for i in range(1, 21):
                    vals = raw_scores.get(str(i), [])
                    cleaned = []
                    for item in vals:
                        if isinstance(item, dict):
                            cleaned.append(
                                {
                                    "initials": str(item.get("initials", "AAA"))[:3].upper(),
                                    "score": int(item.get("score", 0)),
                                }
                            )
                        elif isinstance(item, (int, float)):
                            cleaned.append({"initials": "AAA", "score": int(item)})
                    cleaned.sort(key=lambda x: x["score"], reverse=True)
                    scores[str(i)] = cleaned[:3]
                save_data["level_scores"] = scores
        except Exception:
            pass


def write_save():
    try:
        with open(SAVE_FILE, "w") as f:
            json.dump(save_data, f, indent=2)
    except Exception:
        pass


def qualifies_top3(lvl_num, score):
    lst = save_data["level_scores"].get(str(lvl_num), [])
    if len(lst) < 3:
        return True
    return score > lst[-1]["score"]


def save_level_highscore(lvl_num, initials, score):
    key = str(lvl_num)
    lst = save_data["level_scores"].get(key, [])
    tag = (initials.strip() or "AAA")[:3].upper()
    lst.append({"initials": tag, "score": int(score)})
    lst.sort(key=lambda x: x["score"], reverse=True)
    save_data["level_scores"][key] = lst[:3]
    write_save()


load_save()


# ---------------------------------------------------------
# 4. PROCEDURAL AUDIO SYNTHESIS & ROBUST MUSIC LOADER
# ---------------------------------------------------------
music_volume = 0.40
sfx_volume = 0.60
music_fallback_channel = None
music_fallback_sound = None


def _make_sound(samples_mono):
    if not HAS_NUMPY or not HAS_AUDIO:
        return None
    try:
        audio = np.clip(samples_mono * 28000, -32767, 32767).astype(np.int16)
        stereo = np.column_stack((audio, audio))
        return pygame.sndarray.make_sound(stereo)
    except Exception:
        return None


def synth_hit():
    if not HAS_NUMPY:
        return None
    sr, dur = 44100, 0.22
    t = np.linspace(0, dur, int(sr * dur), False)
    freq = np.linspace(220, 45, len(t))
    wave = (np.sin(2 * np.pi * freq * t) * 0.7 + np.random.uniform(-0.4, 0.4, len(t))) * np.exp(-t * 14)
    return _make_sound(wave)


def synth_win():
    if not HAS_NUMPY:
        return None
    sr, dur = 44100, 0.36
    t = np.linspace(0, dur, int(sr * dur), False)
    notes = np.where(t < 0.12, 523.25, np.where(t < 0.24, 659.25, 783.99))
    wave = np.sin(2 * np.pi * notes * t) * np.exp(-t * 4.5) * 0.65
    return _make_sound(wave)


def synth_start():
    if not HAS_NUMPY:
        return None
    sr, dur = 44100, 0.16
    t = np.linspace(0, dur, int(sr * dur), False)
    freq = np.linspace(320, 640, len(t))
    wave = np.sin(2 * np.pi * freq * t) * np.exp(-t * 10) * 0.55
    return _make_sound(wave)


def synth_blip():
    if not HAS_NUMPY:
        return None
    sr, dur = 44100, 0.06
    t = np.linspace(0, dur, int(sr * dur), False)
    wave = np.sin(2 * np.pi * 460 * t) * np.exp(-t * 30) * 0.4
    return _make_sound(wave)


def synth_pickup():
    if not HAS_NUMPY:
        return None
    sr, dur = 44100, 0.18
    t = np.linspace(0, dur, int(sr * dur), False)
    freq = np.linspace(680, 1320, len(t))
    wave = np.sin(2 * np.pi * freq * t) * np.exp(-t * 12) * 0.55
    return _make_sound(wave)


def synth_powerup_use():
    if not HAS_NUMPY:
        return None
    sr, dur = 44100, 0.25
    t = np.linspace(0, dur, int(sr * dur), False)
    freq = np.linspace(880, 320, len(t))
    wave = np.sin(2 * np.pi * freq * t) * np.exp(-t * 8) * 0.6
    return _make_sound(wave)


def synth_ambush():
    if not HAS_NUMPY:
        return None
    sr, dur = 44100, 0.34
    t = np.linspace(0, dur, int(sr * dur), False)
    freq = np.where(t < 0.16, 280.0, 420.0)
    wave = (np.sin(2 * np.pi * freq * t) * 0.7 + np.random.uniform(-0.25, 0.25, len(t))) * np.exp(-t * 5.0)
    return _make_sound(wave)


def synth_transform():
    if not HAS_NUMPY:
        return None
    sr, dur = 44100, 0.75
    t = np.linspace(0, dur, int(sr * dur), False)
    freq = np.linspace(140, 720, len(t))
    wave = (np.sin(2 * np.pi * freq * t) * 0.7 + np.sin(2 * np.pi * 24 * t) * 0.25) * (t / dur) * 0.7
    return _make_sound(wave)


def synth_fanfare():
    if not HAS_NUMPY:
        return None
    sr, dur = 44100, 0.90
    t = np.linspace(0, dur, int(sr * dur), False)
    freq = np.where(
        t < 0.18,
        523.25,
        np.where(t < 0.36, 659.25, np.where(t < 0.54, 783.99, 1046.50)),
    )
    wave = np.sin(2 * np.pi * freq * t) * np.exp(-t * 1.8) * 0.65
    return _make_sound(wave)


snd_hit = synth_hit()
snd_win = synth_win()
snd_start = synth_start()
snd_blip = synth_blip()
snd_pickup = synth_pickup()
snd_powerup = synth_powerup_use()
snd_ambush = synth_ambush()
snd_transform = synth_transform()
snd_fanfare = synth_fanfare()


def play_sfx(sound):
    if HAS_AUDIO and sound:
        try:
            sound.set_volume(sfx_volume)
            ch = pygame.mixer.find_channel(True)
            if ch:
                ch.play(sound)
        except Exception:
            pass


def set_music_volume(vol):
    global music_volume
    music_volume = max(0.0, min(1.0, vol))
    if not HAS_AUDIO:
        return
    try:
        pygame.mixer.music.set_volume(music_volume)
    except Exception:
        pass
    if music_fallback_channel:
        try:
            music_fallback_channel.set_volume(music_volume)
        except Exception:
            pass


MUSIC_TRACKS = [
    ("Red Vs Blue", "Red_Vs_Blue"),
    ("Defense", "Defense_Remix"),
    ("Let It Go", "Let_It_Go_Remix"),
]
MUSIC_MODES = ["RANDOM", "Red Vs Blue", "Defense", "Let It Go"]
music_mode_idx = 0
current_track_name = ""


def _play_track_stem(stem, loop_forever=True):
    global music_fallback_channel, music_fallback_sound
    if not HAS_AUDIO:
        return False
    if music_fallback_channel:
        try:
            music_fallback_channel.stop()
        except Exception:
            pass
        music_fallback_channel = None
    candidates = [
        resource_path(f"{stem}.ogg"),
        resource_path(f"{stem}.mp3"),
    ]
    loops = -1 if loop_forever else 0
    for path in candidates:
        if os.path.exists(path):
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(music_volume)
                pygame.mixer.music.play(loops)
                return True
            except Exception:
                try:
                    music_fallback_sound = pygame.mixer.Sound(path)
                    music_fallback_sound.set_volume(music_volume)
                    music_fallback_channel = pygame.mixer.Channel(0)
                    music_fallback_channel.play(music_fallback_sound, loops=loops)
                    return True
                except Exception:
                    continue
    return False


def load_and_play_music(avoid_repeat=False):
    global current_track_name
    if not HAS_AUDIO:
        return
    mode = MUSIC_MODES[music_mode_idx]
    if mode == "RANDOM":
        pool = [t for t in MUSIC_TRACKS if (not avoid_repeat or t[0] != current_track_name)]
        if not pool:
            pool = list(MUSIC_TRACKS)
        chosen_name, chosen_stem = random.choice(pool)
        current_track_name = chosen_name
        _play_track_stem(chosen_stem, loop_forever=False)
    else:
        for name, stem in MUSIC_TRACKS:
            if name == mode:
                current_track_name = name
                _play_track_stem(stem, loop_forever=True)
                return


def cycle_music_mode():
    global music_mode_idx
    music_mode_idx = (music_mode_idx + 1) % len(MUSIC_MODES)
    load_and_play_music(avoid_repeat=False)


def update_music_randomizer():
    if not HAS_AUDIO or MUSIC_MODES[music_mode_idx] != "RANDOM":
        return
    try:
        busy = pygame.mixer.music.get_busy()
    except Exception:
        busy = False
    if music_fallback_channel:
        try:
            busy = busy or music_fallback_channel.get_busy()
        except Exception:
            pass
    if not busy:
        load_and_play_music(avoid_repeat=True)


# ---------------------------------------------------------
# 5. DETAILED MEXICAN WORLD PROPS, WILDLIFE & DIRT ROADS
# ---------------------------------------------------------
bg_ambient_particles = []


def init_bg_particles():
    global bg_ambient_particles
    bg_ambient_particles = [
        {
            "x": random.randint(0, SCREEN_W),
            "y": random.randint(0, SCREEN_H),
            "speed": random.uniform(0.2, 0.6),
            "radius": random.uniform(1.2, 2.5),
            "alpha": random.randint(35, 95),
        }
        for _ in range(38)
    ]


def draw_styled_background(canvas):
    canvas.fill(BG_COLOR)
    for p in bg_ambient_particles:
        p["y"] -= p["speed"]
        if p["y"] < -10:
            p["y"] = SCREEN_H + 10
            p["x"] = random.randint(0, SCREEN_W)
        r = max(1, int(p["radius"]))
        surf = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (185, 135, 90, p["alpha"]), (r + 1, r + 1), r)
        canvas.blit(surf, (int(p["x"]), int(p["y"])))


def draw_text_shadow(surface, font, text, color, pos_center, shadow_color=(0, 0, 0)):
    shadow_surf = font.render(text, True, shadow_color)
    text_surf = font.render(text, True, color)
    surface.blit(shadow_surf, shadow_surf.get_rect(center=(pos_center[0] + 2, pos_center[1] + 2)))
    surface.blit(text_surf, text_surf.get_rect(center=pos_center))


def render_wrapped_text(surface, font, text, color, box_rect, start_y, max_width):
    words = text.split(" ")
    lines = []
    current_line = ""
    for word in words:
        test_line = current_line + (" " if current_line else "") + word
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
    if current_line:
        lines.append(current_line)

    line_height = font.get_linesize() + 2
    for idx, line in enumerate(lines):
        line_surf = font.render(line, True, color)
        surface.blit(line_surf, (box_rect.x + 24, start_y + idx * line_height))


def draw_dashed_line(surface, color, p1, p2, dash_len=10, gap_len=8, width=2):
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    while pos < dist:
        end_pos = min(pos + dash_len, dist)
        sx, sy = x1 + ux * pos, y1 + uy * pos
        ex, ey = x1 + ux * end_pos, y1 + uy * end_pos
        pygame.draw.line(surface, color, (int(sx), int(sy)), (int(ex), int(ey)), width)
        pos += dash_len + gap_len


def draw_arrow_head(surface, color, center, angle, size=7):
    cx, cy = center
    tip = (cx + math.cos(angle) * size, cy + math.sin(angle) * size)
    left = (cx + math.cos(angle + 2.45) * size, cy + math.sin(angle + 2.45) * size)
    right = (cx + math.cos(angle - 2.45) * size, cy + math.sin(angle - 2.45) * size)
    pygame.draw.polygon(surface, color, [tip, left, right])


def draw_mini_cactus(canvas, x, y, s=1.0, flower=False):
    w = max(4, int(7 * s))
    h = max(12, int(24 * s))
    pygame.draw.rect(canvas, CACTUS_GREEN, (x - w // 2, y - h, w, h), border_radius=3)
    pygame.draw.rect(canvas, CACTUS_GREEN, (x - int(11 * s), y - int(15 * s), int(8 * s), int(4 * s)), border_radius=2)
    pygame.draw.rect(canvas, CACTUS_GREEN, (x - int(11 * s), y - int(22 * s), int(4 * s), int(9 * s)), border_radius=2)
    pygame.draw.rect(canvas, CACTUS_GREEN, (x + int(3 * s), y - int(12 * s), int(8 * s), int(4 * s)), border_radius=2)
    pygame.draw.rect(canvas, CACTUS_GREEN, (x + int(7 * s), y - int(19 * s), int(4 * s), int(9 * s)), border_radius=2)
    if flower:
        pygame.draw.circle(canvas, (255, 110, 165), (x, y - h), max(2, int(3 * s)))


def draw_mini_palm(canvas, x, y, s=1.0, frame=0):
    sway = math.sin(frame * 0.05 + x * 0.03) * 2.5 * s
    top_x = int(x + sway)
    top_y = int(y - 26 * s)
    pygame.draw.line(canvas, (118, 78, 46), (x, y), (top_x, top_y), max(3, int(5 * s)))
    for ang in (-2.5, -1.9, -1.2, -0.5, 0.1, 0.6):
        fx = top_x + int(math.cos(ang) * 16 * s)
        fy = top_y + int(math.sin(ang) * 11 * s)
        pygame.draw.line(canvas, (46, 138, 66), (top_x, top_y), (fx, fy), max(2, int(3 * s)))


def draw_agave(canvas, x, y, s=1.0):
    for ang in (-2.4, -2.0, -1.57, -1.14, -0.74):
        lx = x + int(math.cos(ang) * 14 * s)
        ly = y + int(math.sin(ang) * 14 * s)
        pygame.draw.polygon(canvas, (56, 132, 92), [(x - 2, y), (x + 2, y), (lx, ly)])


def draw_clay_pot(canvas, x, y, s=1.0):
    r = max(5, int(8 * s))
    pygame.draw.circle(canvas, (186, 92, 54), (x, y), r)
    pygame.draw.rect(canvas, (158, 72, 40), (x - r // 2 - 1, y - r - 2, r + 2, 4), border_radius=2)


def draw_wildlife(canvas, wrect, kind, frame, fs, lvl_idx):
    """Draw animated Mexican wildlife (roadrunners, hawks, butterflies, iguanas, fireflies)."""
    if kind == "roadrunner":
        # Scurrying desert roadrunner + drifting tumbleweed
        rx = wrect.left + int(((frame * 1.4 + lvl_idx * 90) % (wrect.width - 40)) + 20)
        ry = wrect.top + int(wrect.height * (0.14 if lvl_idx % 2 == 0 else 0.86))
        bob = int(math.sin(frame * 0.5) * 2)
        pygame.draw.ellipse(canvas, (150, 125, 95), (rx - 8, ry - 4 + bob, 14, 8))
        pygame.draw.line(canvas, (125, 100, 74), (rx - 8, ry + bob), (rx - 17, ry - 4 + bob), 2)  # tail
        pygame.draw.circle(canvas, (175, 145, 110), (rx + 7, ry - 5 + bob), 4)
        pygame.draw.line(canvas, GOLD_COLOR, (rx + 10, ry - 5 + bob), (rx + 15, ry - 4 + bob), 2)  # beak
        # Tumbleweed
        tx = wrect.right - int(((frame * 0.9 + lvl_idx * 130) % (wrect.width - 30)) + 15)
        ty = wrect.top + int(wrect.height * 0.78 + abs(math.sin(frame * 0.08)) * -8)
        pygame.draw.circle(canvas, (132, 98, 56), (tx, ty), max(5, int(7 * fs)), width=2)

    elif kind == "hawk":
        # Soaring canyon hawks circling overhead
        for i in range(2):
            ang = frame * 0.018 + i * 3.1 + lvl_idx
            hx = wrect.centerx + int(math.cos(ang) * wrect.width * 0.30)
            hy = wrect.centery + int(math.sin(ang) * wrect.height * 0.28)
            flap = int(math.sin(frame * 0.22 + i) * 5)
            pygame.draw.line(canvas, (52, 34, 28), (hx - 12, hy + flap), (hx, hy), 2)
            pygame.draw.line(canvas, (52, 34, 28), (hx, hy), (hx + 12, hy + flap), 2)

    elif kind == "butterfly":
        # Fluttering orange-gold Monarch butterflies
        for i in range(4):
            bx = wrect.left + int(((frame * (0.7 + 0.2 * i) + i * 170) % (wrect.width - 40)) + 20)
            by = wrect.top + int((0.18 + 0.21 * i) * wrect.height + math.sin(frame * 0.12 + i * 2) * 14)
            wing = max(2, int(abs(math.sin(frame * 0.35 + i)) * 6 * fs))
            pygame.draw.ellipse(canvas, (255, 138, 28), (bx - wing, by - 4, wing, 8))
            pygame.draw.ellipse(canvas, (255, 138, 28), (bx, by - 4, wing, 8))
            pygame.draw.line(canvas, (30, 22, 18), (bx, by - 4), (bx, by + 4), 1)

    elif kind == "iguana":
        # Green Mayan iguanas sunning & wagging tails
        for i in range(2):
            ix = wrect.left + int((0.24 + i * 0.52) * wrect.width)
            iy = wrect.top + int((0.12 + i * 0.76) * wrect.height)
            wag = int(math.sin(frame * 0.1 + i) * 3)
            pygame.draw.ellipse(canvas, (62, 162, 78), (ix - 9, iy - 4, 18, 8))
            pygame.draw.line(canvas, (52, 140, 68), (ix - 9, iy), (ix - 20, iy + wag), 2)
            pygame.draw.circle(canvas, (76, 184, 92), (ix + 10, iy), 4)

    else:
        # Fiesta Night Plaza glowing fireflies / lanterns
        for i in range(8):
            fx = wrect.left + int(((i * 113 + math.sin(frame * 0.03 + i) * 35) % (wrect.width - 30)) + 15)
            fy = wrect.top + int(((i * 79 + math.cos(frame * 0.04 + i) * 28) % (wrect.height - 30)) + 15)
            glow = 2 + int(abs(math.sin(frame * 0.12 + i)) * 2)
            pygame.draw.circle(canvas, (255, 232, 120), (fx, fy), glow)


def draw_mexican_arena_theme(canvas, wrect, lvl_idx, frame, fs):
    """Draw detailed Mexican arena theme with cacti, trees, landmarks, and wildlife."""
    theme = get_level_theme(lvl_idx)
    pygame.draw.rect(canvas, theme["floor"], wrect)

    theme_id = lvl_idx // 4
    step = max(32, wrect.width // 14)

    if theme_id == 0:
        # Sonora Desert: sand dunes, saguaro cacti, agave & desert rocks
        for row in range(1, 9):
            ry = wrect.top + int(row * wrect.height / 9)
            pts = [(wrect.left + int(seg * wrect.width / 15), ry + int(math.sin(seg * 0.9 + row * 1.4) * 5)) for seg in range(16)]
            pygame.draw.lines(canvas, theme["tile"], False, pts, 2)
        rng = random.Random(200 + lvl_idx)
        for _ in range(7):
            px = wrect.left + int(rng.uniform(0.06, 0.94) * wrect.width)
            py = wrect.top + int(rng.uniform(0.10, 0.94) * wrect.height)
            if rng.random() < 0.65:
                draw_mini_cactus(canvas, px, py, s=fs * 0.85, flower=(rng.random() < 0.5))
            else:
                draw_agave(canvas, px, py, s=fs * 0.85)

    elif theme_id == 1:
        # Red Rock Canyon: mesa bands, canyon boulders, desert palms & prickly pear
        for row in range(0, wrect.height, step):
            if (row // step) % 2 == 0:
                pygame.draw.rect(canvas, theme["tile"], (wrect.left, wrect.top + row, wrect.width, min(step // 2, wrect.bottom - (wrect.top + row))))
        rng = random.Random(300 + lvl_idx)
        for _ in range(7):
            px = wrect.left + int(rng.uniform(0.06, 0.94) * wrect.width)
            py = wrect.top + int(rng.uniform(0.12, 0.94) * wrect.height)
            if rng.random() < 0.45:
                draw_mini_palm(canvas, px, py, s=fs * 0.85, frame=frame)
            else:
                draw_mini_cactus(canvas, px, py, s=fs * 0.8, flower=True)

    elif theme_id == 2:
        # Pueblo Cobblestone: cobblestones, papel picado, clay pots & palm trees
        r_idx = 0
        for gy in range(wrect.top, wrect.bottom, step):
            offset = (step // 2) if (r_idx % 2 == 1) else 0
            for gx in range(wrect.left - offset, wrect.right, step):
                tile_r = pygame.Rect(gx + 2, gy + 2, step - 4, step - 4).clip(wrect)
                if tile_r.width > 4 and tile_r.height > 4:
                    pygame.draw.rect(canvas, theme["tile"], tile_r, width=1, border_radius=4)
            r_idx += 1
        pen_w = max(18, wrect.width // 22)
        pcols = [MEXICO_GREEN, MEXICO_WHITE, MEXICO_RED, GOLD_COLOR]
        for i, px in enumerate(range(wrect.left + 8, wrect.right - pen_w, pen_w)):
            col = pcols[i % len(pcols)]
            pygame.draw.polygon(canvas, col, [(px, wrect.top + 3), (px + pen_w - 3, wrect.top + 3), (px + (pen_w - 3) // 2, wrect.top + 13)])
        rng = random.Random(400 + lvl_idx)
        for _ in range(6):
            px = wrect.left + int(rng.uniform(0.08, 0.92) * wrect.width)
            py = wrect.top + int(rng.uniform(0.14, 0.92) * wrect.height)
            if rng.random() < 0.5:
                draw_clay_pot(canvas, px, py, s=fs * 0.9)
            else:
                draw_mini_palm(canvas, px, py, s=fs * 0.8, frame=frame)

    elif theme_id == 3:
        # Mayan Ruins: carved temple stones, central stepped diamond, jungle palms & agave
        for gx in range(wrect.left + step, wrect.right, step):
            pygame.draw.line(canvas, theme["tile"], (gx, wrect.top), (gx, wrect.bottom), 2)
        for gy in range(wrect.top + step, wrect.bottom, step):
            pygame.draw.line(canvas, theme["tile"], (wrect.left, gy), (wrect.right, gy), 2)
        cx, cy = wrect.centerx, wrect.centery
        for rad in (int(wrect.height * 0.20), int(wrect.height * 0.34)):
            pygame.draw.polygon(canvas, (66, 78, 66), [(cx, cy - rad), (cx + rad, cy), (cx, cy + rad), (cx - rad, cy)], width=2)
        rng = random.Random(500 + lvl_idx)
        for _ in range(7):
            px = wrect.left + int(rng.uniform(0.08, 0.92) * wrect.width)
            py = wrect.top + int(rng.uniform(0.14, 0.92) * wrect.height)
            if rng.random() < 0.55:
                draw_mini_palm(canvas, px, py, s=fs * 0.9, frame=frame)
            else:
                draw_agave(canvas, px, py, s=fs * 0.9)

    else:
        # Fiesta Night Plaza: tiled courtyard, string lights, palm silhouettes & clay pots
        for gx in range(wrect.left + step, wrect.right, step):
            pygame.draw.line(canvas, theme["tile"], (gx, wrect.top), (gx, wrect.bottom), 1)
        for gy in range(wrect.top + step, wrect.bottom, step):
            pygame.draw.line(canvas, theme["tile"], (wrect.left, gy), (wrect.right, gy), 1)
        lcols = [MEXICO_GREEN, GOLD_COLOR, MEXICO_RED, (90, 215, 255)]
        for i in range(14):
            lx = wrect.left + int((i + 0.5) * wrect.width / 14)
            glow = 1 if (frame // 15 + i) % 2 == 0 else 0
            pygame.draw.circle(canvas, lcols[i % 4], (lx, wrect.top + 10), 4 + glow)
            pygame.draw.circle(canvas, lcols[(i + 2) % 4], (lx, wrect.bottom - 10), 4 + glow)
        rng = random.Random(600 + lvl_idx)
        for _ in range(5):
            px = wrect.left + int(rng.uniform(0.10, 0.90) * wrect.width)
            py = wrect.top + int(rng.uniform(0.18, 0.88) * wrect.height)
            draw_clay_pot(canvas, px, py, s=fs * 0.85)

    # Wildlife layer
    draw_wildlife(canvas, wrect, theme["wildlife"], frame, fs, lvl_idx)


def draw_dirt_road_segment(canvas, p1, p2, theme, road_w=16):
    pygame.draw.line(canvas, theme["road_outer"], p1, p2, road_w)
    pygame.draw.circle(canvas, theme["road_outer"], (int(p1[0]), int(p1[1])), road_w // 2)
    pygame.draw.circle(canvas, theme["road_outer"], (int(p2[0]), int(p2[1])), road_w // 2)
    pygame.draw.line(canvas, theme["road_inner"], p1, p2, max(6, road_w - 6))
    pygame.draw.circle(canvas, theme["road_inner"], (int(p1[0]), int(p1[1])), max(3, (road_w - 6) // 2))
    pygame.draw.circle(canvas, theme["road_inner"], (int(p2[0]), int(p2[1])), max(3, (road_w - 6) // 2))
    draw_dashed_line(canvas, theme["road_dash"], p1, p2, dash_len=8, gap_len=9, width=2)


def draw_dirt_road_circle(canvas, center, rx, ry, theme, road_w=16):
    rect_outer = pygame.Rect(center[0] - rx, center[1] - ry, rx * 2, ry * 2)
    pygame.draw.ellipse(canvas, theme["road_outer"], rect_outer, width=road_w)
    inner_r = rect_outer.inflate(-6, -6)
    if inner_r.width > 12 and inner_r.height > 12:
        pygame.draw.ellipse(canvas, theme["road_inner"], inner_r, width=max(4, road_w - 6))
    for i in range(0, 40, 2):
        a1 = (i / 40.0) * 2 * math.pi
        a2 = ((i + 0.8) / 40.0) * 2 * math.pi
        p1 = (int(center[0] + math.cos(a1) * (rx - road_w // 2)), int(center[1] + math.sin(a1) * (ry - road_w // 2)))
        p2 = (int(center[0] + math.cos(a2) * (rx - road_w // 2)), int(center[1] + math.sin(a2) * (ry - road_w // 2)))
        pygame.draw.line(canvas, theme["road_dash"], p1, p2, 2)


def draw_hat(canvas, rect, hat_type):
    w = rect.width
    hx = rect.centerx
    hy = rect.top
    s = max(0.35, w / 34.0)

    if hat_type == "Sombrero":
        brim_w = int(26 * s)
        brim_h = int(7 * s)
        crown_w = int(12 * s)
        crown_h = int(14 * s)
        pygame.draw.ellipse(canvas, (220, 175, 70), (hx - brim_w, hy - brim_h + 2, brim_w * 2, brim_h * 2))
        pygame.draw.ellipse(canvas, MEXICO_RED, (hx - brim_w, hy - brim_h + 2, brim_w * 2, brim_h * 2), width=2)
        pygame.draw.polygon(
            canvas,
            (235, 190, 80),
            [
                (hx - crown_w, hy + 1),
                (hx - int(crown_w * 0.6), hy - crown_h),
                (hx + int(crown_w * 0.6), hy - crown_h),
                (hx + crown_w, hy + 1),
            ],
        )
        pygame.draw.line(canvas, MEXICO_GREEN, (hx - crown_w + 2, hy - int(4 * s)), (hx + crown_w - 2, hy - int(4 * s)), max(2, int(3 * s)))
    elif hat_type == "Bandana":
        band_h = max(4, int(8 * s))
        pygame.draw.rect(canvas, (30, 30, 38), (rect.left - 1, hy + int(4 * s), w + 2, band_h))
        pygame.draw.line(canvas, (230, 230, 240), (rect.left + 2, hy + int(7 * s)), (rect.right - 2, hy + int(7 * s)), 1)
        pygame.draw.polygon(
            canvas,
            (30, 30, 38),
            [(rect.right, hy + int(6 * s)), (rect.right + int(10 * s), hy + int(2 * s)), (rect.right + int(8 * s), hy + int(11 * s))],
        )
    elif hat_type == "Tourist":
        brim_w = int(20 * s)
        brim_h = int(5 * s)
        crown_w = int(11 * s)
        crown_h = int(10 * s)
        pygame.draw.ellipse(canvas, (240, 220, 150), (hx - brim_w, hy - brim_h + 2, brim_w * 2, brim_h * 2))
        pygame.draw.rect(canvas, (245, 228, 165), (hx - crown_w, hy - crown_h, crown_w * 2, crown_h), border_radius=3)
        pygame.draw.rect(canvas, (40, 165, 225), (hx - crown_w, hy - int(3 * s), crown_w * 2, max(2, int(3 * s))))


def draw_block_character(canvas, rect, color, hat_type="None", eyes_dir=1, angry=False, happy=False, mustache=False):
    pygame.draw.rect(canvas, color, rect, border_radius=4)
    edge = (min(255, color[0] + 45), min(255, color[1] + 45), min(255, color[2] + 45))
    pygame.draw.rect(canvas, edge, rect, width=2, border_radius=4)

    eye_y = rect.top + int(rect.height * 0.38)
    offset_x = int(rect.width * 0.14) * eyes_dir
    e1 = (rect.centerx - int(rect.width * 0.16) + offset_x, eye_y)
    e2 = (rect.centerx + int(rect.width * 0.16) + offset_x, eye_y)
    er = max(2, int(rect.width * 0.09))
    pygame.draw.circle(canvas, (255, 255, 255), e1, er + 1)
    pygame.draw.circle(canvas, (255, 255, 255), e2, er + 1)
    pygame.draw.circle(canvas, (18, 20, 26), (e1[0] + eyes_dir, e1[1]), max(1, er - 1))
    pygame.draw.circle(canvas, (18, 20, 26), (e2[0] + eyes_dir, e2[1]), max(1, er - 1))

    if angry:
        pygame.draw.line(canvas, (20, 15, 15), (e1[0] - 4, e1[1] - 6), (e1[0] + 4, e1[1] - 3), 2)
        pygame.draw.line(canvas, (20, 15, 15), (e2[0] + 4, e2[1] - 6), (e2[0] - 4, e2[1] - 3), 2)
    elif happy:
        smile_rect = pygame.Rect(rect.centerx - 7 + offset_x // 2, rect.top + int(rect.height * 0.56), 14, 9)
        pygame.draw.arc(canvas, (20, 20, 25), smile_rect, math.pi, 2 * math.pi, 2)

    if mustache:
        my = rect.top + int(rect.height * 0.62)
        mx = rect.centerx + offset_x // 2
        mw = max(6, int(rect.width * 0.28))
        pygame.draw.ellipse(canvas, (28, 20, 18), (mx - mw, my - 3, mw, 6))
        pygame.draw.ellipse(canvas, (28, 20, 18), (mx, my - 3, mw, 6))

    if hat_type != "None":
        draw_hat(canvas, rect, hat_type)


def draw_red_block_shape(canvas, p_rect, shape, ang, state_tag, is_frozen):
    """state_tag: 'normal' | 'fire' | 'chill'"""
    if state_tag == "fire":
        fill = FIRE_RED_COLOR
        edge = FREEZE_EDGE if is_frozen else FIRE_RED_EDGE
        ew = 3
        glow_r = p_rect.inflate(10, 10)
        gs = pygame.Surface((glow_r.width, glow_r.height), pygame.SRCALPHA)
        pygame.draw.ellipse(gs, (255, 120, 20, 115), (0, 0, glow_r.width, glow_r.height))
        canvas.blit(gs, glow_r.topleft)
    elif state_tag == "chill":
        fill = CHILL_RED_COLOR
        edge = FREEZE_EDGE if is_frozen else CHILL_RED_EDGE
        ew = 3
        glow_r = p_rect.inflate(10, 10)
        gs = pygame.Surface((glow_r.width, glow_r.height), pygame.SRCALPHA)
        pygame.draw.ellipse(gs, (110, 215, 255, 95), (0, 0, glow_r.width, glow_r.height))
        canvas.blit(gs, glow_r.topleft)
    else:
        fill = MOVING_RED_COLOR
        edge = FREEZE_EDGE if is_frozen else MOVING_RED_EDGE
        ew = 3 if is_frozen else 2

    if shape == "diamond":
        pts = [
            (p_rect.centerx, p_rect.top),
            (p_rect.right, p_rect.centery),
            (p_rect.centerx, p_rect.bottom),
            (p_rect.left, p_rect.centery),
        ]
        pygame.draw.polygon(canvas, fill, pts)
        pygame.draw.polygon(canvas, edge, pts, width=ew)
    elif shape == "cross":
        bar_w = max(8, p_rect.width // 3)
        bar_h = max(8, p_rect.height // 3)
        v_bar = pygame.Rect(p_rect.centerx - bar_w // 2, p_rect.top, bar_w, p_rect.height)
        h_bar = pygame.Rect(p_rect.left, p_rect.centery - bar_h // 2, p_rect.width, bar_h)
        pygame.draw.rect(canvas, fill, v_bar, border_radius=3)
        pygame.draw.rect(canvas, fill, h_bar, border_radius=3)
        pygame.draw.rect(canvas, edge, v_bar, width=ew, border_radius=3)
        pygame.draw.rect(canvas, edge, h_bar, width=ew, border_radius=3)
    elif shape == "pill":
        rad = min(p_rect.width, p_rect.height) // 2
        pygame.draw.rect(canvas, fill, p_rect, border_radius=rad)
        pygame.draw.rect(canvas, edge, p_rect, width=ew, border_radius=rad)
    else:
        pygame.draw.rect(canvas, fill, p_rect, border_radius=4)
        pygame.draw.rect(canvas, edge, p_rect, width=ew, border_radius=4)

    draw_arrow_head(canvas, (255, 245, 225), p_rect.center, ang, size=5)


def check_shape_collision(hitbox, p_rect, shape):
    if not hitbox.colliderect(p_rect):
        return False
    if shape == "cross":
        bar_w = max(8, p_rect.width // 3)
        bar_h = max(8, p_rect.height // 3)
        v_bar = pygame.Rect(p_rect.centerx - bar_w // 2, p_rect.top, bar_w, p_rect.height)
        h_bar = pygame.Rect(p_rect.left, p_rect.centery - bar_h // 2, p_rect.width, bar_h)
        return hitbox.colliderect(v_bar) or hitbox.colliderect(h_bar)
    if shape == "diamond":
        dx = abs(hitbox.centerx - p_rect.centerx) / max(1.0, p_rect.width * 0.5 + hitbox.width * 0.35)
        dy = abs(hitbox.centery - p_rect.centery) / max(1.0, p_rect.height * 0.5 + hitbox.height * 0.35)
        return (dx + dy) <= 1.05
    return True


def draw_sauce_pickup(canvas, cx, cy, kind, frame, fs):
    bob = int(math.sin(frame * 0.14 + (0 if kind == "GREEN" else 2.0)) * 3 * fs)
    y = int(cy) + bob
    x = int(cx)
    col = GREEN_SAUCE_COLOR if kind == "GREEN" else RED_SAUCE_COLOR
    glow_r = int(17 * fs)
    gs = pygame.Surface((glow_r * 2 + 2, glow_r * 2 + 2), pygame.SRCALPHA)
    pygame.draw.circle(gs, (*col, 75), (glow_r + 1, glow_r + 1), glow_r)
    canvas.blit(gs, (x - glow_r - 1, y - glow_r - 1))

    bw, bh = max(12, int(14 * fs)), max(16, int(18 * fs))
    body = pygame.Rect(x - bw // 2, y - bh // 2 + int(2 * fs), bw, bh)
    neck = pygame.Rect(x - bw // 4, body.top - int(5 * fs), max(5, bw // 2), int(6 * fs))
    cap = pygame.Rect(x - bw // 4 - 1, neck.top - int(3 * fs), max(7, bw // 2 + 2), int(4 * fs))

    pygame.draw.rect(canvas, col, body, border_radius=4)
    pygame.draw.rect(canvas, (255, 255, 255), body, width=1, border_radius=4)
    pygame.draw.rect(canvas, col, neck, border_radius=2)
    pygame.draw.rect(canvas, (245, 245, 250), cap, border_radius=2)

    key_txt = "R" if kind == "GREEN" else "Q"
    draw_text_shadow(canvas, font_tiny, key_txt, (255, 255, 255), (x, body.centery))


def draw_cheese_pickup(canvas, cx, cy, frame, fs, is_taco=False):
    bob = int(math.sin(frame * 0.16 + cx * 0.05) * 3 * fs)
    x, y = int(cx), int(cy) + bob
    r = max(8, int(11 * fs))
    if is_taco:
        # Cute taco pickup for Free Mode!
        shell = pygame.Rect(x - r - 2, y - r // 2, (r + 2) * 2, r + 6)
        pygame.draw.arc(canvas, GOLD_COLOR, shell, 0, math.pi, max(4, int(5 * fs)))
        pygame.draw.line(canvas, MEXICO_GREEN, (x - r + 2, y + 1), (x + r - 2, y + 1), max(2, int(3 * fs)))
        pygame.draw.line(canvas, MEXICO_RED, (x - r + 4, y + 3), (x + r - 4, y + 3), max(2, int(2 * fs)))
        pygame.draw.line(canvas, CHEESE_COLOR, (x - r + 2, y + 5), (x + r - 2, y + 5), max(2, int(3 * fs)))
    else:
        pts = [(x - r, y + r // 2), (x + r, y + r // 2), (x + int(r * 0.6), y - r)]
        pygame.draw.polygon(canvas, CHEESE_COLOR, pts)
        pygame.draw.polygon(canvas, CHEESE_DARK, pts, width=2)
        pygame.draw.circle(canvas, CHEESE_DARK, (x, y + 1), max(2, int(2.2 * fs)))
        pygame.draw.circle(canvas, CHEESE_DARK, (x + int(3 * fs), y - int(3 * fs)), max(1, int(1.6 * fs)))


# ---------------------------------------------------------
# 6. 20-LEVEL CAMPAIGN (WITH TOP BRICK DROPPERS ON LATER LEVELS)
# ---------------------------------------------------------
# "droppers" entries on later levels:
#   {"x": 0.50, "pattern": [1.0, 0.5, 1.5, 0.75], "brick_speed": 0.48, "brick_w": 0.05, "brick_h": 0.036}

LEVELS = [
    # LEVEL 1
    {
        "name": "1. Border Chase",
        "start_y": 0.50,
        "slit_y": 0.50,
        "slit_h": 0.14,
        "box_speed": 0.31,
        "gang_chance": 0.0,
        "obstacles": [
            (0.00, 0.00, 0.18, 0.14),
            (0.00, 0.86, 0.18, 0.14),
            (0.82, 0.00, 0.18, 0.14),
            (0.82, 0.86, 0.18, 0.14),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.34, 0.07), (0.34, 0.93)], "w": 0.05, "h": 0.18, "speed": 0.32, "phase": 0.0},
            {"mode": "pingpong", "shape": "diamond", "waypoints": [(0.66, 0.07), (0.66, 0.93)], "w": 0.07, "h": 0.14, "speed": 0.46, "phase": 0.5},
        ],
        "droppers": [],
    },
    # LEVEL 2
    {
        "name": "2. Spinning Patrol",
        "start_y": 0.50,
        "slit_y": 0.50,
        "slit_h": 0.135,
        "box_speed": 0.31,
        "gang_chance": 0.55,
        "obstacles": [
            (0.47, 0.44, 0.06, 0.12),
            (0.00, 0.00, 0.16, 0.16),
            (0.00, 0.84, 0.16, 0.16),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.26, 0.07), (0.26, 0.93)], "w": 0.048, "h": 0.19, "speed": 0.34, "phase": 0.1},
            {"mode": "circle", "shape": "diamond", "cx": 0.50, "cy": 0.50, "rx": 0.17, "ry": 0.35, "w": 0.07, "h": 0.09, "speed": 1.65, "phase": 0.0, "dir": 1},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.78, 0.07), (0.78, 0.93)], "w": 0.048, "h": 0.17, "speed": 0.50, "phase": 0.6},
        ],
        "droppers": [],
    },
    # LEVEL 3
    {
        "name": "3. Zigzag Alley",
        "start_y": 0.30,
        "slit_y": 0.72,
        "slit_h": 0.13,
        "box_speed": 0.32,
        "gang_chance": 0.60,
        "obstacles": [
            (0.29, 0.00, 0.05, 0.54),
            (0.64, 0.46, 0.05, 0.54),
            (0.00, 0.82, 0.22, 0.18),
            (0.78, 0.00, 0.22, 0.18),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "cross", "waypoints": [(0.42, 0.09), (0.56, 0.34), (0.42, 0.64), (0.56, 0.91)], "w": 0.075, "h": 0.095, "speed": 0.52, "phase": 0.0},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.20, 0.07), (0.20, 0.78)], "w": 0.045, "h": 0.16, "speed": 0.32, "phase": 0.35},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.82, 0.20), (0.82, 0.93)], "w": 0.045, "h": 0.16, "speed": 0.48, "phase": 0.7},
        ],
        "droppers": [],
    },
    # LEVEL 4
    {
        "name": "4. Desert Crossfire",
        "start_y": 0.50,
        "slit_y": 0.30,
        "slit_h": 0.13,
        "box_speed": 0.32,
        "gang_chance": 0.65,
        "obstacles": [
            (0.00, 0.00, 0.18, 0.16),
            (0.00, 0.84, 0.18, 0.16),
            (0.28, 0.78, 0.14, 0.22),
            (0.62, 0.78, 0.14, 0.22),
            (0.84, 0.84, 0.16, 0.16),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.22, 0.45), (0.86, 0.45)], "w": 0.15, "h": 0.05, "speed": 0.56, "phase": 0.0},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.48, 0.07), (0.48, 0.93)], "w": 0.048, "h": 0.19, "speed": 0.34, "phase": 0.25},
            {"mode": "pingpong", "shape": "diamond", "waypoints": [(0.82, 0.07), (0.82, 0.82)], "w": 0.068, "h": 0.16, "speed": 0.48, "phase": 0.75},
        ],
        "droppers": [],
    },
    # LEVEL 5
    {
        "name": "5. Canyon Gatekeeper",
        "start_y": 0.68,
        "slit_y": 0.50,
        "slit_h": 0.125,
        "box_speed": 0.32,
        "gang_chance": 0.70,
        "obstacles": [
            (0.00, 0.00, 0.18, 0.18),
            (0.50, 0.00, 0.06, 0.24),
            (0.50, 0.76, 0.06, 0.24),
            (0.84, 0.00, 0.16, 0.16),
            (0.84, 0.84, 0.16, 0.16),
        ],
        "platforms": [
            {"mode": "circle", "shape": "diamond", "cx": 0.33, "cy": 0.50, "rx": 0.13, "ry": 0.36, "w": 0.065, "h": 0.085, "speed": 1.45, "phase": 0.0, "dir": 1},
            {"mode": "circle", "shape": "cross", "cx": 0.33, "cy": 0.50, "rx": 0.13, "ry": 0.36, "w": 0.068, "h": 0.085, "speed": 2.05, "phase": 0.5, "dir": -1},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.68, 0.07), (0.68, 0.93)], "w": 0.045, "h": 0.18, "speed": 0.38, "phase": 0.3},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.88, 0.18), (0.88, 0.82)], "w": 0.042, "h": 0.17, "speed": 0.54, "phase": 0.8},
        ],
        "droppers": [],
    },
    # LEVEL 6
    {
        "name": "6. Sawtooth Canyon",
        "start_y": 0.28,
        "slit_y": 0.28,
        "slit_h": 0.125,
        "box_speed": 0.33,
        "gang_chance": 0.70,
        "obstacles": [
            (0.00, 0.82, 0.20, 0.18),
            (0.24, 0.00, 0.045, 0.60),
            (0.50, 0.40, 0.045, 0.60),
            (0.75, 0.00, 0.045, 0.60),
            (0.84, 0.84, 0.16, 0.16),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.36, 0.07), (0.36, 0.93)], "w": 0.045, "h": 0.16, "speed": 0.38, "phase": 0.0},
            {"mode": "pingpong", "shape": "diamond", "waypoints": [(0.60, 0.08), (0.69, 0.35), (0.58, 0.65), (0.67, 0.92)], "w": 0.064, "h": 0.09, "speed": 0.58, "phase": 0.4},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.87, 0.07), (0.87, 0.82)], "w": 0.045, "h": 0.16, "speed": 0.48, "phase": 0.75},
        ],
        "droppers": [],
    },
    # LEVEL 7
    {
        "name": "7. Twin Sweepers",
        "start_y": 0.50,
        "slit_y": 0.72,
        "slit_h": 0.12,
        "box_speed": 0.33,
        "gang_chance": 0.75,
        "obstacles": [
            (0.00, 0.00, 0.18, 0.16),
            (0.00, 0.84, 0.18, 0.16),
            (0.45, 0.44, 0.10, 0.12),
            (0.84, 0.00, 0.16, 0.18),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.20, 0.24), (0.86, 0.24)], "w": 0.16, "h": 0.045, "speed": 0.40, "phase": 0.0},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.20, 0.76), (0.86, 0.76)], "w": 0.16, "h": 0.045, "speed": 0.62, "phase": 0.5},
            {"mode": "pingpong", "shape": "cross", "waypoints": [(0.34, 0.07), (0.34, 0.93)], "w": 0.068, "h": 0.15, "speed": 0.46, "phase": 0.25},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.72, 0.07), (0.72, 0.93)], "w": 0.044, "h": 0.17, "speed": 0.56, "phase": 0.75},
        ],
        "droppers": [],
    },
    # LEVEL 8
    {
        "name": "8. The Red Fortress",
        "start_y": 0.50,
        "slit_y": 0.50,
        "slit_h": 0.12,
        "box_speed": 0.33,
        "gang_chance": 0.75,
        "obstacles": [
            (0.36, 0.32, 0.28, 0.36),
            (0.00, 0.00, 0.16, 0.16),
            (0.00, 0.84, 0.16, 0.16),
            (0.84, 0.00, 0.16, 0.16),
            (0.84, 0.84, 0.16, 0.16),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.24, 0.14), (0.78, 0.14)], "w": 0.14, "h": 0.048, "speed": 0.60, "phase": 0.0},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.24, 0.86), (0.78, 0.86)], "w": 0.14, "h": 0.048, "speed": 0.40, "phase": 0.5},
            {"mode": "pingpong", "shape": "diamond", "waypoints": [(0.23, 0.07), (0.23, 0.93)], "w": 0.065, "h": 0.16, "speed": 0.48, "phase": 0.2},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.83, 0.07), (0.83, 0.93)], "w": 0.044, "h": 0.17, "speed": 0.58, "phase": 0.7},
        ],
        "droppers": [],
    },
    # LEVEL 9
    {
        "name": "9. Cyclone Pueblo",
        "start_y": 0.72,
        "slit_y": 0.28,
        "slit_h": 0.12,
        "box_speed": 0.34,
        "gang_chance": 0.80,
        "obstacles": [
            (0.00, 0.00, 0.18, 0.18),
            (0.47, 0.00, 0.06, 0.18),
            (0.47, 0.82, 0.06, 0.18),
            (0.82, 0.82, 0.18, 0.18),
        ],
        "platforms": [
            {"mode": "circle", "shape": "diamond", "cx": 0.34, "cy": 0.50, "rx": 0.14, "ry": 0.36, "w": 0.065, "h": 0.08, "speed": 1.60, "phase": 0.0, "dir": 1},
            {"mode": "circle", "shape": "cross", "cx": 0.66, "cy": 0.50, "rx": 0.14, "ry": 0.36, "w": 0.068, "h": 0.08, "speed": 2.20, "phase": 0.5, "dir": -1},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.50, 0.20), (0.56, 0.42), (0.44, 0.60), (0.50, 0.80)], "w": 0.055, "h": 0.08, "speed": 0.46, "phase": 0.25},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.87, 0.07), (0.87, 0.80)], "w": 0.042, "h": 0.17, "speed": 0.60, "phase": 0.6},
        ],
        "droppers": [],
    },
    # LEVEL 10
    {
        "name": "10. Checkpoint Bravo",
        "start_y": 0.50,
        "slit_y": 0.50,
        "slit_h": 0.115,
        "box_speed": 0.34,
        "gang_chance": 0.85,
        "obstacles": [
            (0.00, 0.00, 0.16, 0.16),
            (0.00, 0.84, 0.16, 0.16),
            (0.47, 0.00, 0.06, 0.24),
            (0.47, 0.76, 0.06, 0.24),
            (0.84, 0.00, 0.16, 0.16),
            (0.84, 0.84, 0.16, 0.16),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.24, 0.07), (0.24, 0.93)], "w": 0.042, "h": 0.18, "speed": 0.42, "phase": 0.0},
            {"mode": "pingpong", "shape": "diamond", "waypoints": [(0.38, 0.07), (0.38, 0.93)], "w": 0.062, "h": 0.16, "speed": 0.64, "phase": 0.5},
            {"mode": "pingpong", "shape": "cross", "waypoints": [(0.62, 0.07), (0.62, 0.93)], "w": 0.064, "h": 0.15, "speed": 0.48, "phase": 0.2},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.78, 0.07), (0.78, 0.93)], "w": 0.042, "h": 0.18, "speed": 0.68, "phase": 0.7},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.20, 0.50), (0.88, 0.50)], "w": 0.13, "h": 0.045, "speed": 0.52, "phase": 0.35},
        ],
        "droppers": [],
    },
    # LEVEL 11 — Introduces the Top Brick-Dropping Mini Red Gang Member!
    {
        "name": "11. Brick Drop Alley",
        "start_y": 0.50,
        "slit_y": 0.50,
        "slit_h": 0.115,
        "box_speed": 0.35,
        "gang_chance": 0.85,
        "obstacles": [
            (0.16, 0.00, 0.20, 0.16),
            (0.16, 0.84, 0.70, 0.16),
            (0.64, 0.00, 0.22, 0.16),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.26, 0.22), (0.26, 0.78)], "w": 0.042, "h": 0.16, "speed": 0.46, "phase": 0.0},
            {"mode": "pingpong", "shape": "diamond", "waypoints": [(0.72, 0.22), (0.72, 0.78)], "w": 0.062, "h": 0.15, "speed": 0.64, "phase": 0.5},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.88, 0.07), (0.88, 0.93)], "w": 0.04, "h": 0.17, "speed": 0.56, "phase": 0.3},
        ],
        "droppers": [
            {"x": 0.48, "pattern": [1.55, 0.95, 2.20, 1.35], "brick_speed": 0.30, "brick_w": 0.052, "brick_h": 0.036},
        ],
    },
    # LEVEL 12
    {
        "name": "12. Gang Crossroads",
        "start_y": 0.28,
        "slit_y": 0.72,
        "slit_h": 0.115,
        "box_speed": 0.35,
        "gang_chance": 0.85,
        "obstacles": [
            (0.00, 0.82, 0.20, 0.18),
            (0.80, 0.00, 0.20, 0.18),
            (0.24, 0.24, 0.06, 0.08),
            (0.70, 0.68, 0.06, 0.08),
        ],
        "platforms": [
            {"mode": "circle", "shape": "diamond", "cx": 0.50, "cy": 0.50, "rx": 0.24, "ry": 0.38, "w": 0.065, "h": 0.075, "speed": 1.65, "phase": 0.0, "dir": 1},
            {"mode": "circle", "shape": "cross", "cx": 0.50, "cy": 0.50, "rx": 0.24, "ry": 0.38, "w": 0.068, "h": 0.075, "speed": 2.30, "phase": 0.5, "dir": -1},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.44, 0.07), (0.44, 0.93)], "w": 0.04, "h": 0.16, "speed": 0.46, "phase": 0.25},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.56, 0.07), (0.56, 0.93)], "w": 0.04, "h": 0.16, "speed": 0.68, "phase": 0.75},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.86, 0.20), (0.86, 0.93)], "w": 0.04, "h": 0.16, "speed": 0.54, "phase": 0.1},
        ],
        "droppers": [],
    },
    # LEVEL 13 — Mayan Ruins + Synchronized Brick Dropper!
    {
        "name": "13. Rattlesnake Ruins",
        "start_y": 0.74,
        "slit_y": 0.26,
        "slit_h": 0.11,
        "box_speed": 0.36,
        "gang_chance": 0.90,
        "obstacles": [
            (0.00, 0.00, 0.18, 0.18),
            (0.20, 0.00, 0.12, 0.42),
            (0.62, 0.58, 0.12, 0.42),
            (0.82, 0.82, 0.18, 0.18),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "diamond", "waypoints": [(0.38, 0.07), (0.48, 0.32), (0.36, 0.62), (0.48, 0.93)], "w": 0.062, "h": 0.085, "speed": 0.50, "phase": 0.0},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.20, 0.58), (0.58, 0.58)], "w": 0.12, "h": 0.042, "speed": 0.58, "phase": 0.2},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.83, 0.07), (0.83, 0.80)], "w": 0.042, "h": 0.17, "speed": 0.64, "phase": 0.5},
        ],
        "droppers": [
            {"x": 0.60, "pattern": [1.45, 0.90, 2.05, 1.25], "brick_speed": 0.32, "brick_w": 0.052, "brick_h": 0.036},
        ],
    },
    # LEVEL 14
    {
        "name": "14. Temple Gauntlet",
        "start_y": 0.50,
        "slit_y": 0.50,
        "slit_h": 0.11,
        "box_speed": 0.36,
        "gang_chance": 0.90,
        "obstacles": [
            (0.00, 0.00, 0.16, 0.16),
            (0.00, 0.84, 0.16, 0.16),
            (0.48, 0.00, 0.04, 0.22),
            (0.48, 0.78, 0.04, 0.22),
            (0.84, 0.00, 0.16, 0.16),
            (0.84, 0.84, 0.16, 0.16),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.23, 0.07), (0.23, 0.93)], "w": 0.04, "h": 0.17, "speed": 0.46, "phase": 0.0},
            {"mode": "pingpong", "shape": "diamond", "waypoints": [(0.36, 0.07), (0.36, 0.93)], "w": 0.06, "h": 0.15, "speed": 0.72, "phase": 0.2},
            {"mode": "pingpong", "shape": "cross", "waypoints": [(0.50, 0.26), (0.50, 0.74)], "w": 0.062, "h": 0.14, "speed": 0.54, "phase": 0.4},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.64, 0.07), (0.64, 0.93)], "w": 0.04, "h": 0.17, "speed": 0.76, "phase": 0.6},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.78, 0.07), (0.78, 0.93)], "w": 0.04, "h": 0.17, "speed": 0.52, "phase": 0.8},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.89, 0.18), (0.89, 0.82)], "w": 0.038, "h": 0.16, "speed": 0.68, "phase": 0.1},
        ],
        "droppers": [],
    },
    # LEVEL 15 — Mayan Orbits + Center Brick Dropper!
    {
        "name": "15. Mayan Orbits",
        "start_y": 0.50,
        "slit_y": 0.50,
        "slit_h": 0.11,
        "box_speed": 0.36,
        "gang_chance": 0.90,
        "obstacles": [
            (0.00, 0.00, 0.16, 0.16),
            (0.00, 0.84, 0.16, 0.16),
            (0.30, 0.42, 0.08, 0.16),
            (0.62, 0.42, 0.08, 0.16),
            (0.84, 0.00, 0.16, 0.16),
            (0.84, 0.84, 0.16, 0.16),
        ],
        "platforms": [
            {"mode": "circle", "shape": "diamond", "cx": 0.34, "cy": 0.50, "rx": 0.14, "ry": 0.42, "w": 0.06, "h": 0.075, "speed": 1.80, "phase": 0.0, "dir": 1},
            {"mode": "circle", "shape": "rect", "cx": 0.34, "cy": 0.50, "rx": 0.14, "ry": 0.42, "w": 0.055, "h": 0.07, "speed": 2.45, "phase": 0.5, "dir": 1},
            {"mode": "circle", "shape": "cross", "cx": 0.66, "cy": 0.50, "rx": 0.14, "ry": 0.42, "w": 0.062, "h": 0.075, "speed": 1.90, "phase": 0.25, "dir": -1},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.88, 0.18), (0.88, 0.82)], "w": 0.04, "h": 0.17, "speed": 0.64, "phase": 0.0},
        ],
        "droppers": [
            {"x": 0.50, "pattern": [1.55, 0.95, 2.15, 1.30], "brick_speed": 0.33, "brick_w": 0.052, "brick_h": 0.036},
        ],
    },
    # LEVEL 16
    {
        "name": "16. Temple Vortex",
        "start_y": 0.26,
        "slit_y": 0.74,
        "slit_h": 0.105,
        "box_speed": 0.37,
        "gang_chance": 0.95,
        "obstacles": [
            (0.00, 0.82, 0.18, 0.18),
            (0.82, 0.00, 0.18, 0.18),
            (0.46, 0.44, 0.08, 0.12),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "diamond", "waypoints": [(0.20, 0.08), (0.84, 0.92)], "w": 0.065, "h": 0.07, "speed": 0.56, "phase": 0.0},
            {"mode": "pingpong", "shape": "cross", "waypoints": [(0.20, 0.92), (0.84, 0.08)], "w": 0.065, "h": 0.07, "speed": 0.78, "phase": 0.5},
            {"mode": "circle", "shape": "rect", "cx": 0.50, "cy": 0.50, "rx": 0.20, "ry": 0.34, "w": 0.055, "h": 0.065, "speed": 2.30, "phase": 0.2, "dir": 1},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.34, 0.07), (0.34, 0.93)], "w": 0.04, "h": 0.16, "speed": 0.52, "phase": 0.15},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.68, 0.07), (0.68, 0.93)], "w": 0.04, "h": 0.16, "speed": 0.74, "phase": 0.65},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.88, 0.20), (0.88, 0.93)], "w": 0.04, "h": 0.16, "speed": 0.64, "phase": 0.4},
        ],
        "droppers": [],
    },
    # LEVEL 17 — Twin Brick Droppers!
    {
        "name": "17. Plaza Brick Rain",
        "start_y": 0.74,
        "slit_y": 0.26,
        "slit_h": 0.105,
        "box_speed": 0.37,
        "gang_chance": 0.95,
        "obstacles": [
            (0.00, 0.00, 0.18, 0.18),
            (0.28, 0.54, 0.05, 0.46),
            (0.54, 0.00, 0.05, 0.46),
            (0.82, 0.82, 0.18, 0.18),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.20, 0.26), (0.76, 0.26)], "w": 0.14, "h": 0.042, "speed": 0.54, "phase": 0.0},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.36, 0.72), (0.86, 0.72)], "w": 0.14, "h": 0.042, "speed": 0.78, "phase": 0.5},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.81, 0.07), (0.81, 0.80)], "w": 0.04, "h": 0.16, "speed": 0.58, "phase": 0.0},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.90, 0.07), (0.90, 0.80)], "w": 0.04, "h": 0.16, "speed": 0.76, "phase": 0.5},
        ],
        "droppers": [
            {"x": 0.42, "pattern": [1.50, 0.95, 2.15, 1.30], "brick_speed": 0.35, "brick_w": 0.05, "brick_h": 0.036},
            {"x": 0.68, "pattern": [1.10, 1.85, 0.95, 2.05], "brick_speed": 0.36, "brick_w": 0.05, "brick_h": 0.036},
        ],
    },
    # LEVEL 18
    {
        "name": "18. Fiesta Labyrinth",
        "start_y": 0.26,
        "slit_y": 0.50,
        "slit_h": 0.10,
        "box_speed": 0.38,
        "gang_chance": 1.0,
        "obstacles": [
            (0.00, 0.82, 0.18, 0.18),
            (0.24, 0.00, 0.045, 0.56),
            (0.46, 0.44, 0.045, 0.56),
            (0.68, 0.00, 0.045, 0.56),
            (0.84, 0.84, 0.16, 0.16),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.35, 0.07), (0.35, 0.93)], "w": 0.04, "h": 0.16, "speed": 0.56, "phase": 0.0},
            {"mode": "pingpong", "shape": "diamond", "waypoints": [(0.79, 0.07), (0.84, 0.36), (0.76, 0.66), (0.82, 0.82)], "w": 0.056, "h": 0.09, "speed": 0.74, "phase": 0.25},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.20, 0.76), (0.86, 0.76)], "w": 0.14, "h": 0.042, "speed": 0.62, "phase": 0.15},
            {"mode": "pingpong", "shape": "cross", "waypoints": [(0.32, 0.24), (0.64, 0.24)], "w": 0.09, "h": 0.06, "speed": 0.76, "phase": 0.6},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.89, 0.07), (0.89, 0.82)], "w": 0.038, "h": 0.16, "speed": 0.70, "phase": 0.75},
        ],
        "droppers": [
            {"x": 0.57, "pattern": [1.45, 0.90, 2.00, 1.25], "brick_speed": 0.37, "brick_w": 0.05, "brick_h": 0.036},
        ],
    },
    # LEVEL 19
    {
        "name": "19. Red Line Blitz",
        "start_y": 0.50,
        "slit_y": 0.72,
        "slit_h": 0.10,
        "box_speed": 0.39,
        "gang_chance": 1.0,
        "obstacles": [
            (0.00, 0.00, 0.16, 0.16),
            (0.00, 0.84, 0.16, 0.16),
            (0.32, 0.22, 0.07, 0.08),
            (0.60, 0.68, 0.07, 0.08),
            (0.84, 0.00, 0.16, 0.16),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.24, 0.07), (0.24, 0.93)], "w": 0.04, "h": 0.16, "speed": 0.58, "phase": 0.0},
            {"mode": "circle", "shape": "diamond", "cx": 0.50, "cy": 0.50, "rx": 0.18, "ry": 0.38, "w": 0.06, "h": 0.075, "speed": 2.00, "phase": 0.0, "dir": 1},
            {"mode": "circle", "shape": "cross", "cx": 0.50, "cy": 0.50, "rx": 0.18, "ry": 0.38, "w": 0.062, "h": 0.075, "speed": 2.70, "phase": 0.5, "dir": -1},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.20, 0.44), (0.86, 0.44)], "w": 0.13, "h": 0.04, "speed": 0.68, "phase": 0.1},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.88, 0.18), (0.88, 0.93)], "w": 0.038, "h": 0.16, "speed": 0.80, "phase": 0.5},
        ],
        "droppers": [
            {"x": 0.72, "pattern": [1.50, 0.90, 2.05, 1.25], "brick_speed": 0.38, "brick_w": 0.05, "brick_h": 0.036},
        ],
    },
    # LEVEL 20 — El Jefe's Border (Grand Finale with Twin Synchronized Droppers!)
    {
        "name": "20. El Jefe's Border",
        "start_y": 0.50,
        "slit_y": 0.50,
        "slit_h": 0.098,
        "box_speed": 0.40,
        "gang_chance": 1.0,
        "obstacles": [
            (0.00, 0.00, 0.15, 0.15),
            (0.00, 0.85, 0.15, 0.15),
            (0.28, 0.00, 0.045, 0.25),
            (0.28, 0.75, 0.045, 0.25),
            (0.68, 0.00, 0.045, 0.25),
            (0.68, 0.75, 0.045, 0.25),
            (0.85, 0.00, 0.15, 0.15),
            (0.85, 0.85, 0.15, 0.15),
        ],
        "platforms": [
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.21, 0.07), (0.21, 0.93)], "w": 0.038, "h": 0.16, "speed": 0.62, "phase": 0.0},
            {"mode": "circle", "shape": "cross", "cx": 0.52, "cy": 0.50, "rx": 0.14, "ry": 0.36, "w": 0.06, "h": 0.07, "speed": 2.15, "phase": 0.0, "dir": 1},
            {"mode": "circle", "shape": "diamond", "cx": 0.52, "cy": 0.50, "rx": 0.14, "ry": 0.36, "w": 0.06, "h": 0.07, "speed": 2.85, "phase": 0.5, "dir": -1},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.22, 0.34), (0.85, 0.34)], "w": 0.13, "h": 0.038, "speed": 0.68, "phase": 0.1},
            {"mode": "pingpong", "shape": "pill", "waypoints": [(0.22, 0.66), (0.85, 0.66)], "w": 0.13, "h": 0.038, "speed": 0.84, "phase": 0.6},
            {"mode": "pingpong", "shape": "rect", "waypoints": [(0.89, 0.18), (0.89, 0.82)], "w": 0.038, "h": 0.16, "speed": 0.78, "phase": 0.5},
        ],
        "droppers": [
            {"x": 0.40, "pattern": [1.50, 0.95, 2.15, 1.30], "brick_speed": 0.38, "brick_w": 0.048, "brick_h": 0.035},
            {"x": 0.78, "pattern": [1.25, 1.90, 0.95, 1.75], "brick_speed": 0.40, "brick_w": 0.048, "brick_h": 0.035},
        ],
    },
]


# ---------------------------------------------------------
# 7. MOTION MATH & PATH INTERPOLATION
# ---------------------------------------------------------
def eval_platform_position(platform_cfg, t_sec, speed_mult=1.0):
    mode = platform_cfg.get("mode", "pingpong")
    if mode == "circle":
        cx = platform_cfg["cx"]
        cy = platform_cfg["cy"]
        rx = platform_cfg["rx"]
        ry = platform_cfg["ry"]
        omega = platform_cfg["speed"] * speed_mult * platform_cfg.get("dir", 1)
        theta = (platform_cfg.get("phase", 0.0) * 2.0 * math.pi) + (t_sec * omega)
        x = cx + math.cos(theta) * rx
        y = cy + math.sin(theta) * ry
        vx = -math.sin(theta) * rx * omega
        vy = math.cos(theta) * ry * omega
        return (x, y), math.atan2(vy, vx)

    pts = platform_cfg["waypoints"]
    if len(pts) < 2:
        return pts[0], 0.0

    cycle_pts = (list(pts) + [pts[0]]) if mode == "loop" else (list(pts) + list(reversed(pts[:-1])))
    seg_lens = []
    total_len = 0.0
    for i in range(len(cycle_pts) - 1):
        d = math.hypot(cycle_pts[i + 1][0] - cycle_pts[i][0], cycle_pts[i + 1][1] - cycle_pts[i][1])
        seg_lens.append(d)
        total_len += d

    if total_len <= 1e-6:
        return pts[0], 0.0

    speed = platform_cfg["speed"] * speed_mult
    phase = platform_cfg.get("phase", 0.0)
    dist = ((phase * total_len) + (t_sec * speed)) % total_len

    acc = 0.0
    for i, sl in enumerate(seg_lens):
        if acc + sl >= dist or i == len(seg_lens) - 1:
            local = (dist - acc) / max(1e-6, sl)
            x = cycle_pts[i][0] + (cycle_pts[i + 1][0] - cycle_pts[i][0]) * local
            y = cycle_pts[i][1] + (cycle_pts[i + 1][1] - cycle_pts[i][1]) * local
            ang = math.atan2(cycle_pts[i + 1][1] - cycle_pts[i][1], cycle_pts[i + 1][0] - cycle_pts[i][0])
            return (x, y), ang
        acc += sl
    return pts[0], 0.0


def resample_path(raw_pts, step_px=6.0):
    if len(raw_pts) < 2:
        return list(raw_pts)
    out = [raw_pts[0]]
    accum = 0.0
    prev = raw_pts[0]
    for pt in raw_pts[1:]:
        dx = pt[0] - prev[0]
        dy = pt[1] - prev[1]
        seg = math.hypot(dx, dy)
        if seg < 1e-5:
            continue
        while accum + seg >= step_px:
            need = step_px - accum
            t = need / seg
            nx = prev[0] + dx * t
            ny = prev[1] + dy * t
            out.append((nx, ny))
            prev = (nx, ny)
            dx = pt[0] - prev[0]
            dy = pt[1] - prev[1]
            seg = math.hypot(dx, dy)
            accum = 0.0
        accum += seg
        prev = pt
    if math.hypot(out[-1][0] - raw_pts[-1][0], out[-1][1] - raw_pts[-1][1]) > 1.0:
        out.append(raw_pts[-1])
    return out


def sample_point_on_polyline(pts, dist_px):
    if not pts:
        return (0.0, 0.0, True)
    if len(pts) == 1:
        return (pts[0][0], pts[0][1], True)
    acc = 0.0
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        seg = math.hypot(x2 - x1, y2 - y1)
        if acc + seg >= dist_px:
            t = (dist_px - acc) / max(1e-6, seg)
            return (x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, False)
        acc += seg
    return (pts[-1][0], pts[-1][1], True)


def polyline_length(pts):
    total = 0.0
    for i in range(len(pts) - 1):
        total += math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
    return total


def format_timer(sec):
    m = int(sec // 60)
    s = sec % 60.0
    return f"{m:02d}:{s:05.2f}"


# ---------------------------------------------------------
# 8. CUTSCENES (INTRO & OUTRO)
# ---------------------------------------------------------
INTRO_STEPS = [
    {
        "scene": "approach",
        "speaker": "BLUE",
        "color": BLUE_COLOR,
        "text": '"Finally! Vacation time! Warm sun, beaches, and authentic street tacos... Mexico, here I come!"',
    },
    {
        "scene": "cross_border",
        "speaker": "BLUE",
        "color": BLUE_COLOR,
        "text": '"Right across the border sign—I can already smell the carne asada from here!"',
    },
    {
        "scene": "gang_appear",
        "speaker": "EL JEFE RED",
        "color": RED_COLOR,
        "text": '"HOLD EVERYTHING, AMIGOS! Is that a BLUE block sneaking across our border?!"',
    },
    {
        "scene": "gang_block",
        "speaker": "RED GANG #2",
        "color": ORANGE_COLOR,
        "text": '"Boss, we DO NOT like Blue blocks on our turf! Should we send the whole crew after him?"',
    },
    {
        "scene": "gang_block",
        "speaker": "BLUE",
        "color": BLUE_COLOR,
        "text": '"Whoa, relax! I\'m just here for the tacos! I don\'t want any trouble!"',
    },
    {
        "scene": "chase_start",
        "speaker": "EL JEFE RED",
        "color": RED_COLOR,
        "text": '"GET HIM, BOYS! Cut him off across all 20 zones! Don\'t let that Blue block reach the taco plaza!"',
    },
    {
        "scene": "chase_run",
        "speaker": "BLUE",
        "color": BLUE_COLOR,
        "text": '"Uh oh—gotta run! Grabbing taco sauces and cheese along the way should help me survive all 20 gauntlets!"',
    },
    {
        "scene": "chase_run",
        "speaker": "NARRATOR",
        "color": GOLD_COLOR,
        "text": '"Watch the Red Blocks on the dirt roads as you draw your route. Grab Green Sauce [R] to pause & redraw, Red Sauce [Q] to freeze blocks, and Cheese for bonus points!"',
    },
]

OUTRO_STEPS = [
    {
        "scene": "escape_arrive",
        "speaker": "BLUE",
        "color": BLUE_COLOR,
        "text": '"Phew! I made it past all 20 gauntlets... and there\'s the taco stand! Wait—the Red Gang is right behind me!"',
    },
    {
        "scene": "find_disguise",
        "speaker": "BLUE",
        "color": BLUE_COLOR,
        "text": '"Hold on—what\'s this behind the taco stand? A bucket of RED PAINT and a fake mustache?! Talk about an undercover disguise!"',
    },
    {
        "scene": "transform_red",
        "speaker": "BLUE (DISGUISED AS RED)",
        "color": RED_COLOR,
        "text": '"Splash! Boom! Instant Red Block! Now act natural..."',
    },
    {
        "scene": "gang_search",
        "speaker": "EL JEFE RED",
        "color": RED_COLOR,
        "text": '"WHERE DID THAT BLUE BLOCK GO?! Hey, red amigo—did you see a Blue block run past here?"',
    },
    {
        "scene": "gang_fooled",
        "speaker": "BLUE (DISGUISED AS RED)",
        "color": RED_COLOR,
        "text": '"Uh... si, Jefe! He went that way, back toward the desert! Definitely NOT standing right here ordering tacos!"',
    },
    {
        "scene": "gang_leave",
        "speaker": "EL JEFE RED",
        "color": RED_COLOR,
        "text": '"Good looking out, hermano! Love the mustache! Come on boys, back to the border!"',
    },
    {
        "scene": "taco_party",
        "speaker": "BLUE (DISGUISED AS RED)",
        "color": GOLD_COLOR,
        "text": '"Hahaha, it worked! Five carne asada tacos with extra salsa and cheese, por favor!"',
    },
    {
        "scene": "taco_party",
        "speaker": "BLUE",
        "color": EMERALD_COLOR,
        "text": '"Best. Undercover. Vacation. Ever!"',
    },
]


def draw_desert_backdrop(canvas, w, h, festive=False, frame=0, fs=1.0):
    horizon_y = int(h * 0.62)
    for y in range(0, horizon_y, 4):
        ratio = y / max(1, horizon_y)
        r = int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * ratio)
        g = int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * ratio)
        b = int(SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * ratio)
        pygame.draw.rect(canvas, (r, g, b), (0, y, w, 4))

    sun_x = int(w * 0.78) if not festive else int(w * 0.50)
    sun_y = int(h * 0.24)
    pygame.draw.circle(canvas, (255, 220, 110), (sun_x, sun_y), int(h * 0.08))
    pygame.draw.circle(canvas, (255, 245, 190), (sun_x, sun_y), int(h * 0.055))

    pygame.draw.rect(canvas, SAND_COLOR, (0, horizon_y, w, h - horizon_y))
    pygame.draw.line(canvas, SAND_DARK, (0, horizon_y), (w, horizon_y), max(3, int(4 * fs)))

    for cx_ratio in (0.11, 0.31, 0.89):
        cx = int(w * cx_ratio)
        cy = horizon_y + int(10 * fs)
        pygame.draw.rect(canvas, CACTUS_GREEN, (cx - int(8 * fs), cy - int(55 * fs), int(16 * fs), int(65 * fs)), border_radius=max(3, int(6 * fs)))
        pygame.draw.rect(canvas, CACTUS_GREEN, (cx - int(22 * fs), cy - int(38 * fs), int(16 * fs), int(10 * fs)), border_radius=max(2, int(4 * fs)))
        pygame.draw.rect(canvas, CACTUS_GREEN, (cx - int(22 * fs), cy - int(52 * fs), int(10 * fs), int(20 * fs)), border_radius=max(2, int(4 * fs)))
        pygame.draw.rect(canvas, CACTUS_GREEN, (cx + int(6 * fs), cy - int(30 * fs), int(16 * fs), int(10 * fs)), border_radius=max(2, int(4 * fs)))
        pygame.draw.rect(canvas, CACTUS_GREEN, (cx + int(12 * fs), cy - int(46 * fs), int(10 * fs), int(22 * fs)), border_radius=max(2, int(4 * fs)))

    label = "MEXICO TACO PLAZA" if festive else "BIENVENIDOS A MEXICO"
    txt_w, txt_h = font_small.size(label)
    board_w = txt_w + int(44 * fs)
    board_h = txt_h + int(32 * fs)
    sign_x = int(w * 0.62) if not festive else int(w * 0.48)
    sign_y = horizon_y - int(115 * fs)

    post_w = max(6, int(10 * fs))
    post_h = int(115 * fs)
    pygame.draw.rect(canvas, (110, 75, 45), (sign_x - board_w // 2 + int(16 * fs), sign_y + board_h // 2, post_w, post_h))
    pygame.draw.rect(canvas, (110, 75, 45), (sign_x + board_w // 2 - int(16 * fs) - post_w, sign_y + board_h // 2, post_w, post_h))

    board = pygame.Rect(sign_x - board_w // 2, sign_y, board_w, board_h)
    pygame.draw.rect(canvas, UI_BG_COLOR, board, border_radius=max(6, int(9 * fs)))
    stripe_h = max(6, int(9 * fs))
    sw = board.width // 3
    pygame.draw.rect(canvas, MEXICO_GREEN, (board.x, board.y, sw, stripe_h), border_top_left_radius=max(6, int(9 * fs)))
    pygame.draw.rect(canvas, MEXICO_WHITE, (board.x + sw, board.y, sw, stripe_h))
    pygame.draw.rect(canvas, MEXICO_RED, (board.x + sw * 2, board.y, board.width - sw * 2, stripe_h), border_top_right_radius=max(6, int(9 * fs)))
    pygame.draw.rect(canvas, GOLD_COLOR, board, width=max(2, int(2.5 * fs)), border_radius=max(6, int(9 * fs)))
    draw_text_shadow(canvas, font_small, label, (255, 255, 255), (board.centerx, board.centery + stripe_h // 2))

    if festive:
        for i in range(12):
            lx = int((i + 0.5) * (w / 12))
            ly = int(h * 0.14 + math.sin(i * 0.8 + frame * 0.08) * int(10 * fs))
            col = [MEXICO_GREEN, GOLD_COLOR, MEXICO_RED, (70, 210, 255)][i % 4]
            pygame.draw.circle(canvas, col, (lx, ly), max(4, int(6 * fs)))

        stand_label = "TACOS EL JEFE"
        st_w = max(int(145 * fs), font_tiny.size(stand_label)[0] + int(26 * fs))
        st_h = int(62 * fs)
        stand = pygame.Rect(int(w * 0.72), horizon_y - int(48 * fs), st_w, st_h)
        pygame.draw.rect(canvas, (175, 95, 45), stand, border_radius=max(4, int(6 * fs)))
        awning_h = int(22 * fs)
        awning = pygame.Rect(stand.x - int(10 * fs), stand.y - awning_h + int(4 * fs), stand.width + int(20 * fs), awning_h)
        pygame.draw.rect(canvas, MEXICO_RED, awning, border_radius=max(4, int(5 * fs)))
        draw_text_shadow(canvas, font_tiny, stand_label, GOLD_COLOR, awning.center)


def draw_cutscene(canvas, kind, step_idx, step_timer, frame, font_scale):
    steps = INTRO_STEPS if kind == "INTRO" else OUTRO_STEPS
    step = steps[min(step_idx, len(steps) - 1)]
    scene = step["scene"]
    w, h = SCREEN_W, SCREEN_H
    ground_y = int(h * 0.64)
    char_sz = int(44 * font_scale)

    draw_desert_backdrop(canvas, w, h, festive=(kind == "OUTRO"), frame=frame, fs=font_scale)

    t = min(1.0, step_timer / 1.1)
    bob = int(math.sin(frame * 0.16) * 4 * font_scale)

    if kind == "INTRO":
        if scene == "approach":
            blue_x = int(w * (0.14 + 0.24 * t))
        elif scene == "cross_border":
            blue_x = int(w * (0.38 + 0.14 * t))
        elif scene in ("gang_appear", "gang_block"):
            blue_x = int(w * 0.44)
        elif scene == "chase_start":
            blue_x = int(w * (0.44 + 0.08 * t))
        else:
            blue_x = int(w * (0.52 + 0.34 * t))

        blue_r = pygame.Rect(blue_x, ground_y - char_sz + bob, char_sz, char_sz)
        draw_block_character(canvas, blue_r, BLUE_COLOR, hat_type="Tourist", eyes_dir=1, happy=(scene in ("approach", "cross_border")))

        if scene in ("approach", "cross_border", "gang_appear", "gang_block"):
            cw, ch = int(20 * font_scale), int(17 * font_scale)
            case_r = pygame.Rect(blue_r.left - cw - int(5 * font_scale), ground_y - ch, cw, ch)
            pygame.draw.rect(canvas, (150, 95, 50), case_r, border_radius=3)
            pygame.draw.rect(canvas, (230, 195, 120), case_r, width=1, border_radius=3)

        if scene in ("gang_appear", "gang_block", "chase_start", "chase_run"):
            if scene == "gang_appear":
                base_x, ed = w * (0.86 - 0.24 * t), -1
            elif scene == "gang_block":
                base_x, ed = w * 0.62, -1
            elif scene == "chase_start":
                base_x, ed = w * (0.62 - 0.36 * t), 1
            else:
                base_x, ed = w * (0.24 + 0.34 * t), 1

            for idx_g, ghat in enumerate(("Sombrero", "Bandana", "Sombrero")):
                gx = int(base_x + idx_g * int(70 * font_scale))
                gr = pygame.Rect(gx, ground_y - char_sz + int(math.sin(frame * 0.22 + idx_g) * 4 * font_scale), char_sz, char_sz)
                draw_block_character(canvas, gr, RED_COLOR, hat_type=ghat, eyes_dir=ed, angry=True)
    else:
        if scene == "escape_arrive":
            blue_x = int(w * (0.14 + 0.22 * t))
            p_color, p_hat, p_stache = BLUE_COLOR, "Tourist", False
        elif scene == "find_disguise":
            blue_x = int(w * 0.36)
            p_color, p_hat, p_stache = BLUE_COLOR, "Tourist", False
        elif scene == "transform_red":
            blue_x = int(w * 0.36)
            p_color = RED_COLOR if (frame % 8 < 4) else BLUE_COLOR
            p_hat, p_stache = "Sombrero", True
        elif scene in ("gang_search", "gang_fooled", "gang_leave"):
            blue_x = int(w * 0.36)
            p_color, p_hat, p_stache = RED_COLOR, "Sombrero", True
        else:
            blue_x = int(w * (0.36 + 0.26 * t))
            p_color, p_hat, p_stache = RED_COLOR, "Sombrero", True

        jump = -abs(int(math.sin(frame * 0.22) * 14 * font_scale)) if scene == "taco_party" else bob
        blue_r = pygame.Rect(blue_x, ground_y - char_sz + jump, char_sz, char_sz)
        draw_block_character(canvas, blue_r, p_color, hat_type=p_hat, eyes_dir=1, happy=(scene in ("transform_red", "gang_fooled", "taco_party")), mustache=p_stache)

        if scene in ("find_disguise", "transform_red"):
            bw_b = int(26 * font_scale)
            bucket = pygame.Rect(blue_r.right + int(18 * font_scale), ground_y - bw_b, bw_b, bw_b)
            pygame.draw.rect(canvas, (195, 200, 210), bucket, border_radius=4)
            pygame.draw.rect(canvas, RED_COLOR, (bucket.x + 2, bucket.y + 2, bucket.width - 4, int(9 * font_scale)))
            if scene == "find_disguise":
                draw_text_shadow(canvas, font_large, "!", GOLD_COLOR, (blue_r.centerx, blue_r.top - int(28 * font_scale)))

        if scene in ("gang_search", "gang_fooled", "gang_leave"):
            gx0 = w * (0.10 + 0.44 * t) if scene == "gang_search" else (w * 0.54 if scene == "gang_fooled" else w * (0.54 - 0.62 * t))
            for idx_g, ghat in enumerate(("Sombrero", "Bandana", "Sombrero")):
                gx = int(gx0 + idx_g * int(68 * font_scale))
                gr = pygame.Rect(gx, ground_y - char_sz + int(math.sin(frame * 0.18 + idx_g) * 3 * font_scale), char_sz, char_sz)
                draw_block_character(canvas, gr, RED_COLOR, hat_type=ghat, eyes_dir=-1, angry=(scene == "gang_search"), happy=(scene == "gang_leave"))

        if scene == "taco_party":
            tx = blue_r.right + int(14 * font_scale)
            ty = ground_y - int(16 * font_scale)
            pygame.draw.arc(canvas, GOLD_COLOR, (tx, ty, int(28 * font_scale), int(22 * font_scale)), 0, math.pi, max(4, int(6 * font_scale)))
            pygame.draw.line(canvas, MEXICO_GREEN, (tx + int(4 * font_scale), ty + int(9 * font_scale)), (tx + int(24 * font_scale), ty + int(9 * font_scale)), max(2, int(3 * font_scale)))
            pygame.draw.line(canvas, MEXICO_RED, (tx + int(6 * font_scale), ty + int(12 * font_scale)), (tx + int(22 * font_scale), ty + int(12 * font_scale)), max(2, int(3 * font_scale)))
            for i in range(30):
                cx = int((i * 97 + frame * (2 + i % 3)) % w)
                cy = int((i * 53 + frame * (3 + i % 2)) % int(h * 0.72))
                ccol = [MEXICO_GREEN, GOLD_COLOR, MEXICO_RED, BLUE_COLOR, (255, 120, 210)][i % 5]
                pygame.draw.rect(canvas, ccol, (cx, cy, max(5, int(7 * font_scale)), max(5, int(7 * font_scale))))

    box_w = min(int(980 * font_scale), w - 48)
    box_h = int(145 * font_scale)
    box_rect = pygame.Rect((w - box_w) // 2, h - box_h - int(22 * font_scale), box_w, box_h)
    pygame.draw.rect(canvas, UI_BG_COLOR, box_rect, border_radius=12)
    pygame.draw.rect(canvas, step["color"], box_rect, width=3, border_radius=12)

    speaker_surf = font_small.render(step["speaker"] + ":", True, step["color"])
    canvas.blit(speaker_surf, (box_rect.x + 24, box_rect.y + 14))
    render_wrapped_text(canvas, font_dialogue, step["text"], (245, 245, 250), box_rect, box_rect.y + int(44 * font_scale), box_w - 48)

    hint = f"Scene {step_idx + 1}/{len(steps)}   |   [SPACE / CLICK] Next   |   [ESC] Skip"
    draw_text_shadow(canvas, font_tiny, hint, (180, 190, 210), (box_rect.right - int(210 * font_scale), box_rect.bottom - int(16 * font_scale)))


# ---------------------------------------------------------
# 9. LAYOUT & UI GEOMETRY
# ---------------------------------------------------------
world_rect = pygame.Rect(0, 0, 600, 600)
btn_start_rect = pygame.Rect(0, 0, 0, 0)
btn_clear_rect = pygame.Rect(0, 0, 0, 0)
btn_pause_rect = pygame.Rect(0, 0, 0, 0)
btn_levels_rect = pygame.Rect(0, 0, 0, 0)
btn_modes_rect = pygame.Rect(0, 0, 0, 0)
btn_red_sauce_rect = pygame.Rect(0, 0, 0, 0)
btn_green_sauce_rect = pygame.Rect(0, 0, 0, 0)
music_slider_track = pygame.Rect(0, 0, 0, 0)
music_slider_thumb = pygame.Rect(0, 0, 0, 0)
sfx_slider_track = pygame.Rect(0, 0, 0, 0)
sfx_slider_thumb = pygame.Rect(0, 0, 0, 0)
btn_track_rect = pygame.Rect(0, 0, 0, 0)
# Free Mode control buttons
free_pspd_minus = pygame.Rect(0, 0, 0, 0)
free_pspd_plus = pygame.Rect(0, 0, 0, 0)
free_bspd_minus = pygame.Rect(0, 0, 0, 0)
free_bspd_plus = pygame.Rect(0, 0, 0, 0)
free_gang_minus = pygame.Rect(0, 0, 0, 0)
free_gang_plus = pygame.Rect(0, 0, 0, 0)


def setup_resolution(width, height, is_fullscreen=False):
    global SCREEN_W, SCREEN_H, screen, game_canvas, world_rect
    global btn_start_rect, btn_clear_rect, btn_pause_rect, btn_levels_rect, btn_modes_rect
    global btn_red_sauce_rect, btn_green_sauce_rect
    global music_slider_track, music_slider_thumb, sfx_slider_track, sfx_slider_thumb, btn_track_rect
    global free_pspd_minus, free_pspd_plus, free_bspd_minus, free_bspd_plus, free_gang_minus, free_gang_plus

    SCREEN_W, SCREEN_H = width, height
    flags = pygame.FULLSCREEN if is_fullscreen else 0
    try:
        screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), flags)
    except Exception:
        screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    game_canvas = pygame.Surface((SCREEN_W, SCREEN_H))

    fs = SCREEN_H / 720.0
    init_fonts(fs)

    top_bar = int(58 * fs)
    bot_bar = int(24 * fs)
    side_w = int(222 * fs)
    avail_w = SCREEN_W - side_w * 2 - int(36 * fs)
    avail_h = SCREEN_H - top_bar - bot_bar
    map_h = max(340, avail_h)
    map_w = max(460, min(avail_w, int(map_h * 1.32)))
    world_rect = pygame.Rect((SCREEN_W - map_w) // 2, top_bar + (avail_h - map_h) // 2, map_w, map_h)

    lx = max(12, world_rect.left - int(200 * fs))
    bw = int(180 * fs)
    bh = int(38 * fs)
    gap = int(9 * fs)
    y0 = world_rect.top + int(6 * fs)

    btn_start_rect = pygame.Rect(lx, y0, bw, int(46 * fs))
    btn_clear_rect = pygame.Rect(lx, y0 + int(56 * fs), bw, bh)
    btn_pause_rect = pygame.Rect(lx, y0 + int(56 * fs) + (bh + gap), bw, bh)
    btn_levels_rect = pygame.Rect(lx, y0 + int(56 * fs) + 2 * (bh + gap), bw, bh)
    btn_modes_rect = pygame.Rect(lx, y0 + int(56 * fs) + 3 * (bh + gap), bw, bh)

    sy_pouch = btn_modes_rect.bottom + int(14 * fs)
    btn_red_sauce_rect = pygame.Rect(lx, sy_pouch, bw, int(38 * fs))
    btn_green_sauce_rect = pygame.Rect(lx, sy_pouch + int(45 * fs), bw, int(38 * fs))

    rx = min(SCREEN_W - int(186 * fs), world_rect.right + int(34 * fs))
    sw = int(162 * fs)
    sh = int(10 * fs)
    tw, th = int(12 * fs), int(22 * fs)

    music_slider_track = pygame.Rect(rx, world_rect.top + int(30 * fs), sw, sh)
    music_slider_thumb = pygame.Rect(
        music_slider_track.x + int(music_volume * sw) - tw // 2,
        music_slider_track.centery - th // 2,
        tw,
        th,
    )
    sfx_slider_track = pygame.Rect(rx, world_rect.top + int(80 * fs), sw, sh)
    sfx_slider_thumb = pygame.Rect(
        sfx_slider_track.x + int(sfx_volume * sw) - tw // 2,
        sfx_slider_track.centery - th // 2,
        tw,
        th,
    )
    btn_track_rect = pygame.Rect(rx, sfx_slider_track.bottom + int(14 * fs), sw, int(34 * fs))

    # Free mode +/- buttons (positioned inside the right bottom panel)
    f_top = btn_track_rect.bottom + int(182 * fs)
    sb = int(24 * fs)
    free_pspd_minus = pygame.Rect(rx + int(6 * fs), f_top + int(28 * fs), sb, sb)
    free_pspd_plus = pygame.Rect(rx + sw - sb - int(6 * fs), f_top + int(28 * fs), sb, sb)
    free_bspd_minus = pygame.Rect(rx + int(6 * fs), f_top + int(66 * fs), sb, sb)
    free_bspd_plus = pygame.Rect(rx + sw - sb - int(6 * fs), f_top + int(66 * fs), sb, sb)
    free_gang_minus = pygame.Rect(rx + int(6 * fs), f_top + int(104 * fs), sb, sb)
    free_gang_plus = pygame.Rect(rx + sw - sb - int(6 * fs), f_top + int(104 * fs), sb, sb)

    init_bg_particles()


# ---------------------------------------------------------
# 10. MAIN GAME CONTROLLER & ASYNC LOOP
# ---------------------------------------------------------
async def main():
    global music_volume, sfx_volume

    # --- STEP 1: RESOLUTION & MODE SELECTION ---
    res_idx = 0
    menu_running = True
    while menu_running:
        screen.fill(BG_COLOR)
        fs = SCREEN_H / 720.0
        box_w, box_h = int(680 * fs), int(400 * fs)
        box_rect = pygame.Rect((SCREEN_W - box_w) // 2, (SCREEN_H - box_h) // 2, box_w, box_h)
        pygame.draw.rect(screen, UI_BG_COLOR, box_rect, border_radius=14)
        pygame.draw.rect(screen, RED_COLOR, box_rect, width=3, border_radius=14)

        draw_text_shadow(screen, font_title, "RED BOX RUN", RED_COLOR, (SCREEN_W // 2, box_rect.top + int(66 * fs)))
        draw_text_shadow(screen, font_dialogue, "20-Level Border Crossing", GOLD_COLOR, (SCREEN_W // 2, box_rect.top + int(116 * fs)))

        for idx, (label, _res, _fs) in enumerate(RESOLUTIONS):
            col = GOLD_COLOR if idx == res_idx else (185, 190, 205)
            prefix = "> " if idx == res_idx else "  "
            draw_text_shadow(screen, font_dialogue, prefix + label, col, (SCREEN_W // 2, box_rect.top + int(196 * fs) + idx * int(46 * fs)))

        draw_text_shadow(screen, font_small, "UP / DOWN to choose   |   ENTER / SPACE to Continue", (165, 175, 195), (SCREEN_W // 2, box_rect.bottom - int(42 * fs)))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    res_idx = (res_idx - 1) % len(RESOLUTIONS)
                elif event.key == pygame.K_DOWN:
                    res_idx = (res_idx + 1) % len(RESOLUTIONS)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    menu_running = False
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return
        await asyncio.sleep(0)

    chosen_w, chosen_h = RESOLUTIONS[res_idx][1]
    setup_resolution(chosen_w, chosen_h, RESOLUTIONS[res_idx][2])
    load_and_play_music()

    # Game Mode State
    # "CAMPAIGN", "SPEEDRUN", "LIVES", "FREE"
    game_mode = "CAMPAIGN"
    lives_max = 5
    lives_left = 5
    # Free mode settings
    free_player_speed_mult = 1.0
    free_brick_speed_mult = 1.0
    free_gang_count = 1

    # App State: "MODE_MENU", "INTRO", "PLAYING_LEVEL", "LEVEL_SELECT", "OUTRO", "CAMPAIGN_COMPLETE"
    app_state = "MODE_MENU"
    cutscene_step = 0
    cutscene_timer = 0.0

    current_level_idx = 0
    level_phase = "PLANNING"  # "PLANNING", "RUNNING", "REDRAW_PAUSE", "LOST", "OUT_OF_LIVES", "WON"
    lose_reason = ""

    # Highscore Initials Modal State
    entering_initials = False
    initials_text = ""

    drawn_raw = []
    drawn_path = []
    is_drawing = False
    motion_live = True

    plat_times = []
    block_states = {}  # idx -> "normal" | "fire" | "chill"

    # Brick Droppers State
    dropper_states = []  # per dropper: {"step": 0, "timer": 0.0}
    falling_bricks = []  # list of {"x": px, "y": py, "w": pw, "h": ph, "vy": px/s}

    # Power-ups & Cheese/Taco Pickups (fixed deterministic normalized positions per level!)
    pickups = []
    green_sauce_qty = 0
    red_sauce_qty = 0
    freeze_timer = 0.0

    # Unique-cell Exploration Score
    EXPLORE_GX, EXPLORE_GY = 40, 30
    visited_cells = set()
    level_score = 0
    cheese_collected = 0
    floating_texts = []

    # Gang Ambush state (supports multiple scheduled ambushes in Free Mode!)
    gang_schedule = []   # sorted list of trigger times
    gang_member = None
    ambush_banner = ""
    ambush_banner_timer = 0.0

    box_dist = 0.0
    box_pos = [0.0, 0.0]
    box_trail = []
    particles = []

    shake_timer = 0
    shake_intensity = 0
    hint_msg = ""
    hint_timer = 0.0

    speedrun_start_time = time.time()
    speedrun_final_time = 0.0
    total_attempts = 0
    dragging_music = False
    dragging_sfx = False
    run_elapsed = 0.0

    def get_box_size():
        return max(18, int(min(world_rect.width, world_rect.height) * 0.046))

    def get_level_geometry(lvl_idx):
        cfg = LEVELS[lvl_idx]
        bsz = get_box_size()
        sx = world_rect.left + int(world_rect.width * 0.075)
        sy = world_rect.top + int(world_rect.height * cfg["start_y"])
        slit_cy = world_rect.top + int(world_rect.height * cfg["slit_y"])
        slit_h = max(bsz + 10, int(world_rect.height * cfg["slit_h"]))
        slit_top = max(world_rect.top + 8, slit_cy - slit_h // 2)
        slit_bot = min(world_rect.bottom - 8, slit_top + slit_h)

        obs_rects = []
        for ox, oy, ow, oh in cfg["obstacles"]:
            obs_rects.append(
                pygame.Rect(
                    world_rect.left + int(ox * world_rect.width),
                    world_rect.top + int(oy * world_rect.height),
                    max(10, int(ow * world_rect.width)),
                    max(10, int(oh * world_rect.height)),
                )
            )
        return cfg, bsz, (sx, sy), (slit_top, slit_bot), obs_rects

    def get_platform_rect(p_cfg, p_t, is_jumbo=False):
        (nx, ny), ang = eval_platform_position(p_cfg, p_t, speed_mult=1.0)
        size_scale = 1.20 if is_jumbo else 1.0
        pw = max(14, int(p_cfg["w"] * world_rect.width * size_scale))
        ph = max(14, int(p_cfg["h"] * world_rect.height * size_scale))
        cx = world_rect.left + int(nx * world_rect.width)
        cy = world_rect.top + int(ny * world_rect.height)
        return pygame.Rect(cx - pw // 2, cy - ph // 2, pw, ph), ang

    def generate_level_pickups(lvl_idx, obs_rects):
        """Fixed deterministic positions per level in normalized coords so every player gets the exact same layout."""
        rng = random.Random(2026 + lvl_idx * 131)
        items = []
        desired = ["GREEN", "RED", "CHEESE", "CHEESE", "CHEESE"]
        if lvl_idx >= 9:
            desired.append("CHEESE")

        pad = max(24, int(get_box_size() * 1.15))
        for ptype in desired:
            placed = False
            for _ in range(160):
                nx = rng.uniform(0.28, 0.72)
                ny = rng.uniform(0.20, 0.80)
                px = world_rect.left + int(nx * world_rect.width)
                py = world_rect.top + int(ny * world_rect.height)
                cand = pygame.Rect(px - pad // 2, py - pad // 2, pad, pad)
                if any(cand.colliderect(o.inflate(16, 16)) for o in obs_rects):
                    continue
                if any(math.hypot(px - it["x"], py - it["y"]) < pad * 1.9 for it in items):
                    continue
                items.append({"type": ptype, "x": float(px), "y": float(py), "collected": False})
                placed = True
                break
            if not placed:
                px = world_rect.centerx + rng.randint(-55, 55)
                py = world_rect.centery + rng.randint(-55, 55)
                items.append({"type": ptype, "x": float(px), "y": float(py), "collected": False})
        return items

    def add_floating_text(x, y, text, color):
        floating_texts.append({"x": float(x), "y": float(y), "text": text, "color": color, "life": 1.15})

    def spawn_burst(pos, color, count=22):
        for _ in range(count):
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(60, 240)
            particles.append(
                {
                    "x": pos[0],
                    "y": pos[1],
                    "vx": math.cos(ang) * spd,
                    "vy": math.sin(ang) * spd,
                    "r": random.uniform(3, 7),
                    "life": 1.0,
                    "color": color,
                }
            )

    def load_level(idx, keep_path=False):
        nonlocal current_level_idx, level_phase, drawn_raw, drawn_path, is_drawing
        nonlocal plat_times, block_states, dropper_states, falling_bricks
        nonlocal box_dist, box_pos, box_trail, lose_reason, entering_initials, initials_text
        nonlocal gang_schedule, gang_member, ambush_banner, ambush_banner_timer
        nonlocal pickups, green_sauce_qty, red_sauce_qty, freeze_timer
        nonlocal visited_cells, level_score, cheese_collected, floating_texts

        current_level_idx = idx
        level_phase = "PLANNING"
        lose_reason = ""
        entering_initials = False
        initials_text = ""
        is_drawing = False
        plat_times = [0.0 for _ in LEVELS[idx]["platforms"]]
        block_states = {i: "normal" for i in range(len(LEVELS[idx]["platforms"]))}
        dropper_states = [{"step": 0, "timer": 0.0} for _ in LEVELS[idx].get("droppers", [])]
        falling_bricks = []
        gang_schedule = []
        gang_member = None
        ambush_banner = ""
        ambush_banner_timer = 0.0
        green_sauce_qty = 0
        red_sauce_qty = 0
        freeze_timer = 0.0
        visited_cells = set()
        level_score = 0
        cheese_collected = 0
        floating_texts = []
        box_dist = 0.0
        box_trail.clear()

        _cfg, _bsz, start_pt, _slit, obs_rects = get_level_geometry(idx)
        box_pos = [float(start_pt[0]), float(start_pt[1])]
        pickups = generate_level_pickups(idx, obs_rects)
        if not keep_path:
            drawn_raw = []
            drawn_path = []

    def begin_mode(mode_name):
        nonlocal game_mode, app_state, cutscene_step, cutscene_timer, lives_left, total_attempts, speedrun_start_time
        game_mode = mode_name
        lives_left = lives_max
        total_attempts = 0
        speedrun_start_time = time.time()
        load_level(0)
        if mode_name == "CAMPAIGN":
            app_state = "INTRO"
            cutscene_step = 0
            cutscene_timer = 0.0
        else:
            app_state = "PLAYING_LEVEL"
        play_sfx(snd_blip)

    def trigger_gang_ambush(cfg):
        """Red Gang member pops in and either Fire-boosts 2 blocks (faster) OR Chills 2 blocks (20% larger & slower)."""
        nonlocal gang_member, ambush_banner, ambush_banner_timer, shake_timer, shake_intensity
        if not cfg["platforms"]:
            return
        gx = random.randint(world_rect.left + int(world_rect.width * 0.25), world_rect.right - int(world_rect.width * 0.20))
        gy = random.choice([world_rect.top + int(world_rect.height * 0.14), world_rect.bottom - int(world_rect.height * 0.14)])
        action = random.choice(["FIRE", "CHILL"])
        hat = random.choice(["Sombrero", "Bandana"])
        play_sfx(snd_ambush)
        shake_timer = 14
        shake_intensity = 5
        spawn_burst((gx, gy), RED_COLOR, 20)

        avail = list(range(len(cfg["platforms"])))
        chosen = random.sample(avail, min(2, len(avail)))
        if action == "FIRE":
            for ci in chosen:
                block_states[ci] = "fire"
                pr, _ = get_platform_rect(cfg["platforms"][ci], plat_times[ci], is_jumbo=False)
                spawn_burst(pr.center, FIRE_RED_COLOR, 18)
            callout = "¡FUEGO! FASTER!"
            ambush_banner = "RED GANG AMBUSH: 2 FIRE RED BLOCKS SPED UP!"
        else:
            for ci in chosen:
                block_states[ci] = "chill"
                pr, _ = get_platform_rect(cfg["platforms"][ci], plat_times[ci], is_jumbo=True)
                spawn_burst(pr.center, CHILL_RED_EDGE, 18)
            callout = "¡HIELO! JUMBO!"
            ambush_banner = "RED GANG AMBUSH: 2 CHILLED BLOCKS (+20% SIZE, SLOWER)!"

        ambush_banner_timer = 3.2
        gang_member = {"x": gx, "y": gy, "hat": hat, "timer": 1.6, "callout": callout}

    def update_droppers(cfg, step_dt, brick_spd_mult):
        """Advance synchronized 4-brick loop droppers and falling bricks."""
        droppers = cfg.get("droppers", [])
        for i_d, dcfg in enumerate(droppers):
            st = dropper_states[i_d]
            st["timer"] += step_dt * brick_spd_mult
            pat = dcfg["pattern"]
            wait_needed = pat[st["step"]]
            if st["timer"] >= wait_needed:
                st["timer"] -= wait_needed
                dx = world_rect.left + int(dcfg["x"] * world_rect.width)
                dy = world_rect.top + int(22 * (SCREEN_H / 720.0))
                bw = max(14, int(dcfg["brick_w"] * world_rect.width))
                bh = max(12, int(dcfg["brick_h"] * world_rect.height))
                falling_bricks.append(
                    {
                        "x": float(dx),
                        "y": float(dy),
                        "w": bw,
                        "h": bh,
                        "vy": dcfg["brick_speed"] * world_rect.height,
                    }
                )
                # Loop resets cleanly after the 4th brick!
                st["step"] = (st["step"] + 1) % len(pat)

        for br in falling_bricks[:]:
            br["y"] += br["vy"] * step_dt * brick_spd_mult
            if br["y"] - br["h"] / 2 > world_rect.bottom:
                falling_bricks.remove(br)

    def handle_player_crash(reason_text, burst_color, center_pos):
        nonlocal level_phase, lose_reason, shake_timer, shake_intensity, lives_left
        shake_timer = 20
        shake_intensity = 8
        play_sfx(snd_hit)
        spawn_burst(center_pos, burst_color, 26)
        if game_mode == "LIVES":
            lives_left -= 1
            if lives_left <= 0:
                level_phase = "OUT_OF_LIVES"
                lose_reason = reason_text + " — No lives left! Resetting to Level 1."
                return
        level_phase = "LOST"
        lose_reason = reason_text

    def use_red_sauce():
        nonlocal red_sauce_qty, freeze_timer, hint_msg, hint_timer
        if level_phase != "RUNNING":
            return
        if red_sauce_qty <= 0:
            hint_msg = "No Red Sauce yet! Grab a Red Sauce bottle first."
            hint_timer = 1.8
            return
        red_sauce_qty -= 1
        freeze_timer = 1.0
        play_sfx(snd_powerup)
        add_floating_text(box_pos[0], box_pos[1] - 20, "RED SAUCE! FROZEN 1s!", RED_SAUCE_COLOR)
        spawn_burst(box_pos, FREEZE_EDGE, 18)

    def use_green_sauce():
        nonlocal green_sauce_qty, level_phase, drawn_raw, drawn_path, box_dist, is_drawing, hint_msg, hint_timer
        if level_phase != "RUNNING":
            return
        if green_sauce_qty <= 0:
            hint_msg = "No Green Sauce yet! Grab a Green Sauce bottle first."
            hint_timer = 1.8
            return
        green_sauce_qty -= 1
        level_phase = "REDRAW_PAUSE"
        drawn_raw = [(float(box_pos[0]), float(box_pos[1]))]
        drawn_path = list(drawn_raw)
        box_dist = 0.0
        is_drawing = False
        play_sfx(snd_powerup)
        add_floating_text(box_pos[0], box_pos[1] - 20, "GREEN SAUCE! REDRAW PATH!", GREEN_SAUCE_COLOR)
        spawn_burst(box_pos, GREEN_SAUCE_COLOR, 18)

    def start_level_run():
        nonlocal level_phase, box_dist, box_pos, box_trail, hint_msg, hint_timer, total_attempts
        nonlocal gang_schedule, gang_member, block_states
        nonlocal green_sauce_qty, red_sauce_qty, freeze_timer, visited_cells, level_score, cheese_collected, run_elapsed
        if len(drawn_path) < 3:
            hint_msg = "Draw a path from Blue toward the green finish line first!"
            hint_timer = 2.4
            return
        cfg, _bsz, start_pt, _slit, _obs = get_level_geometry(current_level_idx)
        box_pos = [float(start_pt[0]), float(start_pt[1])]
        box_dist = 0.0
        run_elapsed = 0.0
        box_trail.clear()
        block_states = {i: "normal" for i in range(len(cfg["platforms"]))}
        gang_member = None
        green_sauce_qty = 0
        red_sauce_qty = 0
        freeze_timer = 0.0
        visited_cells = set()
        level_score = 0
        cheese_collected = 0
        for it in pickups:
            it["collected"] = False

        p_mult = free_player_speed_mult if game_mode == "FREE" else 1.0
        est_dur = polyline_length(drawn_path) / max(1.0, cfg["box_speed"] * p_mult * world_rect.width)
        gang_schedule = []
        if game_mode == "FREE":
            n_gang = free_gang_count
            if n_gang > 0:
                span = max(0.8, min(4.0, est_dur * 0.75))
                for k in range(n_gang):
                    gang_schedule.append(0.35 + (k + 0.5) * (span / n_gang))
        else:
            if random.random() < cfg.get("gang_chance", 0.0):
                gang_schedule.append(random.uniform(0.45, max(0.75, min(2.2, est_dur * 0.55))))
        gang_schedule.sort()

        level_phase = "RUNNING"
        total_attempts += 1
        play_sfx(snd_start)

    def resume_from_green_sauce():
        nonlocal level_phase, box_dist, hint_msg, hint_timer
        if len(drawn_path) < 3:
            hint_msg = "Draw a new path from Blue's current spot before resuming!"
            hint_timer = 2.2
            return
        box_dist = 0.0
        level_phase = "RUNNING"
        play_sfx(snd_start)

    def advance_after_win():
        nonlocal app_state, cutscene_step, cutscene_timer, speedrun_final_time
        if current_level_idx + 1 >= len(LEVELS):
            if game_mode == "SPEEDRUN":
                speedrun_final_time = time.time() - speedrun_start_time
                if save_data["best_speedrun_time"] is None or speedrun_final_time < save_data["best_speedrun_time"]:
                    save_data["best_speedrun_time"] = round(speedrun_final_time, 2)
                    save_data["best_speedrun_attempts"] = total_attempts
                    write_save()
            app_state = "OUTRO"
            cutscene_step = 0
            cutscene_timer = 0.0
            play_sfx(snd_fanfare)
        else:
            load_level(current_level_idx + 1)

    load_level(0)

    running = True
    frame = 0
    level_btn_rects = []
    mode_btn_rects = {}
    lives_minus_rect = pygame.Rect(0, 0, 0, 0)
    lives_plus_rect = pygame.Rect(0, 0, 0, 0)

    while running:
        dt = min(0.05, clock.tick(60) / 1000.0)
        frame += 1
        update_music_randomizer()
        fs = SCREEN_H / 720.0

        if hint_timer > 0:
            hint_timer -= dt
        if ambush_banner_timer > 0:
            ambush_banner_timer -= dt
        if shake_timer > 0:
            shake_timer -= 1

        for p in particles[:]:
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["life"] -= dt * 1.9
            p["r"] = max(0.5, p["r"] - dt * 3.5)
            if p["life"] <= 0:
                particles.remove(p)

        for ft in floating_texts[:]:
            ft["y"] -= 34.0 * dt
            ft["life"] -= dt
            if ft["life"] <= 0:
                floating_texts.remove(ft)

        if app_state in ("INTRO", "OUTRO"):
            cutscene_timer += dt

        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # --- HIGH SCORE INITIALS ENTRY ---
            if entering_initials:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE:
                        initials_text = initials_text[:-1]
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        save_level_highscore(current_level_idx + 1, initials_text or "AAA", level_score)
                        entering_initials = False
                        play_sfx(snd_blip)
                    elif len(initials_text) < 3 and event.unicode.isalnum():
                        initials_text += event.unicode.upper()
                continue

            # --- MODE SELECT MENU ---
            if app_state == "MODE_MENU":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_1:
                        begin_mode("CAMPAIGN")
                    elif event.key == pygame.K_2:
                        begin_mode("SPEEDRUN")
                    elif event.key == pygame.K_3:
                        begin_mode("LIVES")
                    elif event.key == pygame.K_4:
                        begin_mode("FREE")
                    elif event.key == pygame.K_LEFT:
                        lives_max = max(1, lives_max - 1)
                    elif event.key == pygame.K_RIGHT:
                        lives_max = min(20, lives_max + 1)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mpos = event.pos
                    if lives_minus_rect.collidepoint(mpos):
                        lives_max = max(1, lives_max - 1)
                    elif lives_plus_rect.collidepoint(mpos):
                        lives_max = min(20, lives_max + 1)
                    else:
                        for m_key, m_rect in mode_btn_rects.items():
                            if m_rect.collidepoint(mpos):
                                begin_mode(m_key)
                                break
                continue

            # --- INTRO / OUTRO ---
            if app_state in ("INTRO", "OUTRO"):
                steps = INTRO_STEPS if app_state == "INTRO" else OUTRO_STEPS
                advance = False
                skip = False
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_RIGHT):
                        advance = True
                    elif event.key == pygame.K_ESCAPE:
                        skip = True
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    advance = True

                if skip:
                    if app_state == "INTRO":
                        app_state = "PLAYING_LEVEL"
                        load_level(0)
                    else:
                        app_state = "CAMPAIGN_COMPLETE"
                    continue

                if advance:
                    cutscene_step += 1
                    cutscene_timer = 0.0
                    if cutscene_step >= len(steps):
                        if app_state == "INTRO":
                            app_state = "PLAYING_LEVEL"
                            load_level(0)
                        else:
                            app_state = "CAMPAIGN_COMPLETE"
                    else:
                        sc = steps[cutscene_step]["scene"]
                        if sc == "transform_red":
                            play_sfx(snd_transform)
                        elif sc == "taco_party":
                            play_sfx(snd_fanfare)
                        else:
                            play_sfx(snd_blip)
                continue

            # --- CAMPAIGN COMPLETE ---
            if app_state == "CAMPAIGN_COMPLETE":
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_m):
                        app_state = "MODE_MENU"
                    elif event.key == pygame.K_o:
                        app_state = "OUTRO"
                        cutscene_step = 0
                        cutscene_timer = 0.0
                    elif event.key == pygame.K_ESCAPE:
                        running = False
                continue

            # --- LEVEL SELECT ---
            if app_state == "LEVEL_SELECT":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    app_state = "PLAYING_LEVEL"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mpos = event.pos
                    for idx_l, r_l in level_btn_rects:
                        if r_l.collidepoint(mpos):
                            load_level(idx_l)
                            app_state = "PLAYING_LEVEL"
                            break
                    else:
                        app_state = "PLAYING_LEVEL"
                continue

            # --- GAMEPLAY EVENTS ---
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging_music = False
                dragging_sfx = False
                if is_drawing:
                    is_drawing = False
                    if len(drawn_raw) >= 2:
                        drawn_path = resample_path(drawn_raw, step_px=6.0)

            if event.type == pygame.MOUSEMOTION:
                mx, my = event.pos
                if dragging_music:
                    vol = (mx - music_slider_track.x) / float(max(1, music_slider_track.width))
                    set_music_volume(vol)
                    music_slider_thumb.centerx = music_slider_track.x + int(music_volume * music_slider_track.width)
                elif dragging_sfx:
                    sfx_volume = max(0.0, min(1.0, (mx - sfx_slider_track.x) / float(max(1, sfx_slider_track.width))))
                    sfx_slider_thumb.centerx = sfx_slider_track.x + int(sfx_volume * sfx_slider_track.width)
                elif is_drawing and level_phase in ("PLANNING", "REDRAW_PAUSE"):
                    _cfg, _bsz, _start_pt, (slit_top, slit_bot), _obs = get_level_geometry(current_level_idx)
                    allow_right = world_rect.right + 28 if (slit_top - 10 <= my <= slit_bot + 10) else world_rect.right - 2
                    cx = max(world_rect.left + 2, min(allow_right, mx))
                    cy = max(world_rect.top + 2, min(world_rect.bottom - 2, my))
                    if not drawn_raw or math.hypot(cx - drawn_raw[-1][0], cy - drawn_raw[-1][1]) >= 4.0:
                        drawn_raw.append((float(cx), float(cy)))
                        drawn_path = resample_path(drawn_raw, step_px=6.0)

            if event.type == pygame.MOUSEBUTTONDOWN:
                mpos = event.pos
                if event.button == 3:
                    if level_phase == "RUNNING":
                        use_green_sauce()
                    elif level_phase in ("PLANNING", "REDRAW_PAUSE"):
                        if level_phase == "REDRAW_PAUSE":
                            drawn_raw = [(float(box_pos[0]), float(box_pos[1]))]
                            drawn_path = list(drawn_raw)
                        else:
                            drawn_raw = []
                            drawn_path = []
                elif event.button == 1:
                    if music_slider_thumb.collidepoint(mpos) or music_slider_track.collidepoint(mpos):
                        dragging_music = True
                    elif sfx_slider_thumb.collidepoint(mpos) or sfx_slider_track.collidepoint(mpos):
                        dragging_sfx = True
                    elif btn_track_rect.collidepoint(mpos):
                        cycle_music_mode()
                    elif game_mode == "FREE" and free_pspd_minus.collidepoint(mpos):
                        free_player_speed_mult = max(0.5, round(free_player_speed_mult - 0.1, 2))
                    elif game_mode == "FREE" and free_pspd_plus.collidepoint(mpos):
                        free_player_speed_mult = min(2.0, round(free_player_speed_mult + 0.1, 2))
                    elif game_mode == "FREE" and free_bspd_minus.collidepoint(mpos):
                        free_brick_speed_mult = max(0.4, round(free_brick_speed_mult - 0.1, 2))
                    elif game_mode == "FREE" and free_bspd_plus.collidepoint(mpos):
                        free_brick_speed_mult = min(2.0, round(free_brick_speed_mult + 0.1, 2))
                    elif game_mode == "FREE" and free_gang_minus.collidepoint(mpos):
                        free_gang_count = max(0, free_gang_count - 1)
                    elif game_mode == "FREE" and free_gang_plus.collidepoint(mpos):
                        free_gang_count = min(4, free_gang_count + 1)
                    elif btn_red_sauce_rect.collidepoint(mpos):
                        use_red_sauce()
                    elif btn_green_sauce_rect.collidepoint(mpos):
                        use_green_sauce()
                    elif btn_start_rect.collidepoint(mpos):
                        if level_phase == "PLANNING":
                            start_level_run()
                        elif level_phase == "REDRAW_PAUSE":
                            resume_from_green_sauce()
                        elif level_phase == "LOST":
                            load_level(current_level_idx, keep_path=True)
                        elif level_phase == "OUT_OF_LIVES":
                            lives_left = lives_max
                            load_level(0)
                        elif level_phase == "WON":
                            advance_after_win()
                    elif btn_clear_rect.collidepoint(mpos):
                        if level_phase == "REDRAW_PAUSE":
                            drawn_raw = [(float(box_pos[0]), float(box_pos[1]))]
                            drawn_path = list(drawn_raw)
                        else:
                            load_level(current_level_idx, keep_path=False)
                    elif btn_pause_rect.collidepoint(mpos):
                        motion_live = not motion_live
                    elif btn_levels_rect.collidepoint(mpos):
                        if game_mode in ("SPEEDRUN", "LIVES"):
                            hint_msg = f"Level Select disabled in {game_mode} mode!"
                            hint_timer = 2.0
                        else:
                            app_state = "LEVEL_SELECT"
                    elif btn_modes_rect.collidepoint(mpos):
                        app_state = "MODE_MENU"
                    elif level_phase == "RUNNING":
                        use_red_sauce()
                    elif level_phase in ("PLANNING", "REDRAW_PAUSE") and world_rect.inflate(40, 20).collidepoint(mpos):
                        _cfg, bsz, start_pt, _slit, _obs = get_level_geometry(current_level_idx)
                        anchor = (float(box_pos[0]), float(box_pos[1])) if level_phase == "REDRAW_PAUSE" else (float(start_pt[0]), float(start_pt[1]))
                        if drawn_raw and math.hypot(mpos[0] - drawn_raw[-1][0], mpos[1] - drawn_raw[-1][1]) <= bsz * 1.4:
                            is_drawing = True
                        else:
                            drawn_raw = [anchor]
                            if math.hypot(mpos[0] - anchor[0], mpos[1] - anchor[1]) > 4.0:
                                drawn_raw.append((float(mpos[0]), float(mpos[1])))
                            drawn_path = resample_path(drawn_raw, step_px=6.0)
                            is_drawing = True

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    app_state = "MODE_MENU"
                elif event.key == pygame.K_q and level_phase == "RUNNING":
                    use_red_sauce()
                elif event.key == pygame.K_r:
                    if level_phase == "RUNNING":
                        use_green_sauce()
                    elif level_phase == "LOST":
                        load_level(current_level_idx, keep_path=True)
                elif event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    if level_phase == "PLANNING":
                        start_level_run()
                    elif level_phase == "REDRAW_PAUSE":
                        resume_from_green_sauce()
                    elif level_phase == "LOST":
                        load_level(current_level_idx, keep_path=True)
                    elif level_phase == "OUT_OF_LIVES":
                        lives_left = lives_max
                        load_level(0)
                    elif level_phase == "WON":
                        advance_after_win()
                elif event.key == pygame.K_c:
                    if level_phase == "REDRAW_PAUSE":
                        drawn_raw = [(float(box_pos[0]), float(box_pos[1]))]
                        drawn_path = list(drawn_raw)
                    else:
                        load_level(current_level_idx, keep_path=False)
                elif event.key == pygame.K_p:
                    motion_live = not motion_live
                elif event.key == pygame.K_l:
                    if game_mode in ("SPEEDRUN", "LIVES"):
                        hint_msg = f"Level Select disabled in {game_mode} mode!"
                        hint_timer = 2.0
                    else:
                        app_state = "LEVEL_SELECT"
                elif event.key == pygame.K_m:
                    app_state = "MODE_MENU"
                elif event.key == pygame.K_n:
                    cycle_music_mode()

        # -------------------------------------------------
        # UPDATE SIMULATION
        # -------------------------------------------------
        if app_state == "PLAYING_LEVEL" and not entering_initials:
            cfg, bsz, start_pt, (slit_top, slit_bot), obs_rects = get_level_geometry(current_level_idx)
            finish_rect = pygame.Rect(world_rect.right - 6, slit_top, 18, slit_bot - slit_top)
            p_spd_mult = free_player_speed_mult if game_mode == "FREE" else 1.0
            b_spd_mult = free_brick_speed_mult if game_mode == "FREE" else 1.0

            if level_phase == "PLANNING" and motion_live:
                for i_p in range(len(plat_times)):
                    plat_times[i_p] += dt * b_spd_mult
                update_droppers(cfg, dt, b_spd_mult)

            elif level_phase == "RUNNING":
                sub_steps = 2
                sub_dt = dt / sub_steps
                speed_px = cfg["box_speed"] * p_spd_mult * world_rect.width

                if gang_member:
                    gang_member["timer"] -= dt
                    if gang_member["timer"] <= 0:
                        spawn_burst((gang_member["x"], gang_member["y"]), (190, 195, 210), 12)
                        gang_member = None

                for _ in range(sub_steps):
                    if level_phase != "RUNNING":
                        break
                    run_elapsed += sub_dt
                    blocks_frozen = freeze_timer > 0.0
                    if freeze_timer > 0.0:
                        freeze_timer = max(0.0, freeze_timer - sub_dt)

                    # Trigger scheduled Red Gang ambushes
                    while gang_schedule and run_elapsed >= gang_schedule[0]:
                        gang_schedule.pop(0)
                        trigger_gang_ambush(cfg)

                    if not blocks_frozen:
                        for i_p in range(len(plat_times)):
                            st_tag = block_states.get(i_p, "normal")
                            mult = 1.48 if st_tag == "fire" else (0.68 if st_tag == "chill" else 1.0)
                            plat_times[i_p] += sub_dt * mult * b_spd_mult
                        update_droppers(cfg, sub_dt, b_spd_mult)

                    if frame % 2 == 0 and not blocks_frozen:
                        for i_p, st_tag in block_states.items():
                            if st_tag == "fire":
                                pr, _ = get_platform_rect(cfg["platforms"][i_p], plat_times[i_p], is_jumbo=False)
                                particles.append(
                                    {
                                        "x": pr.centerx + random.uniform(-pr.width * 0.4, pr.width * 0.4),
                                        "y": pr.centery + random.uniform(-pr.height * 0.4, pr.height * 0.4),
                                        "vx": random.uniform(-25, 25),
                                        "vy": random.uniform(-55, -15),
                                        "r": random.uniform(3, 6),
                                        "life": 0.7,
                                        "color": random.choice([FIRE_RED_COLOR, GOLD_COLOR, RED_COLOR]),
                                    }
                                )

                    # Move Blue along drawn path
                    box_dist += speed_px * sub_dt
                    nx, ny, finished = sample_point_on_polyline(drawn_path, box_dist)
                    box_pos[0], box_pos[1] = nx, ny

                    # Unique-cell exploration score (revisiting same spot does NOT add score)
                    gx_cell = max(0, min(EXPLORE_GX - 1, int(((nx - world_rect.left) / max(1.0, world_rect.width)) * EXPLORE_GX)))
                    gy_cell = max(0, min(EXPLORE_GY - 1, int(((ny - world_rect.top) / max(1.0, world_rect.height)) * EXPLORE_GY)))
                    if (gx_cell, gy_cell) not in visited_cells:
                        visited_cells.add((gx_cell, gy_cell))
                        if game_mode != "FREE":
                            level_score += 10

                    box_rect = pygame.Rect(0, 0, bsz, bsz)
                    box_rect.center = (int(nx), int(ny))
                    hitbox = box_rect.inflate(-4, -4)

                    # Collect Sauce Power-Ups & Cheese/Taco Pickups
                    for it in pickups:
                        if not it["collected"]:
                            if math.hypot(box_rect.centerx - it["x"], box_rect.centery - it["y"]) <= (bsz * 0.75 + 10):
                                it["collected"] = True
                                play_sfx(snd_pickup)
                                if it["type"] == "GREEN":
                                    green_sauce_qty += 1
                                    if game_mode != "FREE":
                                        level_score += 150
                                    spawn_burst((it["x"], it["y"]), GREEN_SAUCE_COLOR, 14)
                                    add_floating_text(it["x"], it["y"] - 10, "GREEN SAUCE [R]" if game_mode == "FREE" else "+150 GREEN SAUCE", GREEN_SAUCE_COLOR)
                                elif it["type"] == "RED":
                                    red_sauce_qty += 1
                                    if game_mode != "FREE":
                                        level_score += 150
                                    spawn_burst((it["x"], it["y"]), RED_SAUCE_COLOR, 14)
                                    add_floating_text(it["x"], it["y"] - 10, "RED SAUCE [Q]" if game_mode == "FREE" else "+150 RED SAUCE", RED_SAUCE_COLOR)
                                else:
                                    cheese_collected += 1
                                    if game_mode != "FREE":
                                        level_score += 200
                                    spawn_burst((it["x"], it["y"]), CHEESE_COLOR, 14)
                                    add_floating_text(it["x"], it["y"] - 10, "YUM! TACO!" if game_mode == "FREE" else "+200 CHEESE!", CHEESE_COLOR)

                    # Check WIN: ANY part of Blue touches the green finish line!
                    if box_rect.colliderect(finish_rect):
                        level_phase = "WON"
                        play_sfx(snd_win)
                        spawn_burst(box_rect.center, EMERALD_COLOR, 34)
                        if game_mode != "FREE":
                            if current_level_idx + 2 > save_data["unlocked_level"]:
                                save_data["unlocked_level"] = min(20, current_level_idx + 2)
                            if current_level_idx + 1 == len(LEVELS):
                                save_data["completed"] = True
                            write_save()
                            if qualifies_top3(current_level_idx + 1, level_score):
                                entering_initials = True
                                initials_text = ""
                        break

                    # Wall collision
                    in_slit_y = (box_rect.bottom >= slit_top) and (box_rect.top <= slit_bot)
                    hit_wall = (
                        hitbox.left < world_rect.left
                        or hitbox.top < world_rect.top
                        or hitbox.bottom > world_rect.bottom
                        or (hitbox.right > world_rect.right and not in_slit_y)
                    )
                    if hit_wall:
                        handle_player_crash("Hit the border wall! Aim for the green finish line.", RED_COLOR, box_rect.center)
                        break

                    # Static Red Block collision
                    crashed = False
                    for o_rect in obs_rects:
                        if hitbox.colliderect(o_rect):
                            handle_player_crash("Crashed into a Red Block wall!", RED_COLOR, box_rect.center)
                            crashed = True
                            break
                    if crashed:
                        break

                    # Moving Red Block collision
                    for i_p, p_cfg in enumerate(cfg["platforms"]):
                        st_tag = block_states.get(i_p, "normal")
                        p_rect, _ang = get_platform_rect(p_cfg, plat_times[i_p], is_jumbo=(st_tag == "chill"))
                        if check_shape_collision(hitbox, p_rect, p_cfg.get("shape", "rect")):
                            msg = "Smashed by a Fire Red Block!" if st_tag == "fire" else ("Crushed by a Jumbo Chilled Block!" if st_tag == "chill" else "Caught by a moving Red Block!")
                            bcol = FIRE_RED_COLOR if st_tag == "fire" else (CHILL_RED_EDGE if st_tag == "chill" else RED_COLOR)
                            handle_player_crash(msg, bcol, box_rect.center)
                            crashed = True
                            break
                    if crashed:
                        break

                    # Falling Bricks collision
                    for br in falling_bricks:
                        br_rect = pygame.Rect(int(br["x"] - br["w"] / 2), int(br["y"] - br["h"] / 2), br["w"], br["h"])
                        if hitbox.colliderect(br_rect):
                            handle_player_crash("Hit by a falling Red Gang brick!", RED_COLOR, box_rect.center)
                            crashed = True
                            break
                    if crashed:
                        break

                    if finished:
                        handle_player_crash("Your path stopped short of the green finish line!", ORANGE_COLOR, box_rect.center)
                        break

                box_trail.append((box_pos[0], box_pos[1]))
                if len(box_trail) > 24:
                    box_trail.pop(0)

        # -------------------------------------------------
        # RENDER
        # -------------------------------------------------
        draw_styled_background(game_canvas)

        if app_state == "MODE_MENU":
            draw_desert_backdrop(game_canvas, SCREEN_W, SCREEN_H, festive=False, frame=frame, fs=fs)
            ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            ov.fill((10, 12, 20, 185))
            game_canvas.blit(ov, (0, 0))

            mw, mh = int(840 * fs), int(530 * fs)
            modal = pygame.Rect((SCREEN_W - mw) // 2, (SCREEN_H - mh) // 2, mw, mh)
            pygame.draw.rect(game_canvas, UI_BG_COLOR, modal, border_radius=16)
            pygame.draw.rect(game_canvas, GOLD_COLOR, modal, width=3, border_radius=16)

            draw_text_shadow(game_canvas, font_title, "SELECT GAME MODE", GOLD_COLOR, (modal.centerx, modal.top + int(48 * fs)))
            sr_best = save_data.get("best_speedrun_time")
            sr_att = save_data.get("best_speedrun_attempts")
            sr_sub = f"Best: {format_timer(sr_best)} ({sr_att} tries)" if sr_best else "Timed L1-L20 + Attempts"

            cards = [
                ("CAMPAIGN", "[1] CAMPAIGN MODE", "20 Levels + Intro/Outro + High Scores", RED_COLOR),
                ("SPEEDRUN", "[2] SPEEDRUN MODE", sr_sub, ORANGE_COLOR),
                ("LIVES", f"[3] LIVES MODE ({lives_max} Lives)", "Run out of lives -> reset back to Level 1!", EMERALD_COLOR),
                ("FREE", "[4] FREE / SANDBOX MODE", "Any Level • Tacos • Custom Speeds & Gang", BLUE_COLOR),
            ]
            mode_btn_rects = {}
            cw, ch = int(370 * fs), int(126 * fs)
            gx, gy = int(28 * fs), int(24 * fs)
            sx0 = modal.centerx - cw - gx // 2
            sy0 = modal.top + int(105 * fs)

            for i_c, (mkey, mtitle, mdesc, mcol) in enumerate(cards):
                r_i, c_i = divmod(i_c, 2)
                cr = pygame.Rect(sx0 + c_i * (cw + gx), sy0 + r_i * (ch + gy), cw, ch)
                mode_btn_rects[mkey] = cr
                pygame.draw.rect(game_canvas, (28, 34, 46), cr, border_radius=10)
                pygame.draw.rect(game_canvas, mcol, cr, width=3, border_radius=10)
                draw_text_shadow(game_canvas, font_btn, mtitle, mcol, (cr.centerx, cr.top + int(36 * fs)))
                draw_text_shadow(game_canvas, font_tiny, mdesc, (220, 228, 240), (cr.centerx, cr.top + int(74 * fs)))

            # Lives +/- selector right below Lives Mode card
            l_card = mode_btn_rects["LIVES"]
            sb = int(28 * fs)
            lives_minus_rect = pygame.Rect(l_card.centerx - int(74 * fs), l_card.bottom - sb - int(8 * fs), sb, sb)
            lives_plus_rect = pygame.Rect(l_card.centerx + int(46 * fs), l_card.bottom - sb - int(8 * fs), sb, sb)
            pygame.draw.rect(game_canvas, (45, 55, 72), lives_minus_rect, border_radius=5)
            pygame.draw.rect(game_canvas, EMERALD_COLOR, lives_minus_rect, width=1, border_radius=5)
            draw_text_shadow(game_canvas, font_small, "-", (255, 255, 255), lives_minus_rect.center)
            draw_text_shadow(game_canvas, font_tiny, f"Lives: {lives_max}", GOLD_COLOR, (l_card.centerx, lives_minus_rect.centery))
            pygame.draw.rect(game_canvas, (45, 55, 72), lives_plus_rect, border_radius=5)
            pygame.draw.rect(game_canvas, EMERALD_COLOR, lives_plus_rect, width=1, border_radius=5)
            draw_text_shadow(game_canvas, font_small, "+", (255, 255, 255), lives_plus_rect.center)

            draw_text_shadow(game_canvas, font_small, "Click a mode or press [1-4]   |   Left/Right adjusts Lives   |   [ESC] Quit", (180, 190, 210), (modal.centerx, modal.bottom - int(32 * fs)))

        elif app_state in ("INTRO", "OUTRO"):
            draw_cutscene(game_canvas, app_state, cutscene_step, cutscene_timer, frame, fs)

        elif app_state == "CAMPAIGN_COMPLETE":
            draw_desert_backdrop(game_canvas, SCREEN_W, SCREEN_H, festive=True, frame=frame, fs=fs)
            overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            overlay.fill((12, 16, 24, 185))
            game_canvas.blit(overlay, (0, 0))

            card = pygame.Rect((SCREEN_W - int(700 * fs)) // 2, (SCREEN_H - int(360 * fs)) // 2, int(700 * fs), int(360 * fs))
            pygame.draw.rect(game_canvas, UI_BG_COLOR, card, border_radius=14)
            pygame.draw.rect(game_canvas, GOLD_COLOR, card, width=3, border_radius=14)

            draw_text_shadow(game_canvas, font_title, "VICTORY IN MEXICO!", GOLD_COLOR, (card.centerx, card.top + int(62 * fs)))
            draw_text_shadow(game_canvas, font_dialogue, "Blue pulled off the Red Disguise & got his tacos!", EMERALD_COLOR, (card.centerx, card.top + int(124 * fs)))
            if game_mode == "SPEEDRUN":
                stat_txt = f"Speedrun Time: {format_timer(speedrun_final_time)}   |   Total Attempts: {total_attempts}"
            elif game_mode == "LIVES":
                stat_txt = f"Lives Mode Cleared! Remaining Lives: {lives_left}/{lives_max}   |   Attempts: {total_attempts}"
            else:
                stat_txt = f"Campaign Cleared! Total Attempts: {total_attempts}"
            draw_text_shadow(game_canvas, font_small, stat_txt, (235, 240, 250), (card.centerx, card.top + int(188 * fs)))
            draw_text_shadow(game_canvas, font_small, "[ENTER / M] Mode Menu   |   [O] Rewatch Outro   |   [ESC] Quit", (200, 210, 230), (card.centerx, card.bottom - int(48 * fs)))

        else:
            cfg, bsz, start_pt, (slit_top, slit_bot), obs_rects = get_level_geometry(current_level_idx)
            theme = get_level_theme(current_level_idx)

            # Header bar with mode badge / Speedrun timer / Lives
            header_txt = f"LEVEL {current_level_idx + 1}/20  —  {cfg['name']}  ({theme['name']})"
            if game_mode == "SPEEDRUN":
                header_txt += f"   |   TIME: {format_timer(time.time() - speedrun_start_time)}   |   TRIES: {total_attempts}"
            elif game_mode == "LIVES":
                header_txt += f"   |   LIVES: {lives_left}/{lives_max}"
            elif game_mode == "FREE":
                header_txt += "   |   FREE MODE"
            draw_text_shadow(game_canvas, font_small if game_mode == "SPEEDRUN" else font_dialogue, header_txt, GOLD_COLOR, (world_rect.centerx, int(28 * fs)))

            # Mexican themed arena with cacti, trees, landmarks & wildlife
            draw_mexican_arena_theme(game_canvas, world_rect, current_level_idx, frame, fs)

            # Dirt Trails / Roads for all moving Red Blocks
            road_w = max(12, int(16 * fs))
            for i_p, p_cfg in enumerate(cfg["platforms"]):
                if p_cfg.get("mode") == "circle":
                    cx = world_rect.left + int(p_cfg["cx"] * world_rect.width)
                    cy = world_rect.top + int(p_cfg["cy"] * world_rect.height)
                    rx = int(p_cfg["rx"] * world_rect.width)
                    ry = int(p_cfg["ry"] * world_rect.height)
                    draw_dirt_road_circle(game_canvas, (cx, cy), rx, ry, theme, road_w=road_w)
                else:
                    wpts = [
                        (world_rect.left + int(wx * world_rect.width), world_rect.top + int(wy * world_rect.height))
                        for wx, wy in p_cfg["waypoints"]
                    ]
                    is_loop = p_cfg.get("mode", "pingpong") == "loop"
                    seg_pairs = list(zip(wpts, wpts[1:])) + ([(wpts[-1], wpts[0])] if is_loop else [])
                    for a, b in seg_pairs:
                        draw_dirt_road_segment(game_canvas, a, b, theme, road_w=road_w)
                        mid = ((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)
                        ang = math.atan2(b[1] - a[1], b[0] - a[0])
                        draw_arrow_head(game_canvas, (235, 200, 145), mid, ang, size=6)

            # Brick Dropper vertical drop lanes
            for dcfg in cfg.get("droppers", []):
                dx = world_rect.left + int(dcfg["x"] * world_rect.width)
                draw_dashed_line(game_canvas, (180, 105, 85), (dx, world_rect.top + 18), (dx, world_rect.bottom - 6), dash_len=7, gap_len=9, width=2)

            # Static Red Blocks
            for o_rect in obs_rects:
                pygame.draw.rect(game_canvas, STATIC_RED_COLOR, o_rect, border_radius=4)
                pygame.draw.rect(game_canvas, STATIC_RED_EDGE, o_rect, width=2, border_radius=4)

            # Sauce Power-Ups & Cheese/Taco Pickups (fixed spots per level!)
            for it in pickups:
                if not it["collected"]:
                    if it["type"] in ("GREEN", "RED"):
                        draw_sauce_pickup(game_canvas, it["x"], it["y"], it["type"], frame, fs)
                    else:
                        draw_cheese_pickup(game_canvas, it["x"], it["y"], frame, fs, is_taco=(game_mode == "FREE"))

            # Drawn Player Path
            if len(drawn_path) >= 2:
                int_pts = [(int(px), int(py)) for px, py in drawn_path]
                pygame.draw.lines(game_canvas, PATH_GLOW_COLOR, False, int_pts, 6)
                pygame.draw.lines(game_canvas, PATH_COLOR, False, int_pts, 3)

                p_mult = free_player_speed_mult if game_mode == "FREE" else 1.0
                speed_px = cfg["box_speed"] * p_mult * world_rect.width
                total_len = polyline_length(drawn_path)
                t_mark = 0.5
                while t_mark * speed_px < total_len:
                    mx, my, _ = sample_point_on_polyline(drawn_path, t_mark * speed_px)
                    pygame.draw.circle(game_canvas, (255, 245, 195), (int(mx), int(my)), 3)
                    t_mark += 0.5

                p_prev, p_last = drawn_path[-2], drawn_path[-1]
                draw_arrow_head(game_canvas, PATH_GLOW_COLOR, p_last, math.atan2(p_last[1] - p_prev[1], p_last[0] - p_prev[0]), size=8)

            # Moving Red Blocks (normal, fire, or jumbo chilled!)
            is_frozen_now = freeze_timer > 0.0
            for i_p, p_cfg in enumerate(cfg["platforms"]):
                st_tag = block_states.get(i_p, "normal")
                p_rect, ang = get_platform_rect(p_cfg, plat_times[i_p], is_jumbo=(st_tag == "chill"))
                draw_red_block_shape(game_canvas, p_rect, p_cfg.get("shape", "rect"), ang, st_tag, is_frozen_now)

            # Top-Hanging Mini Red Brick Gang Droppers + Falling Bricks
            for i_d, dcfg in enumerate(cfg.get("droppers", [])):
                dx = world_rect.left + int(dcfg["x"] * world_rect.width)
                dy = world_rect.top + int(16 * fs)
                msz = max(16, int(bsz * 0.78))
                mrect = pygame.Rect(dx - msz // 2, dy - msz // 2, msz, msz)
                draw_block_character(game_canvas, mrect, RED_COLOR, hat_type="Bandana", eyes_dir=1, angry=True)
                # 4-beat sync indicator dots
                cur_step = dropper_states[i_d]["step"]
                for b_i in range(4):
                    dc = GOLD_COLOR if b_i == cur_step else (90, 95, 110)
                    pygame.draw.circle(game_canvas, dc, (dx - 12 + b_i * 8, mrect.bottom + 5), 2)

            for br in falling_bricks:
                br_rect = pygame.Rect(int(br["x"] - br["w"] / 2), int(br["y"] - br["h"] / 2), br["w"], br["h"])
                pygame.draw.rect(game_canvas, MOVING_RED_COLOR, br_rect, border_radius=3)
                pygame.draw.rect(game_canvas, FREEZE_EDGE if is_frozen_now else GOLD_COLOR, br_rect, width=2, border_radius=3)

            # Pop-in Red Gang Member
            if gang_member:
                g_sz = int(bsz * 1.25)
                gm_rect = pygame.Rect(0, 0, g_sz, g_sz)
                gm_rect.center = (int(gang_member["x"]), int(gang_member["y"]))
                draw_block_character(game_canvas, gm_rect, RED_COLOR, hat_type=gang_member["hat"], eyes_dir=-1, angry=True)
                draw_text_shadow(game_canvas, font_tiny, gang_member["callout"], GOLD_COLOR, (gm_rect.centerx, gm_rect.top - int(18 * fs)))

            # Arena Borders with GREEN FINISH LINE
            bw_line = 6
            b_col = theme["border"]
            pygame.draw.line(game_canvas, b_col, world_rect.topleft, world_rect.topright, bw_line)
            pygame.draw.line(game_canvas, b_col, world_rect.bottomleft, world_rect.bottomright, bw_line)
            pygame.draw.line(game_canvas, b_col, world_rect.topleft, world_rect.bottomleft, bw_line)
            pygame.draw.line(game_canvas, b_col, world_rect.topright, (world_rect.right, slit_top), bw_line)
            pygame.draw.line(game_canvas, b_col, (world_rect.right, slit_bot), world_rect.bottomright, bw_line)

            pulse = int(math.sin(frame * 0.16) * 25)
            slit_col = (45, min(255, 220 + pulse), 125)
            slit_zone = pygame.Rect(world_rect.right - 5, slit_top, 14, slit_bot - slit_top)
            pygame.draw.rect(game_canvas, slit_col, slit_zone, border_radius=3)
            draw_arrow_head(game_canvas, slit_col, (world_rect.right + 16, (slit_top + slit_bot) // 2), 0.0, size=8)
            draw_text_shadow(game_canvas, font_tiny, "FINISH", slit_col, (world_rect.right - int(22 * fs), slit_top - int(12 * fs)))

            # Player Trail & Blue Character
            for idx_t, (tx, ty) in enumerate(box_trail):
                fac = (idx_t + 1) / max(1, len(box_trail))
                tr = max(2, int((bsz * 0.36) * fac))
                ts = pygame.Surface((tr * 2 + 2, tr * 2 + 2), pygame.SRCALPHA)
                pygame.draw.circle(ts, (70, 150, 245, int(110 * fac)), (tr + 1, tr + 1), tr)
                game_canvas.blit(ts, (int(tx) - tr - 1, int(ty) - tr - 1))

            p_rect = pygame.Rect(0, 0, bsz, bsz)
            p_rect.center = (int(box_pos[0]), int(box_pos[1]))
            draw_block_character(game_canvas, p_rect, BLUE_COLOR, hat_type="None", eyes_dir=1, happy=(level_phase == "WON"))

            # Particles & Floating Score Popups
            for p in particles:
                alpha = max(0, min(255, int(255 * p["life"])))
                pr = max(1, int(p["r"]))
                ps = pygame.Surface((pr * 2 + 2, pr * 2 + 2), pygame.SRCALPHA)
                pygame.draw.circle(ps, (*p["color"], alpha), (pr + 1, pr + 1), pr)
                game_canvas.blit(ps, (int(p["x"]) - pr - 1, int(p["y"]) - pr - 1))

            for ft in floating_texts:
                draw_text_shadow(game_canvas, font_tiny, ft["text"], ft["color"], (int(ft["x"]), int(ft["y"])))

            # Status Banners
            if level_phase == "REDRAW_PAUSE":
                b_rect = pygame.Rect(world_rect.centerx - int(290 * fs), world_rect.top + int(10 * fs), int(580 * fs), int(34 * fs))
                pygame.draw.rect(game_canvas, (18, 52, 24), b_rect, border_radius=8)
                pygame.draw.rect(game_canvas, GREEN_SAUCE_COLOR, b_rect, width=2, border_radius=8)
                draw_text_shadow(game_canvas, font_small, "GREEN SAUCE PAUSE: Draw a new path from Blue & press SPACE!", GREEN_SAUCE_COLOR, b_rect.center)
            elif freeze_timer > 0.0:
                b_rect = pygame.Rect(world_rect.centerx - int(220 * fs), world_rect.top + int(10 * fs), int(440 * fs), int(34 * fs))
                pygame.draw.rect(game_canvas, (20, 42, 62), b_rect, border_radius=8)
                pygame.draw.rect(game_canvas, FREEZE_EDGE, b_rect, width=2, border_radius=8)
                draw_text_shadow(game_canvas, font_small, f"RED SAUCE FREEZE: {freeze_timer:.2f}s", FREEZE_EDGE, b_rect.center)
            elif ambush_banner_timer > 0 and ambush_banner:
                b_rect = pygame.Rect(world_rect.centerx - int(320 * fs), world_rect.top + int(10 * fs), int(640 * fs), int(34 * fs))
                pygame.draw.rect(game_canvas, (55, 16, 16), b_rect, border_radius=8)
                pygame.draw.rect(game_canvas, FIRE_RED_EDGE, b_rect, width=2, border_radius=8)
                draw_text_shadow(game_canvas, font_small, ambush_banner, GOLD_COLOR, b_rect.center)

            # --- LEFT PANEL ---
            if level_phase == "PLANNING":
                start_lbl, start_col = "START [SPACE]", EMERALD_COLOR
            elif level_phase == "REDRAW_PAUSE":
                start_lbl, start_col = "RESUME [SPACE]", GREEN_SAUCE_COLOR
            elif level_phase in ("LOST", "OUT_OF_LIVES"):
                start_lbl, start_col = ("RESTART L1" if level_phase == "OUT_OF_LIVES" else "RETRY [SPACE]"), ORANGE_COLOR
            elif level_phase == "WON":
                start_lbl, start_col = "NEXT LEVEL", EMERALD_COLOR
            else:
                start_lbl, start_col = "RUNNING...", (70, 80, 95)

            pygame.draw.rect(game_canvas, start_col, btn_start_rect, border_radius=8)
            pygame.draw.rect(game_canvas, (255, 255, 255), btn_start_rect, width=2, border_radius=8)
            draw_text_shadow(
                game_canvas,
                font_btn,
                start_lbl,
                (15, 22, 18) if level_phase != "RUNNING" else (210, 215, 225),
                btn_start_rect.center,
                (255, 255, 255) if level_phase != "RUNNING" else (0, 0, 0),
            )

            for brect, blbl, active in [
                (btn_clear_rect, "Clear Path [C]", False),
                (btn_pause_rect, "Motion: LIVE [P]" if motion_live else "Motion: PAUSED [P]", motion_live),
                (btn_levels_rect, "Levels (1-20) [L]", False),
                (btn_modes_rect, "Game Modes [M]", False),
            ]:
                bg_c = (45, 115, 195) if active else UI_BG_COLOR
                pygame.draw.rect(game_canvas, bg_c, brect, border_radius=7)
                pygame.draw.rect(game_canvas, UI_BORDER_COLOR, brect, width=2, border_radius=7)
                draw_text_shadow(game_canvas, font_small, blbl, (240, 245, 255), brect.center)

            # Sauce Pouch
            r_bg = (145, 30, 28) if red_sauce_qty > 0 else UI_BG_COLOR
            pygame.draw.rect(game_canvas, r_bg, btn_red_sauce_rect, border_radius=7)
            pygame.draw.rect(game_canvas, RED_SAUCE_COLOR if red_sauce_qty > 0 else UI_BORDER_COLOR, btn_red_sauce_rect, width=2, border_radius=7)
            draw_text_shadow(game_canvas, font_tiny, f"[Q/L-Click] Red: {red_sauce_qty} (Freeze)", (255, 230, 230) if red_sauce_qty > 0 else (150, 155, 170), btn_red_sauce_rect.center)

            g_bg = (28, 115, 36) if green_sauce_qty > 0 else UI_BG_COLOR
            pygame.draw.rect(game_canvas, g_bg, btn_green_sauce_rect, border_radius=7)
            pygame.draw.rect(game_canvas, GREEN_SAUCE_COLOR if green_sauce_qty > 0 else UI_BORDER_COLOR, btn_green_sauce_rect, width=2, border_radius=7)
            draw_text_shadow(game_canvas, font_tiny, f"[R/R-Click] Green: {green_sauce_qty} (Redraw)", (230, 255, 230) if green_sauce_qty > 0 else (150, 155, 170), btn_green_sauce_rect.center)

            info_box = pygame.Rect(btn_start_rect.x, btn_green_sauce_rect.bottom + int(12 * fs), btn_start_rect.width, int(146 * fs))
            pygame.draw.rect(game_canvas, UI_BG_COLOR, info_box, border_radius=8)
            pygame.draw.rect(game_canvas, UI_BORDER_COLOR, info_box, width=1, border_radius=8)
            pickup_lbl = "Tacos" if game_mode == "FREE" else "Cheese (+200)"
            instructions = [
                f"MODE: {game_mode}",
                "- Drag from Blue to",
                "  draw your route.",
                f"- Grab {pickup_lbl}",
                "  & Sauces!",
                "- Touch green FINISH",
                "  with any edge to win!",
            ]
            for i_l, line in enumerate(instructions):
                col = GOLD_COLOR if i_l == 0 else (190, 200, 220)
                surf = font_tiny.render(line, True, col)
                game_canvas.blit(surf, (info_box.x + 10, info_box.y + 8 + i_l * int(19 * fs)))

            # --- RIGHT PANEL ---
            draw_text_shadow(game_canvas, font_small, f"Music: {int(music_volume * 100)}%", (205, 212, 228), (music_slider_track.centerx, music_slider_track.top - int(13 * fs)))
            pygame.draw.rect(game_canvas, UI_BG_COLOR, music_slider_track, border_radius=4)
            pygame.draw.rect(game_canvas, SLIDER_FILL_COLOR, (music_slider_track.x, music_slider_track.y, int(music_slider_track.width * music_volume), music_slider_track.height), border_radius=4)
            pygame.draw.rect(game_canvas, UI_BORDER_COLOR, music_slider_track, width=1, border_radius=4)
            pygame.draw.rect(game_canvas, (245, 245, 255), music_slider_thumb, border_radius=3)

            draw_text_shadow(game_canvas, font_small, f"SFX: {int(sfx_volume * 100)}%", (205, 212, 228), (sfx_slider_track.centerx, sfx_slider_track.top - int(13 * fs)))
            pygame.draw.rect(game_canvas, UI_BG_COLOR, sfx_slider_track, border_radius=4)
            pygame.draw.rect(game_canvas, SLIDER_FILL_COLOR, (sfx_slider_track.x, sfx_slider_track.y, int(sfx_slider_track.width * sfx_volume), sfx_slider_track.height), border_radius=4)
            pygame.draw.rect(game_canvas, UI_BORDER_COLOR, sfx_slider_track, width=1, border_radius=4)
            pygame.draw.rect(game_canvas, (245, 245, 255), sfx_slider_thumb, border_radius=3)

            # Music Track Selector Button (Random or Pick Song)
            pygame.draw.rect(game_canvas, (30, 38, 54), btn_track_rect, border_radius=6)
            pygame.draw.rect(game_canvas, GOLD_COLOR if MUSIC_MODES[music_mode_idx] == "RANDOM" else SLIDER_FILL_COLOR, btn_track_rect, width=2, border_radius=6)
            m_lbl = f"Song: {MUSIC_MODES[music_mode_idx]} [N]"
            draw_text_shadow(game_canvas, font_tiny, m_lbl, (240, 245, 255), btn_track_rect.center)

            # Live Score & Stats
            stat_box = pygame.Rect(music_slider_track.x, btn_track_rect.bottom + int(12 * fs), music_slider_track.width, int(150 * fs))
            pygame.draw.rect(game_canvas, UI_BG_COLOR, stat_box, border_radius=8)
            pygame.draw.rect(game_canvas, UI_BORDER_COLOR, stat_box, width=1, border_radius=8)
            fire_cnt = sum(1 for v in block_states.values() if v == "fire")
            chill_cnt = sum(1 for v in block_states.values() if v == "chill")
            stats_lines = [
                ("FREE MODE (NO SCORE)" if game_mode == "FREE" else f"SCORE: {level_score}", GOLD_COLOR),
                (f"Tacos: {cheese_collected}" if game_mode == "FREE" else f"Cheese: {cheese_collected}", CHEESE_COLOR),
                (f"Fire Blocks: {fire_cnt}", FIRE_RED_EDGE if fire_cnt else (175, 185, 200)),
                (f"Jumbo Chill: {chill_cnt}", CHILL_RED_EDGE if chill_cnt else (175, 185, 200)),
                (f"Attempts: {total_attempts}", (180, 195, 215)),
                (f"Lives: {lives_left}/{lives_max}" if game_mode == "LIVES" else f"Unlocked: {save_data['unlocked_level']}/20", EMERALD_COLOR),
            ]
            for i_s, (stxt, scol) in enumerate(stats_lines):
                s_surf = font_tiny.render(stxt, True, scol)
                game_canvas.blit(s_surf, (stat_box.x + 10, stat_box.y + 10 + i_s * int(23 * fs)))

            # Bottom Right Panel: FREE MODE CONTROLS or PER-LEVEL TOP 3 SCORES
            bot_box = pygame.Rect(music_slider_track.x, stat_box.bottom + int(14 * fs), music_slider_track.width, int(144 * fs))
            pygame.draw.rect(game_canvas, UI_BG_COLOR, bot_box, border_radius=8)
            if game_mode == "FREE":
                pygame.draw.rect(game_canvas, BLUE_COLOR, bot_box, width=2, border_radius=8)
                draw_text_shadow(game_canvas, font_tiny, "SANDBOX CONTROLS", BLUE_COLOR, (bot_box.centerx, bot_box.top + int(14 * fs)))
                for minus_r, plus_r, lbl_txt in [
                    (free_pspd_minus, free_pspd_plus, f"Blue: {int(free_player_speed_mult * 100)}%"),
                    (free_bspd_minus, free_bspd_plus, f"Bricks: {int(free_brick_speed_mult * 100)}%"),
                    (free_gang_minus, free_gang_plus, f"Gang: {free_gang_count}"),
                ]:
                    pygame.draw.rect(game_canvas, (45, 55, 72), minus_r, border_radius=4)
                    pygame.draw.rect(game_canvas, UI_BORDER_COLOR, minus_r, width=1, border_radius=4)
                    draw_text_shadow(game_canvas, font_small, "-", (255, 255, 255), minus_r.center)
                    draw_text_shadow(game_canvas, font_tiny, lbl_txt, (235, 240, 250), (bot_box.centerx, minus_r.centery))
                    pygame.draw.rect(game_canvas, (45, 55, 72), plus_r, border_radius=4)
                    pygame.draw.rect(game_canvas, UI_BORDER_COLOR, plus_r, width=1, border_radius=4)
                    draw_text_shadow(game_canvas, font_small, "+", (255, 255, 255), plus_r.center)
            else:
                pygame.draw.rect(game_canvas, GOLD_COLOR, bot_box, width=1, border_radius=8)
                draw_text_shadow(game_canvas, font_tiny, f"LVL {current_level_idx + 1} TOP 3", GOLD_COLOR, (bot_box.centerx, bot_box.top + int(18 * fs)))
                lvl_top = save_data["level_scores"].get(str(current_level_idx + 1), [])
                for rk in range(3):
                    if rk < len(lvl_top):
                        val_str = f"#{rk + 1} {lvl_top[rk]['initials']}: {lvl_top[rk]['score']}"
                    else:
                        val_str = f"#{rk + 1} ---: ---"
                    col_rk = GOLD_COLOR if rk == 0 and rk < len(lvl_top) else (205, 215, 230)
                    draw_text_shadow(game_canvas, font_tiny, val_str, col_rk, (bot_box.centerx, bot_box.top + int(50 * fs) + rk * int(28 * fs)))

            if hint_timer > 0 and hint_msg:
                h_rect = pygame.Rect(world_rect.centerx - int(260 * fs), world_rect.bottom - int(46 * fs), int(520 * fs), int(34 * fs))
                pygame.draw.rect(game_canvas, (30, 22, 22), h_rect, border_radius=8)
                pygame.draw.rect(game_canvas, GOLD_COLOR, h_rect, width=2, border_radius=8)
                draw_text_shadow(game_canvas, font_small, hint_msg, GOLD_COLOR, h_rect.center)

            # Overlays: LOST, OUT_OF_LIVES, WON, INITIALS ENTRY
            if level_phase in ("LOST", "OUT_OF_LIVES", "WON") and not entering_initials:
                ov = pygame.Surface((world_rect.width, world_rect.height), pygame.SRCALPHA)
                ov.fill((10, 12, 18, 175))
                game_canvas.blit(ov, world_rect.topleft)

                if level_phase == "OUT_OF_LIVES":
                    draw_text_shadow(game_canvas, font_large, "OUT OF LIVES!", RED_COLOR, (world_rect.centerx, world_rect.centery - int(42 * fs)))
                    draw_text_shadow(game_canvas, font_dialogue, lose_reason, (240, 240, 245), (world_rect.centerx, world_rect.centery + int(8 * fs)))
                    draw_text_shadow(game_canvas, font_small, "Press [SPACE / ENTER] to Restart from Level 1", GOLD_COLOR, (world_rect.centerx, world_rect.centery + int(56 * fs)))
                elif level_phase == "LOST":
                    draw_text_shadow(game_canvas, font_large, "CAUGHT!", RED_COLOR, (world_rect.centerx, world_rect.centery - int(42 * fs)))
                    draw_text_shadow(game_canvas, font_dialogue, lose_reason, (240, 240, 245), (world_rect.centerx, world_rect.centery + int(8 * fs)))
                    draw_text_shadow(game_canvas, font_small, "[SPACE / R] Keep Path & Retry   |   [C] Clear & Redraw", GOLD_COLOR, (world_rect.centerx, world_rect.centery + int(56 * fs)))
                else:
                    msg_w = "FINAL LEVEL CLEARED!" if current_level_idx + 1 == len(LEVELS) else f"LEVEL {current_level_idx + 1} CLEARED!"
                    score_line = "Free Mode Practice Complete!" if game_mode == "FREE" else f"Level Score: {level_score} pts"
                    next_hint = "Press [SPACE / ENTER] for the Ending Animation!" if current_level_idx + 1 == len(LEVELS) else "Press [SPACE / ENTER] for Next Level"
                    draw_text_shadow(game_canvas, font_large, msg_w, EMERALD_COLOR, (world_rect.centerx, world_rect.centery - int(52 * fs)))
                    draw_text_shadow(game_canvas, font_dialogue, score_line, GOLD_COLOR, (world_rect.centerx, world_rect.centery + int(4 * fs)))
                    draw_text_shadow(game_canvas, font_small, next_hint, (230, 235, 245), (world_rect.centerx, world_rect.centery + int(52 * fs)))

            # High Score Initials Modal
            if entering_initials:
                hs_ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
                hs_ov.fill((10, 14, 22, 230))
                game_canvas.blit(hs_ov, (0, 0))

                card_w, card_h = int(520 * fs), int(320 * fs)
                card = pygame.Rect((SCREEN_W - card_w) // 2, (SCREEN_H - card_h) // 2, card_w, card_h)
                pygame.draw.rect(game_canvas, UI_BG_COLOR, card, border_radius=14)
                pygame.draw.rect(game_canvas, GOLD_COLOR, card, width=3, border_radius=14)

                draw_text_shadow(game_canvas, font_large, "NEW TOP 3 SCORE!", GOLD_COLOR, (card.centerx, card.top + int(46 * fs)))
                draw_text_shadow(game_canvas, font_dialogue, f"Level {current_level_idx + 1}: {level_score} pts", EMERALD_COLOR, (card.centerx, card.top + int(102 * fs)))
                draw_text_shadow(game_canvas, font_small, "ENTER YOUR 3-LETTER INITIALS:", (190, 205, 225), (card.centerx, card.top + int(148 * fs)))

                sw_s, sh_s = int(48 * fs), int(58 * fs)
                sgap = int(14 * fs)
                sx_s = card.centerx - int((3 * sw_s + 2 * sgap) / 2)
                sy_s = card.top + int(178 * fs)
                for i_ch in range(3):
                    sbox = pygame.Rect(sx_s + i_ch * (sw_s + sgap), sy_s, sw_s, sh_s)
                    pygame.draw.rect(game_canvas, (30, 36, 48), sbox, border_radius=6)
                    pygame.draw.rect(game_canvas, BLUE_COLOR if i_ch == len(initials_text) else UI_BORDER_COLOR, sbox, width=2, border_radius=6)
                    ch = initials_text[i_ch] if i_ch < len(initials_text) else ("_" if (frame % 30 < 15 and i_ch == len(initials_text)) else "")
                    if ch:
                        draw_text_shadow(game_canvas, font_large, ch, (255, 255, 255), sbox.center)
                draw_text_shadow(game_canvas, font_small, "Type 3 letters & press ENTER to save", (165, 175, 195), (card.centerx, card.bottom - int(26 * fs)))

            # Level Select Modal
            if app_state == "LEVEL_SELECT":
                ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
                ov.fill((8, 10, 16, 220))
                game_canvas.blit(ov, (0, 0))

                mw, mh = int(760 * fs), int(480 * fs)
                modal = pygame.Rect((SCREEN_W - mw) // 2, (SCREEN_H - mh) // 2, mw, mh)
                pygame.draw.rect(game_canvas, UI_BG_COLOR, modal, border_radius=14)
                pygame.draw.rect(game_canvas, GOLD_COLOR, modal, width=3, border_radius=14)
                draw_text_shadow(game_canvas, font_large, "SELECT LEVEL (1 - 20)", GOLD_COLOR, (modal.centerx, modal.top + int(42 * fs)))

                level_btn_rects = []
                cols = 5
                cw, ch = int(124 * fs), int(72 * fs)
                gx, gy = int(18 * fs), int(16 * fs)
                start_x = modal.centerx - (cols * cw + (cols - 1) * gx) // 2
                start_y = modal.top + int(88 * fs)

                for i in range(20):
                    r_idx, c_idx = divmod(i, cols)
                    lr = pygame.Rect(start_x + c_idx * (cw + gx), start_y + r_idx * (ch + gy), cw, ch)
                    level_btn_rects.append((i, lr))
                    is_curr = i == current_level_idx
                    is_done = (i + 1) < save_data["unlocked_level"] or save_data["completed"]
                    bg_c = (45, 130, 85) if is_done else ((70, 95, 145) if is_curr else (32, 38, 52))
                    pygame.draw.rect(game_canvas, bg_c, lr, border_radius=8)
                    pygame.draw.rect(game_canvas, GOLD_COLOR if is_curr else UI_BORDER_COLOR, lr, width=2, border_radius=8)
                    draw_text_shadow(game_canvas, font_btn, f"LVL {i + 1}", (255, 255, 255), (lr.centerx, lr.centery - int(12 * fs)))
                    best_sc = save_data["level_scores"].get(str(i + 1), [])
                    sub = f"{best_sc[0]['initials']}: {best_sc[0]['score']}" if best_sc else LEVELS[i]["name"].split(". ", 1)[-1][:13]
                    draw_text_shadow(game_canvas, font_tiny, sub, GOLD_COLOR if best_sc else (210, 220, 235), (lr.centerx, lr.centery + int(14 * fs)))

                draw_text_shadow(game_canvas, font_small, "Click any level to jump in  |  [ESC] Close", (180, 190, 210), (modal.centerx, modal.bottom - int(22 * fs)))

        screen.fill((0, 0, 0))
        if shake_timer > 0:
            screen.blit(game_canvas, (random.randint(-shake_intensity, shake_intensity), random.randint(-shake_intensity, shake_intensity)))
        else:
            screen.blit(game_canvas, (0, 0))

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pygame.quit()
        sys.exit()